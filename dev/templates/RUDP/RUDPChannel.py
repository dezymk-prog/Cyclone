import struct
import time
from dataclasses import dataclass

# Пример использования:
## 1. Движение (потерялся — и ладно, без подтверждения)
#conn.send(PKT_INPUT, input_bytes, flags=FLAG_NONE)
#
## 2. Снимок мира (не переотправляем, но хотим знать, дошёл ли он до клиента)
#conn.send(PKT_SNAPSHOT, snap_bytes, flags=FLAG_ACK_REQ)
#
## 3. Выстрел / ульта (критично без задержки — улетит 3 раза подряд без ожидания Ack)
#conn.send(PKT_CAST_SKILL, skill_bytes, flags=FLAG_REDUNDANT)
#
## 4. Покупка меча у торговца (гарантированно дойдёт с переотправкой и Ack)
#conn.send(PKT_BUY_ITEM, item_bytes, flags=FLAG_RELIABLE)

# Битовые флаги доставки
FLAG_NONE       = 0b00  # 1. Негарантированный, без Ack
FLAG_ACK_REQ    = 0b01  # 2. Негарантированный, с Ack
FLAG_REDUNDANT  = 0b10  # 3. Гарантированный (дублированием), без Ack
FLAG_RELIABLE   = 0b11  # 4. Гарантированный (переотправкой), с Ack

# Заголовок: Magic(2), Type(1), Flags(1), Seq(4), Ack(4), AckBits(4), ClientID(2) = 18 байт
HEADER_FMT = ">HBBIIIH"
HEADER_SIZE = struct.calcsize(HEADER_FMT)


@dataclass
class PendingPacket:
    pkt_type: int
    flags: int
    payload: bytes
    last_sent: float
    retries: int = 0


class RUDPConnection:
    """Единый менеджер отправки/приёма для всех 4 режимов доставки."""

    def __init__(self, resend_timeout: float = 0.15, max_retries: int = 10):
        self.send_seq = 0
        self.remote_seq = 0       # Последний полученный Seq от собеседника
        self.ack_bits = 0         # Битовая маска последних 32 пакетов
        self.resend_timeout = resend_timeout
        self.max_retries = max_retries

        # Очередь пакетов, ждущих Ack (для режима №4)
        self.unacked: dict[int, PendingPacket] = {}
        # История последних событий для режима №3 (дублирование)
        self.redundant_buffer: list[tuple[int, bytes, int]] = []  # (pkt_type, payload, copies_left)
        # Множество уже обработанных Seq (защита от дублей)
        self.processed_seqs: set[int] = set()

    def send(self, pkt_type: int, payload: bytes, flags: int = FLAG_NONE) -> list[tuple[int, int, bytes]]:
        """
        Универсальный метод отправки.
        Возвращает список кортежей (seq, flags, payload) для упаковки и отправки в сокет.
        """
        packets_to_send = []

        # Режим №3: Гарантированный без подтверждения (дублируем 3 раза)
        if flags == FLAG_REDUNDANT:
            self.redundant_buffer.append((pkt_type, payload, 3))

        # Основной пакет
        self.send_seq += 1
        seq = self.send_seq
        packets_to_send.append((seq, flags, pkt_type, payload))

        # Режим №4: Гарантированный с подтверждением (кладем в очередь переотправки)
        if flags == FLAG_RELIABLE:
            self.unacked[seq] = PendingPacket(
                pkt_type=pkt_type,
                flags=flags,
                payload=payload,
                last_sent=time.monotonic()
            )

        return packets_to_send

    def get_retransmits(self) -> list[tuple[int, int, int, bytes]]:
        """Вызывается каждый тик: возвращает пакеты для переотправки (Режимы №3 и №4)."""
        now = time.monotonic()
        out = []

        # 1. Досылаем дубли для Режима №3 (без Ack)
        next_redundant = []
        for pkt_type, payload, copies_left in self.redundant_buffer:
            if copies_left > 1:
                self.send_seq += 1
                out.append((self.send_seq, FLAG_NONE, pkt_type, payload))
                next_redundant.append((pkt_type, payload, copies_left - 1))
        self.redundant_buffer = next_redundant

        # 2. Переотправляем неподтверждённые пакеты для Режима №4 (с Ack)
        dead_seqs = []
        for seq, pkt in self.unacked.items():
            if now - pkt.last_sent >= self.resend_timeout:
                if pkt.retries >= self.max_retries:
                    dead_seqs.append(seq)
                    continue
                pkt.last_sent = now
                pkt.retries += 1
                # При переотправке используем тот же логический payload, но новый транспортный seq
                self.send_seq += 1
                out.append((self.send_seq, pkt.flags, pkt.pkt_type, pkt.payload))

        for seq in dead_seqs:
            del self.unacked[seq]

        return out

    def on_packet_received(self, seq: int, flags: int, ack: int, ack_bits: int) -> tuple[bool, list[int]]:
        """
        Единый обработчик входящего пакета.
        Возвращает: (нужно_ли_обрабатывать_пакет, список_подтвержденных_нами_seq).
        """
        # 1. Обрабатываем чужие Ack (что собеседник получил от нас)
        acked_by_peer = self._process_acks(ack, ack_bits)

        # 2. Обновляем нашу статистику принятых пакетов (если собеседник просил Ack)
        if flags & FLAG_ACK_REQ:
            self._update_remote_seq(seq)

        # 3. Защита от повторной обработки дубликатов (актуально для режимов №3 и №4)
        if seq in self.processed_seqs:
            return False, acked_by_peer

        self.processed_seqs.add(seq)
        # Очищаем старые записи, чтобы set не рос бесконечно
        if len(self.processed_seqs) > 1024:
            min_keep = max(0, self.remote_seq - 512)
            self.processed_seqs = {s for s in self.processed_seqs if s > min_keep}

        return True, acked_by_peer

    def _update_remote_seq(self, seq: int):
        if seq > self.remote_seq:
            diff = seq - self.remote_seq
            if diff < 32:
                self.ack_bits = ((self.ack_bits << diff) | (1 << (diff - 1))) & 0xFFFFFFFF
            else:
                self.ack_bits = 0
            self.remote_seq = seq
        elif seq < self.remote_seq:
            diff = self.remote_seq - seq
            if diff <= 32:
                self.ack_bits |= (1 << (diff - 1))

    def _process_acks(self, ack: int, ack_bits: int) -> list[int]:
        confirmed = []
        if ack in self.unacked:
            del self.unacked[ack]
            confirmed.append(ack)

        for i in range(32):
            if ack_bits & (1 << i):
                prev_seq = ack - (i + 1)
                if prev_seq in self.unacked:
                    del self.unacked[prev_seq]
                    confirmed.append(prev_seq)
        return confirmed
