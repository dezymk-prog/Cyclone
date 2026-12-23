import struct
import time
from dataclasses import dataclass, field
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

MAGIC = 0x4D4D

# Типы пакетов
PKT_HELLO = 0
PKT_CHALLENGE = 1
PKT_CONNECT = 2
PKT_CONNECT_ACK = 3
PKT_INPUT = 4
PKT_SNAPSHOT = 5
PKT_EVENT = 6
PKT_ACK_ONLY = 7  # Пустой пакет исключительно для доставки Ack при тишине

# Флаги доставки
FLAG_NONE      = 0b00  # 1. Негарантированный, без Ack
FLAG_ACK_REQ   = 0b01  # 2. Негарантированный, с Ack
FLAG_REDUNDANT = 0b10  # 3. Гарантированный (дублированием 3x), без Ack
FLAG_RELIABLE  = 0b11  # 4. Гарантированный (переотправкой), с Ack

# Заголовок: Magic(2), Type(1), Flags(1), Seq(4), Ack(4), AckBits(4), ClientID(2) = 18 байт
HEADER_FMT = ">HBBIIIH"
HEADER_SIZE = struct.calcsize(HEADER_FMT)


def derive_session_key(private_key: x25519.X25519PrivateKey, peer_pub_bytes: bytes) -> ChaCha20Poly1305:
    peer_pub = x25519.X25519PublicKey.from_public_bytes(peer_pub_bytes)
    shared_secret = private_key.exchange(peer_pub)
    derived_key = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"mmorpg-udp-session",
    ).derive(shared_secret)
    return ChaCha20Poly1305(derived_key)


def pack_unencrypted(pkt_type: int, payload: bytes) -> bytes:
    header = struct.pack(HEADER_FMT, MAGIC, pkt_type, FLAG_NONE, 0, 0, 0, 0)
    return header + payload


def unpack_header(data: bytes):
    if len(data) < HEADER_SIZE:
        return None
    magic, pkt_type, flags, seq, ack, ack_bits, client_id = struct.unpack(HEADER_FMT, data[:HEADER_SIZE])
    if magic != MAGIC:
        return None
    return pkt_type, flags, seq, ack, ack_bits, client_id, data[HEADER_SIZE:]


@dataclass
class ReliableEvent:
    event_id: int
    pkt_type: int
    flags: int
    raw_payload: bytes
    last_sent: float
    retries: int = 0
    sent_seqs: set[int] = field(default_factory=set)


class RUDPConnection:
    """Единый транспортный и криптографический слой с поддержкой PKT_ACK_ONLY."""

    def __init__(
        self,
        cipher: ChaCha20Poly1305,
        client_id: int,
        resend_timeout: float = 0.15,
        max_retries: int = 10,
        ack_delay: float = 0.04,  # Максимальная задержка отправки Ack при тишине (40 мс)
    ):
        self.cipher = cipher
        self.client_id = client_id
        self.resend_timeout = resend_timeout
        self.max_retries = max_retries
        self.ack_delay = ack_delay

        self.send_seq = 0
        self.last_recv_seq = 0
        self.ack_bits = 0

        # Флаг для отслеживания неподтверждённых входящих пакетов
        self.ack_pending = False
        self.ack_pending_since = 0.0

        self.next_event_id = 1
        self.processed_events: set[int] = set()

        self.unacked_events: dict[int, ReliableEvent] = {}
        self.seq_to_event: dict[int, int] = {}
        self.redundant_queue: list[tuple[int, int, bytes, int]] = []

    def _encrypt_wire_packet(self, pkt_type: int, flags: int, event_id: int, raw_payload: bytes) -> tuple[int, bytes]:
        self.send_seq += 1
        seq = self.send_seq

        header = struct.pack(
            HEADER_FMT, MAGIC, pkt_type, flags, seq, self.last_recv_seq, self.ack_bits, self.client_id
        )
        # Любой исходящий пакет везёт актуальные Ack и AckBits, сбрасываем ожидание пустого Ack
        self.ack_pending = False

        inner_payload = struct.pack(">I", event_id) + raw_payload
        nonce = struct.pack(">QI", 0, seq)
        encrypted = self.cipher.encrypt(nonce, inner_payload, associated_data=header)
        return seq, header + encrypted

    def build_packets(self, pkt_type: int, payload: bytes, flags: int = FLAG_NONE) -> list[bytes]:
        wire_packets = []
        event_id = 0
        if flags & FLAG_RELIABLE:
            event_id = self.next_event_id
            self.next_event_id += 1

        seq, wire_data = self._encrypt_wire_packet(pkt_type, flags, event_id, payload)
        wire_packets.append(wire_data)

        if flags == FLAG_REDUNDANT:
            self.redundant_queue.append((event_id, pkt_type, payload, 2))
        elif flags == FLAG_RELIABLE:
            ev = ReliableEvent(
                event_id=event_id,
                pkt_type=pkt_type,
                flags=flags,
                raw_payload=payload,
                last_sent=time.monotonic(),
                sent_seqs={seq},
            )
            self.unacked_events[event_id] = ev
            self.seq_to_event[seq] = event_id

        return wire_packets

    def poll_retransmits(self) -> list[bytes]:
        """Вызывается каждый тик: возвращает дубли, переотправки и пустые PKT_ACK_ONLY."""
        now = time.monotonic()
        out = []

        # 1. Досылаем дубли для Режима №3
        next_redundant = []
        for event_id, pkt_type, payload, copies_left in self.redundant_queue:
            if copies_left > 0:
                _, wire_data = self._encrypt_wire_packet(pkt_type, FLAG_REDUNDANT, event_id, payload)
                out.append(wire_data)
                if copies_left - 1 > 0:
                    next_redundant.append((event_id, pkt_type, payload, copies_left - 1))
        self.redundant_queue = next_redundant

        # 2. Переотправляем неподтверждённые пакеты для Режима №4
        dead_events = []
        for event_id, ev in self.unacked_events.items():
            if now - ev.last_sent >= self.resend_timeout:
                if ev.retries >= self.max_retries:
                    dead_events.append(event_id)
                    continue
                ev.last_sent = now
                ev.retries += 1
                seq, wire_data = self._encrypt_wire_packet(ev.pkt_type, ev.flags, ev.event_id, ev.raw_payload)
                ev.sent_seqs.add(seq)
                self.seq_to_event[seq] = event_id
                out.append(wire_data)

        for event_id in dead_events:
            ev = self.unacked_events.pop(event_id)
            for s in ev.sent_seqs:
                self.seq_to_event.pop(s, None)

        # 3. Если есть неподтверждённый пакет от собеседника и мы ничего не отправили — шлём PKT_ACK_ONLY
        if self.ack_pending and (now - self.ack_pending_since >= self.ack_delay):
            _, ack_pkt = self._encrypt_wire_packet(PKT_ACK_ONLY, FLAG_NONE, 0, b"")
            out.append(ack_pkt)

        return out

    def receive_packet(self, raw_data: bytes) -> tuple[int, bytes] | None:
        if len(raw_data) < HEADER_SIZE + 4 + 16:
            return None

        parsed = unpack_header(raw_data)
        if not parsed:
            return None
        pkt_type, flags, seq, ack, ack_bits, _, _ = parsed

        if seq <= self.last_recv_seq - 64:
            return None

        header = raw_data[:HEADER_SIZE]
        ciphertext = raw_data[HEADER_SIZE:]
        nonce = struct.pack(">QI", 0, seq)
        try:
            decrypted = self.cipher.decrypt(nonce, ciphertext, associated_data=header)
        except Exception:
            return None

        self._process_incoming_acks(ack, ack_bits)

        if flags & FLAG_ACK_REQ:
            self._update_recv_window(seq)
            if not self.ack_pending:
                self.ack_pending = True
                self.ack_pending_since = time.monotonic()
        elif seq > self.last_recv_seq:
            self.last_recv_seq = seq

        # Пустой служебный пакет подтверждения обработан на уровне заголовка, дальше не передаём
        if pkt_type == PKT_ACK_ONLY:
            return PKT_ACK_ONLY, b""

        (event_id,) = struct.unpack(">I", decrypted[:4])
        payload = decrypted[4:]

        if event_id != 0:
            if event_id in self.processed_events:
                return None
            self.processed_events.add(event_id)
            if len(self.processed_events) > 1024:
                min_ev = self.next_event_id - 512
                self.processed_events = {e for e in self.processed_events if e > min_ev}

        return pkt_type, payload

    def _update_recv_window(self, seq: int):
        if seq > self.last_recv_seq:
            diff = seq - self.last_recv_seq
            if diff < 32:
                self.ack_bits = ((self.ack_bits << diff) | (1 << (diff - 1))) & 0xFFFFFFFF
            else:
                self.ack_bits = 0
            self.last_recv_seq = seq
        elif seq < self.last_recv_seq:
            diff = self.last_recv_seq - seq
            if diff <= 32:
                self.ack_bits |= (1 << (diff - 1))

    def _process_incoming_acks(self, ack: int, ack_bits: int):
        confirmed_seqs = [ack]
        for i in range(32):
            if ack_bits & (1 << i):
                confirmed_seqs.append(ack - (i + 1))

        for s in confirmed_seqs:
            event_id = self.seq_to_event.pop(s, None)
            if event_id and event_id in self.unacked_events:
                ev = self.unacked_events.pop(event_id)
                for old_s in ev.sent_seqs:
                    self.seq_to_event.pop(old_s, None)
