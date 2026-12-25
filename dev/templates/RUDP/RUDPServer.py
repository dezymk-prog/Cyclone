import sys
from pathlib import Path

import asyncio
import hashlib
import hmac
import os
import struct
import time
from dataclasses import dataclass, field
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import serialization

# Поднимаемся из RUDPServer/server.py на уровень выше -> в ПутьДоПроектов
PROJECTS_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECTS_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECTS_ROOT))
import RUDPCommon.protocol as proto


MAX_PLAYERS = 10
TICK_RATE = 20
TICK_INTERVAL = 1.0 / TICK_RATE
SESSION_TIMEOUT = 5.0  # Таймаут отключения при обрыве связи (сек)


@dataclass
class PlayerSession:
    client_id: int
    addr: tuple[str, int]
    client_pub: bytes  # Храним публичный ключ для отличия повтора CONNECT от нового входа
    conn: proto.RUDPConnection
    last_seen: float = field(default_factory=time.monotonic)
    x: float = 0.0
    y: float = 0.0
    hp: int = 100
    last_keys: int = 0


class GameServerProtocol(asyncio.DatagramProtocol):
    def __init__(self):
        self.transport = None
        self.server_secret = os.urandom(32)
        self.private_key = x25519.X25519PrivateKey.generate()
        self.public_bytes = self.private_key.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw
        )
        self.sessions: dict[int, PlayerSession] = {}
        self.addr_to_id: dict[tuple[str, int], int] = {}
        self.next_client_id = 1
        self.tick = 0

    def connection_made(self, transport):
        self.transport = transport
        print("Сервер запущен на 0.0.0.0:9999")

    def _make_cookie(self, addr: tuple[str, int], client_salt: bytes) -> bytes:
        msg = f"{addr[0]}:{addr[1]}".encode() + client_salt
        return hmac.new(self.server_secret, msg, hashlib.sha256).digest()[:16]

    def _send_packets(self, packets: list[bytes], addr: tuple[str, int]):
        for pkt in packets:
            self.transport.sendto(pkt, addr)

    def _remove_session(self, cid: int, reason: str):
        session = self.sessions.pop(cid, None)
        if session:
            if self.addr_to_id.get(session.addr) == cid:
                del self.addr_to_id[session.addr]
            print(f"[-] Игрок #{cid} удалён ({reason})")

    def datagram_received(self, data: bytes, addr: tuple[str, int]):
        parsed = proto.unpack_header(data)
        if not parsed:
            return
        pkt_type, flags, seq, ack, ack_bits, client_id, body = parsed

        # 1. HELLO
        if pkt_type == proto.PKT_HELLO and len(body) == 8:
            cookie = self._make_cookie(addr, body)
            resp = proto.pack_unencrypted(proto.PKT_CHALLENGE, cookie + self.public_bytes)
            self.transport.sendto(resp, addr)
            return

        # 2. CONNECT
        if pkt_type == proto.PKT_CONNECT and len(body) == 56:
            cookie, client_salt, client_pub = body[:16], body[16:24], body[24:56]
            if not hmac.compare_digest(cookie, self._make_cookie(addr, client_salt)):
                return

            existing_cid = self.addr_to_id.get(addr)
            if existing_cid and existing_cid in self.sessions:
                existing_session = self.sessions[existing_cid]
                # Если публичный ключ тот же — это просто дубль CONNECT, повторяем ACK
                if existing_session.client_pub == client_pub:
                    pkts = existing_session.conn.build_packets(
                        proto.PKT_CONNECT_ACK, struct.pack(">H", existing_cid), flags=proto.FLAG_RELIABLE
                    )
                    self._send_packets(pkts, addr)
                    return
                else:
                    # Клиент переподключился с новым ключом после обрыва — закрываем старую сессию
                    self._remove_session(existing_cid, "переподключение клиента")

            if len(self.sessions) >= MAX_PLAYERS:
                return

            cid = self.next_client_id
            self.next_client_id += 1
            cipher = proto.derive_session_key(self.private_key, client_pub)
            conn = proto.RUDPConnection(cipher=cipher, client_id=cid)
            self.sessions[cid] = PlayerSession(
                client_id=cid, addr=addr, client_pub=client_pub, conn=conn
            )
            self.addr_to_id[addr] = cid
            print(f"[+] Игрок #{cid} подключился с {addr}")

            pkts = conn.build_packets(proto.PKT_CONNECT_ACK, struct.pack(">H", cid), flags=proto.FLAG_RELIABLE)
            self._send_packets(pkts, addr)
            return

        # 3. Зашифрованный трафик (с поддержкой смены порта NAT)
        session = self.sessions.get(client_id)
        if not session:
            return

        # Сначала расшифровываем и проверяем подпись Poly1305.
        # Если пакет подлинный, мы доверяем новому адресу (NAT Rebinding).
        result = session.conn.receive_packet(data)
        if result is None:
            return

        # Обновляем привязку IP:Port, если NAT роутера сменил порт клиента
        if session.addr != addr:
            print(f"[NAT] Игрок #{session.client_id} сменил адрес: {session.addr} -> {addr}")
            if self.addr_to_id.get(session.addr) == session.client_id:
                del self.addr_to_id[session.addr]
            session.addr = addr
            self.addr_to_id[addr] = session.client_id

        session.last_seen = time.monotonic()
        pkt_type, payload = result

        if pkt_type == proto.PKT_INPUT and len(payload) == 5:
            _, keys_mask = struct.unpack(">IB", payload)
            session.last_keys = keys_mask

        elif pkt_type == proto.PKT_EVENT and len(payload) == 2:
            (skill_id,) = struct.unpack(">H", payload)
            print(f"[Event] Игрок #{session.client_id} применил умение #{skill_id}")

    async def game_loop(self):
        speed = 5.0 * TICK_INTERVAL
        while True:
            start_time = time.monotonic()
            self.tick += 1

            now = time.monotonic()
            expired = [cid for cid, s in self.sessions.items() if now - s.last_seen > SESSION_TIMEOUT]
            for cid in expired:
                self._remove_session(cid, "таймаут связи")

            for s in self.sessions.values():
                if s.last_keys & 1:
                    s.y += speed
                if s.last_keys & 2:
                    s.y -= speed
                if s.last_keys & 4:
                    s.x -= speed
                if s.last_keys & 8:
                    s.x += speed

                # Прокачиваем переотправки, дубли и пустые PKT_ACK_ONLY
                retransmits = s.conn.poll_retransmits()
                self._send_packets(retransmits, s.addr)

            if self.sessions:
                entities_data = bytearray()
                for s in self.sessions.values():
                    entities_data += struct.pack(">HffH", s.client_id, s.x, s.y, s.hp)

                snapshot_payload = struct.pack(">IB", self.tick, len(self.sessions)) + bytes(entities_data)

                for s in self.sessions.values():
                    pkts = s.conn.build_packets(proto.PKT_SNAPSHOT, snapshot_payload, flags=proto.FLAG_ACK_REQ)
                    self._send_packets(pkts, s.addr)

            elapsed = time.monotonic() - start_time
            await asyncio.sleep(max(0.0, TICK_INTERVAL - elapsed))


async def main():
    loop = asyncio.get_running_loop()
    transport, server_proto = await loop.create_datagram_endpoint(
        lambda: GameServerProtocol(),
        local_addr=("0.0.0.0", 9999)
    )
    try:
        await server_proto.game_loop()
    finally:
        transport.close()


if __name__ == "__main__":
    asyncio.run(main())
