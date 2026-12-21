#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Read-only configuration capture for a Baofeng 5RX / UV-5RX.

Protocol facts were read on 2026-12-16 from CHIRP's baofeng_wp970i.py
(BF5RXRadio) and baofeng_common.py; see README.md in this directory for
sources and the full procedure. This is an original, stdlib-only
implementation of the *download* leg only.

Safety design:
  * There is no upload / program / erase path in this file.
  * Every byte string sent to the radio passes a send-allowlist: the
    identification magic, 0x02, 0x06, or a 4-byte read request
    (0x53, addr_hi, addr_lo, length). Anything else raises before it
    reaches the port. The byte 0x58 appears only as the *expected*
    opcode in a block header received from the radio; it is never sent.
  * Existing output files are not overwritten without --force.

POSIX only (termios). On Windows, use CHIRP itself for the download.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import select
import struct
import sys
import time

# --- Protocol constants (CHIRP BF5RXRadio, inheriting WP970I) ---------------
MAGIC = bytes([0x50, 0xBB, 0xFF, 0x20, 0x12, 0x07, 0x25])  # UV-S9X3 magic
IDENT_LENGTH = 8
MEM_SIZE = 0x2000
BLOCK = 0x40
SMALL_BLOCK = 0x10          # last block only, dropped-byte radios
FW_START = 0x1EF0
FW_LENGTH = 14              # two 7-character lines
ACK = b"\x06"
READ_OPCODE = 0x53          # 'S', the only command this script can send
RESPONSE_OPCODE = 0x58      # 'X', expected from the radio, never sent
TIMEOUT = 1.5               # seconds, CHIRP STIMEOUT
BLOCK_PAUSE = 0.05          # seconds after each block ACK, as CHIRP does


class ProtocolError(RuntimeError):
    pass


def _check_sendable(data: bytes) -> bytes:
    """Allowlist gate for everything transmitted on the serial line."""
    if data in (MAGIC, b"\x02", ACK):
        return data
    if len(data) == 4 and data[0] == READ_OPCODE:
        addr = (data[1] << 8) | data[2]
        if addr < MEM_SIZE and data[3] in (BLOCK, SMALL_BLOCK):
            return data
    raise ProtocolError(f"refusing to send non-read payload: {data.hex()}")


class PosixSerial:
    """Minimal termios transport: 9600 baud, 8 data bits, no parity,
    1 stop bit, no flow control. CHIRP's driver sets only baudrate,
    parity 'N' and the 1.5 s timeout; 8N1 / no flow control are the
    pyserial defaults CHIRP opens the port with."""

    def __init__(self, path: str):
        import termios

        self._termios = termios
        self.fd = os.open(path, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        self._saved = termios.tcgetattr(self.fd)
        attrs = termios.tcgetattr(self.fd)
        attrs[0] = 0                                   # iflag: raw input
        attrs[1] = 0                                   # oflag: raw output
        attrs[2] = (termios.CS8 | termios.CREAD | termios.CLOCAL)
        attrs[3] = 0                                   # lflag: no echo/canon
        attrs[4] = termios.B9600
        attrs[5] = termios.B9600
        attrs[6][termios.VMIN] = 0
        attrs[6][termios.VTIME] = 0
        termios.tcsetattr(self.fd, termios.TCSANOW, attrs)
        termios.tcflush(self.fd, termios.TCIOFLUSH)

    def write(self, data: bytes) -> None:
        view = memoryview(data)
        while view:
            _, ready, _ = select.select([], [self.fd], [], TIMEOUT)
            if not ready:
                raise ProtocolError("serial write timed out")
            view = view[os.write(self.fd, view):]

    def read_exact(self, count: int, timeout: float = TIMEOUT) -> bytes:
        out = bytearray()
        deadline = time.monotonic() + timeout
        while len(out) < count:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            ready, _, _ = select.select([self.fd], [], [], remaining)
            if not ready:
                break
            chunk = os.read(self.fd, count - len(out))
            if chunk:
                out += chunk
        return bytes(out)

    def drain(self) -> bytes:
        # CHIRP _clean_buffer: one 256-byte read with a 5 ms timeout.
        return self.read_exact(256, timeout=0.005)

    def close(self) -> None:
        try:
            self._termios.tcsetattr(
                self.fd, self._termios.TCSANOW, self._saved)
        finally:
            os.close(self.fd)


class RadioReader:
    """Download leg. `transport` needs write(bytes), read_exact(n),
    and drain(). `sleep` is injectable so host tests run instantly."""

    def __init__(self, transport, sleep=time.sleep):
        self.t = transport
        self.sleep = sleep
        self.requests = []          # (addr, size) log, for the record

    def _send(self, data: bytes) -> None:
        self.t.write(_check_sendable(data))

    def _recv(self, count: int, what: str) -> bytes:
        data = self.t.read_exact(count)
        if len(data) != count:
            raise ProtocolError(
                f"{what}: wanted {count} bytes, got {len(data)} "
                f"({data.hex() or 'nothing'}); check cable seating, "
                "radio power, and that no other program holds the port")
        return data

    def _expect_ack(self, what: str) -> None:
        got = self._recv(1, what)
        if got != ACK:
            raise ProtocolError(f"{what}: expected ACK 06, got {got.hex()}")

    def identify(self) -> bytes:
        self.t.drain()
        self._send(MAGIC)
        self._expect_ack("magic handshake")
        self._send(b"\x02")
        ident = self._recv(IDENT_LENGTH, "identification response")
        if ident[0] != 0xAA or ident[-1] != 0xDD:
            raise ProtocolError(
                f"unexpected identification response: {ident.hex()}")
        self._send(ACK)
        self._expect_ack("clone-mode confirmation")
        return ident

    def read_block(self, addr: int, size: int, expect_ack: bool) -> bytes:
        self._send(struct.pack(">BHB", READ_OPCODE, addr, size))
        self.requests.append((addr, size))
        if expect_ack:
            self._expect_ack(f"block 0x{addr:04x} request")
        header = self._recv(4, f"block 0x{addr:04x} header")
        cmd, got_addr, got_len = struct.unpack(">BHB", header)
        if (cmd, got_addr, got_len) != (RESPONSE_OPCODE, addr, size):
            raise ProtocolError(
                f"block 0x{addr:04x}: bad header {header.hex()}")
        data = self._recv(size, f"block 0x{addr:04x} data")
        self._send(ACK)
        self.sleep(BLOCK_PAUSE)
        return data

    def download(self):
        """Returns (ident, image, firmware_preread, dropped_byte)."""
        ident = self.identify()
        # CHIRP reads 0x1E80 first and discards it: some radios return
        # bad auxiliary-area data unless a non-aux block is read first.
        # This first request is also the only one with no ACK before
        # its header. Then firmware (in the 0x1EC0 block) and the
        # dropped-byte probe (0x1FC0 block, byte 15 == 0x1FCF).
        self.read_block(0x1E80, BLOCK, expect_ack=False)
        aux = self.read_block(0x1EC0, BLOCK, expect_ack=True)
        firmware = aux[FW_START - 0x1EC0: FW_START - 0x1EC0 + FW_LENGTH]
        tail = self.read_block(0x1FC0, BLOCK, expect_ack=True)
        dropped = tail[15] == 0xFF

        image = bytearray()
        if dropped:
            # Radio drops 0x1FCF in 0x40-byte reads; CHIRP re-reads
            # the final 0x40 bytes in 0x10-byte blocks instead.
            plan = ([(a, BLOCK) for a in range(0, MEM_SIZE - BLOCK, BLOCK)]
                    + [(a, SMALL_BLOCK)
                       for a in range(MEM_SIZE - BLOCK, MEM_SIZE,
                                      SMALL_BLOCK)])
        else:
            plan = [(a, BLOCK) for a in range(0, MEM_SIZE, BLOCK)]
        for addr, size in plan:
            image += self.read_block(addr, size, expect_ack=True)
        if len(image) != MEM_SIZE:
            raise ProtocolError(f"image is {len(image)} bytes, "
                                f"expected {MEM_SIZE}")
        return ident, bytes(image), firmware, dropped


def printable(raw: bytes) -> str:
    """CHIRP shows firmware lines with non-ASCII replaced by spaces."""
    return "".join(chr(b) if 0x20 <= b <= 0x7E else " " for b in raw)


def fingerprint(ident: bytes, image: bytes, firmware: bytes,
                dropped: bool) -> dict:
    return {
        "ident_hex": ident.hex(),
        "image_bytes": len(image),
        "image_sha256": hashlib.sha256(image).hexdigest(),
        "image_plus_ident_sha256":
            hashlib.sha256(image + ident).hexdigest(),
        "firmware_hex": firmware.hex(),
        "firmware_line1": printable(firmware[:7]),
        "firmware_line2": printable(firmware[7:14]),
        "firmware_in_image_matches_preread":
            image[FW_START:FW_START + FW_LENGTH] == firmware,
        "dropped_byte_0x1fcf": dropped,
        "poweron_msg_hex": image[0x1EE0:0x1EEE].hex(),
        "six_poweron_msg_hex": image[0x1ED0:0x1EDE].hex(),
        "squelch_vhf_hex": image[0x1F60:0x1F6A].hex(),
        "squelch_uhf_hex": image[0x1F80:0x1F8A].hex(),
        "limits_hex": image[0x1FC0:0x1FCF].hex(),
        "aux_sha256": {
            "0x1f00_0x1f60": hashlib.sha256(image[0x1F00:0x1F60]).hexdigest(),
            "0x1f70_0x1f80": hashlib.sha256(image[0x1F70:0x1F80]).hexdigest(),
            "0x1f90_0x1fc0": hashlib.sha256(image[0x1F90:0x1FC0]).hexdigest(),
        },
    }


def save(out: str, ident: bytes, image: bytes, record: dict,
         force: bool = False) -> list:
    paths = [out, out + ".ident.bin", out + ".json"]
    existing = [p for p in paths if os.path.exists(p)]
    if existing and not force:
        raise ProtocolError(
            f"refusing to overwrite {existing}; pick a new name or "
            "pass --force")
    with open(out, "wb") as fh:
        fh.write(image)
    with open(out + ".ident.bin", "wb") as fh:
        fh.write(ident)
    with open(out + ".json", "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=2)
        fh.write("\n")
    return paths


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Read-only Baofeng 5RX configuration dump. "
                    "This program cannot write to the radio.")
    ap.add_argument("--port", required=True,
                    help="serial device, e.g. /dev/ttyUSB0")
    ap.add_argument("--out", required=True,
                    help="output image path, e.g. uv5rx-unit1-2026-12-17.bin")
    ap.add_argument("--force", action="store_true",
                    help="allow overwriting existing output files")
    args = ap.parse_args(argv)

    transport = PosixSerial(args.port)
    try:
        ident, image, firmware, dropped = RadioReader(transport).download()
    finally:
        transport.close()
    record = fingerprint(ident, image, firmware, dropped)
    paths = save(args.out, ident, image, record, force=args.force)
    print(json.dumps(record, indent=2))
    if not record["firmware_in_image_matches_preread"]:
        print("WARNING: firmware bytes in the full image differ from "
              "the pre-read; keep both records and repeat the capture",
              file=sys.stderr)
    print("wrote: " + ", ".join(paths))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ProtocolError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
