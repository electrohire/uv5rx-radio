#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
# SPDX-License-Identifier: Apache-2.0

"""UV-5RX address-space probe (READ-ONLY).

Question: does the clone protocol expose anything beyond the known
0x0000-0x2000 configuration space? For each probe address this script
performs a fresh handshake (magic, ident, clone-mode confirm) and then
issues the standard 'S' read request for 0x40 bytes at that address,
recording verbatim what comes back: ACK or not, header bytes, data.

It sends only the handshake bytes and 'S' read requests. It has no
write opcode. A separate script from uv5rx_readonly_dump.py because
that script's send allowlist deliberately refuses addresses at or
above 0x2000; this probe exists to test exactly that boundary.

Usage: uv5rx_addr_probe.py --port /dev/ttyUSB4
"""
from __future__ import annotations

import argparse
import struct
import sys
import time

sys.path.insert(0, ".")
from uv5rx_readonly_dump import PosixSerial, MAGIC, ACK  # noqa: E402

READ_OPCODE = 0x53  # 'S'
PROBE_ADDRS = [0x2000, 0x4000, 0x6000, 0x8000, 0xA000, 0xC000, 0xE000,
               0xFFC0, 0x1FF0]
SIZE = 0x40


def identify(t: PosixSerial) -> bytes:
    t.drain()
    t.write(MAGIC)
    ack = t.read_exact(1)
    if ack != ACK:
        raise RuntimeError(f"magic not ACKed: {ack.hex() or 'nothing'}")
    t.write(b"\x02")
    ident = t.read_exact(8)
    if len(ident) != 8:
        raise RuntimeError(f"short ident: {ident.hex()}")
    t.write(ACK)
    ack2 = t.read_exact(1)
    if ack2 != ACK:
        raise RuntimeError(f"clone-mode not confirmed: {ack2.hex()}")
    return ident


def probe(t: PosixSerial, addr: int, first: bool) -> dict:
    """One 'S' read at addr. Returns raw observations, never raises."""
    req = struct.pack(">BHB", READ_OPCODE, addr, SIZE)
    t.write(req)
    out = {"addr": f"0x{addr:04x}", "request": req.hex()}
    if not first:
        b = t.read_exact(1, timeout=0.6)
        out["pre_byte"] = b.hex() or None
    header = t.read_exact(4, timeout=0.6)
    out["header"] = header.hex() or None
    if len(header) == 4 and header[0] == 0x58:
        _, got_addr, got_len = struct.unpack(">BHB", header)
        out["header_addr"] = f"0x{got_addr:04x}"
        out["header_len"] = got_len
        data = t.read_exact(got_len, timeout=1.0)
        out["data_len"] = len(data)
        out["data_hex"] = data.hex()
        t.write(ACK)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", required=True)
    args = ap.parse_args()

    for addr in PROBE_ADDRS:
        t = PosixSerial(args.port)
        try:
            ident = identify(t)
            # First request after ident has no leading ACK (as CHIRP).
            res = probe(t, addr, first=True)
            res["ident"] = ident.hex()
            print(res, flush=True)
        except Exception as e:  # record and move on; radio may need a
            print({"addr": f"0x{addr:04x}", "error": str(e)}, flush=True)
        finally:
            t.close()
        time.sleep(8)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
