import sys
from pathlib import Path

import asyncio
import os
import struct
import time
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import serialization

# Поднимаемся из RUDPServer/server.py на уровень выше -> в ПутьДоПроектов
PROJECTS_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECTS_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECTS_ROOT))
import RUDPCommon.protocol as proto


SERVER_ADDR = ("127.0.0.1", 9999)
SERVER_TIMEOUT = 3.0
HANDSHAKE_RETRY = 1.0


class GameClientProtocol(asyncio.DatagramProtocol):
    def __init__(self):
        self.transport = None
        self.conn: proto.RUDPConnection | None = None
        self.connected = False
        self.disconnected_event = asyncio.Event()
        self.last_server_seen = 0.0
        self.last_handshake_attempt = 0.0
        self.tick = 0

        self.client_salt = os.urandom(8)
        self.private_key = x25519.X25519PrivateKey.generate()
        self.public_bytes = self.private_key.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw
        )

    def connection_made(self, transport):
        self.transport = transport
        self._send_hello()

    def error_received(self, exc):
        # При получении ICMP Port Unreachable помечаем соединение разорванным,
        # если мы уже были подключены
        if self.connected:
            self.disconnected_event.set()

    def connection_lost(self, exc):
        self.disconnected_event.set()

    def _send_raw(self, data: bytes):
        if not self.transport or self.transport.is_closing():
            return
        try:
            self.transport.sendto(data)
        except OSError:
            pass

    def _send_packets(self, packets: list[bytes]):
        for pkt in packets:
            self._send_raw(pkt)

    def _send_hello(self):
        self.last_handshake_attempt = time.monotonic()
        pkt = proto.pack_unencrypted(proto.PKT_HELLO, self.client_salt)
        self._send_raw(pkt)

    def datagram_received(self, data: bytes, addr):
        parsed = proto.unpack_header(data)
        if not parsed:
            return
        pkt_type, flags, seq, ack, ack_bits, client_id, body = parsed

        # Шаг 2: Получили Challenge
        if pkt_type == proto.PKT_CHALLENGE and len(body) == 48 and not self.connected:
            cookie, server_pub = body[:16], body[16:48]
            cipher = proto.derive_session_key(self.private_key, server_pub)
            self.conn = proto.RUDPConnection(cipher=cipher, client_id=0)

            connect_payload = cookie + self.client_salt + self.public_bytes
            pkt = proto.pack_unencrypted(proto.PKT_CONNECT, connect_payload)
            self._send_raw(pkt)
            return

        if not self.conn:
            return

        result = self.conn.receive_packet(data)
        if result is None:
            return

        # Любой валидный зашифрованный пакет (включая PKT_ACK_ONLY) обновляет таймер активности
        self.last_server_seen = time.monotonic()
        pkt_type, payload = result

        if pkt_type == proto.PKT_ACK_ONLY:
            return

        # Шаг 3: Подтверждение входа от сервера
        if pkt_type == proto.PKT_CONNECT_ACK and len(payload) == 2 and not self.connected:
            (cid,) = struct.unpack(">H", payload)
            self.conn.client_id = cid
            self.connected = True
            self.last_server_seen = time.monotonic()
            print(f"[Client] Соединение установлено! Мой ID: {cid}")

        # Снимок мира
        elif pkt_type == proto.PKT_SNAPSHOT and len(payload) >= 5 and self.connected:
            server_tick, count = struct.unpack(">IB", payload[:5])
            offset = 5
            players_info = []
            for _ in range(count):
                cid, x, y, hp = struct.unpack(">HffH", payload[offset:offset + 12])
                offset += 12
                players_info.append(f"ID={cid} ({x:.1f}, {y:.1f}) HP={hp}")
            if server_tick % 20 == 0:
                print(f"[Tick {server_tick}] Мир: " + " | ".join(players_info))

    async def run_session(self):
        """Ведёт одну сессию до момента обрыва связи."""
        while not self.disconnected_event.is_set():
            now = time.monotonic()

            if not self.connected:
                if now - self.last_handshake_attempt >= HANDSHAKE_RETRY:
                    print("[Client] Попытка подключения к серверу...")
                    self._send_hello()
                await asyncio.sleep(0.1)
                continue

            if now - self.last_server_seen > SERVER_TIMEOUT:
                print("[Client] Таймаут ответа от сервера!")
                break

            self.tick += 1
            self._send_packets(self.conn.poll_retransmits())

            keys_mask = 1 | 8  # W + D
            input_payload = struct.pack(">IB", self.tick, keys_mask)
            self._send_packets(self.conn.build_packets(proto.PKT_INPUT, input_payload, flags=proto.FLAG_NONE))

            if self.tick % 60 == 0:
                skill_payload = struct.pack(">H", 101)
                self._send_packets(
                    self.conn.build_packets(proto.PKT_EVENT, skill_payload, flags=proto.FLAG_REDUNDANT)
                )

            await asyncio.sleep(1.0 / 30)


async def main():
    loop = asyncio.get_running_loop()
    while True:
        transport, client_proto = await loop.create_datagram_endpoint(
            lambda: GameClientProtocol(),
            remote_addr=SERVER_ADDR
        )
        try:
            await client_proto.run_session()
        finally:
            transport.close()

        print("[Client] Пересоздание сокета и переподключение через 1 сек...")
        await asyncio.sleep(1.0)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nКлиент остановлен.")
