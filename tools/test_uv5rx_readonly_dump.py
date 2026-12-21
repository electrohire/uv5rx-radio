#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Host tests for uv5rx_readonly_dump.py against a synthetic mock radio.

The mock implements the byte sequence CHIRP's download expects. It
proves this script's sequencing, parsing, hashing and refusal logic.
It proves nothing about a real UV-5RX, a real cable, timing, or
electrical levels. Run: python3 -m unittest -v test_uv5rx_readonly_dump
"""

import hashlib
import os
import struct
import tempfile
import unittest

import uv5rx_readonly_dump as d

IDENT = bytes([0xAA, 0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0xDD])
FIRMWARE = b"SYNTH  " + b"V0.00  "          # two 7-character lines


def synthetic_image(dropped=False):
    img = bytearray(((i * 37) + 11) & 0xFF for i in range(d.MEM_SIZE))
    img[d.FW_START:d.FW_START + 14] = FIRMWARE
    img[0x1FCF] = 0xFF if dropped else 0x42
    return bytes(img)


class MockRadio:
    """State machine matching the ACK order in CHIRP's download:
    magic -> ACK; 0x02 -> ident; ACK -> ACK; first read request ->
    header+data with no preceding ACK; after the host ACKs a block,
    the next read request is answered ACK, then header+data."""

    def __init__(self, image, ident=IDENT, magic_ack=b"\x06"):
        self.image, self.ident, self.magic_ack = image, ident, magic_ack
        self.inbox = bytearray()
        self.sent_by_host = []
        self._ident_acked = False
        self._ack_pending = False

    def drain(self):
        return b""

    def write(self, data):
        self.sent_by_host.append(bytes(data))
        if data == d.MAGIC:
            self.inbox += self.magic_ack
        elif data == b"\x02":
            self.inbox += self.ident
        elif data == d.ACK:
            if not self._ident_acked:
                self._ident_acked = True
                self.inbox += d.ACK
            else:
                self._ack_pending = True
        elif len(data) == 4 and data[0] == d.READ_OPCODE:
            _, addr, size = struct.unpack(">BHB", data)
            if self._ack_pending:
                self.inbox += d.ACK
                self._ack_pending = False
            self.inbox += struct.pack(">BHB", d.RESPONSE_OPCODE, addr, size)
            self.inbox += self.image[addr:addr + size]
        else:
            raise AssertionError(f"mock got unexpected payload {data.hex()}")

    def read_exact(self, count, timeout=d.TIMEOUT):
        out = bytes(self.inbox[:count])
        del self.inbox[:count]
        return out


def run(image, **kw):
    mock = MockRadio(image, **kw)
    reader = d.RadioReader(mock, sleep=lambda s: None)
    return mock, reader, reader.download()


class DownloadTests(unittest.TestCase):
    def test_full_download_normal(self):
        image = synthetic_image()
        mock, reader, (ident, got, fw, dropped) = run(image)
        self.assertEqual(ident, IDENT)
        self.assertEqual(got, image)
        self.assertEqual(fw, FIRMWARE)
        self.assertFalse(dropped)
        # 3 pre-reads + 128 blocks of 0x40 covering 0x0000-0x2000
        self.assertEqual(reader.requests[:3],
                         [(0x1E80, 0x40), (0x1EC0, 0x40), (0x1FC0, 0x40)])
        self.assertEqual(reader.requests[3:],
                         [(a, 0x40) for a in range(0, 0x2000, 0x40)])
        self.assertEqual(mock.inbox, bytearray())   # nothing left over

    def test_dropped_byte_rereads_tail_in_16_byte_blocks(self):
        image = synthetic_image(dropped=True)
        _, reader, (_, got, _, dropped) = run(image)
        self.assertTrue(dropped)
        self.assertEqual(got, image)
        self.assertEqual(reader.requests[-4:],
                         [(a, 0x10) for a in range(0x1FC0, 0x2000, 0x10)])
        self.assertEqual(reader.requests[3:-4],
                         [(a, 0x40) for a in range(0, 0x1FC0, 0x40)])

    def test_only_read_payloads_ever_sent(self):
        mock, _, _ = run(synthetic_image())
        for payload in mock.sent_by_host:
            self.assertTrue(
                payload in (d.MAGIC, b"\x02", d.ACK)
                or (len(payload) == 4 and payload[0] == d.READ_OPCODE),
                payload.hex())

    def test_send_allowlist_refuses_everything_else(self):
        for bad in (bytes([0x58, 0, 0, 0x10]) + b"\x00" * 16,  # write-shaped
                    b"\x53\x20\x00\x40",      # read past end of memory
                    b"\x53\x00\x00\x20",      # unapproved block size
                    b"hello", b""):
            with self.assertRaises(d.ProtocolError):
                d._check_sendable(bad)

    def test_bad_magic_ack_and_bad_ident_fail(self):
        with self.assertRaises(d.ProtocolError):
            run(synthetic_image(), magic_ack=b"\x15")
        with self.assertRaises(d.ProtocolError):
            run(synthetic_image(), ident=b"\xaa" + b"\x00" * 7)

    def test_silence_fails_with_cable_hint(self):
        class Silent:
            def drain(self): return b""
            def write(self, data): pass
            def read_exact(self, n, timeout=d.TIMEOUT): return b""
        with self.assertRaisesRegex(d.ProtocolError, "check cable"):
            d.RadioReader(Silent(), sleep=lambda s: None).download()

    def test_fingerprint_and_save(self):
        image = synthetic_image()
        _, _, (ident, got, fw, dropped) = run(image)
        rec = d.fingerprint(ident, got, fw, dropped)
        self.assertEqual(rec["image_sha256"],
                         hashlib.sha256(image).hexdigest())
        self.assertEqual(rec["image_bytes"], 8192)
        self.assertEqual((rec["firmware_line1"], rec["firmware_line2"]),
                         ("SYNTH  ", "V0.00  "))
        self.assertTrue(rec["firmware_in_image_matches_preread"])
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "unit.bin")
            paths = d.save(out, ident, got, rec)
            self.assertEqual([os.path.getsize(p) for p in paths[:2]],
                             [8192, 8])
            with self.assertRaises(d.ProtocolError):   # no silent clobber
                d.save(out, ident, got, rec)


if __name__ == "__main__":
    unittest.main()
