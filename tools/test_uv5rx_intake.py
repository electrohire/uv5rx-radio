#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Host tests for uv5rx_intake.py.

The radio layer is replaced by a stub capture that writes synthetic
images through uv5rx_readonly_dump.save, so these tests prove the
intake bookkeeping only: folder naming, the two-hash acceptance
rule, loud failure on mismatch, and the registry staging block.
They prove nothing about a real radio or cable.
Run: python3 -m unittest -v test_uv5rx_intake
"""

import os
import tempfile
import unittest

import uv5rx_intake as k
import uv5rx_readonly_dump as d

IDENT = bytes([0xAA, 0x30, 0x76, 0x04, 0x00, 0x05, 0x20, 0xDD])
FIRMWARE = b"HN5RV01" + b"1      "


def synthetic_image(fill=0):
    img = bytearray(((i * 37) + 11 + fill) & 0xFF
                    for i in range(d.MEM_SIZE))
    img[d.FW_START:d.FW_START + 14] = FIRMWARE
    img[0x1FCF] = 0x15
    return bytes(img)


def make_capture(images):
    """Stub capture(port, out) serving the given images in order,
    through the real fingerprint/save path of the dump module."""
    calls = []

    def capture(port, out):
        image = images[len(calls)]
        calls.append(out)
        record = d.fingerprint(IDENT, image, FIRMWARE, True)
        d.save(out, IDENT, image, record)
        return record

    capture.calls = calls
    return capture


class FolderNamingTests(unittest.TestCase):
    def test_folder_name_follows_registry_convention(self):
        self.assertEqual(k.unit_folder_name("2026-12-20", "unit2"),
                         "2026-12-20-unit2")
        self.assertEqual(k.image_name("unit2", 1),
                         "uv5rx-unit2-dump1.bin")

    def test_bad_label_and_date_refused(self):
        for label in ("radio2", "unit", "unit-2", "UNIT2", ""):
            with self.assertRaises(k.IntakeError):
                k.unit_folder_name("2026-12-20", label)
        with self.assertRaises(k.IntakeError):
            k.unit_folder_name("20-12-2026", "unit2")


class HashAcceptanceTests(unittest.TestCase):
    def test_matching_records_accepted(self):
        rec = {"image_sha256": "a" * 64, "ident_hex": "aa"}
        self.assertTrue(k.hashes_match(rec, dict(rec)))

    def test_mismatch_rejected_on_hash_or_ident(self):
        rec = {"image_sha256": "a" * 64, "ident_hex": "aa"}
        self.assertFalse(k.hashes_match(
            rec, {"image_sha256": "b" * 64, "ident_hex": "aa"}))
        self.assertFalse(k.hashes_match(
            rec, {"image_sha256": "a" * 64, "ident_hex": "bb"}))


class RunIntakeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dumps = self.tmp.name

    def run_it(self, images, **kw):
        capture = make_capture(images)
        meta = k.run_intake(capture, self.dumps, "unit2", "SN123",
                            "2026-12-20", "/dev/ttyUSB9")
        return capture, meta

    def test_success_writes_folder_captures_and_staging(self):
        image = synthetic_image()
        capture, meta = self.run_it([image, image])
        self.assertEqual(len(capture.calls), 2)   # exactly two dumps
        folder = os.path.join(self.dumps, "2026-12-20-unit2")
        for name in ("uv5rx-unit2-dump1.bin",
                     "uv5rx-unit2-dump1.bin.ident.bin",
                     "uv5rx-unit2-dump1.bin.json",
                     "uv5rx-unit2-dump2.bin",
                     "uv5rx-unit2-dump2.bin.json"):
            self.assertTrue(os.path.exists(os.path.join(folder, name)),
                            name)
        self.assertEqual(
            os.path.getsize(os.path.join(
                folder, "uv5rx-unit2-dump1.bin")), 8192)
        staging = os.path.join(self.dumps, "intake-unit2.md")
        self.assertTrue(os.path.exists(staging))
        with open(staging, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("SN123", text)
        self.assertIn(meta["image_sha256"], text)
        self.assertIn("aa307604000520dd", text)
        self.assertIn("HN5RV011", text)
        self.assertIn("## Unit 2", text)

    def test_mismatch_fails_loudly_and_writes_no_staging(self):
        with self.assertRaisesRegex(k.IntakeError, "do NOT match"):
            self.run_it([synthetic_image(0), synthetic_image(1)])
        self.assertFalse(os.path.exists(
            os.path.join(self.dumps, "intake-unit2.md")))
        # both captures are kept for the record
        folder = os.path.join(self.dumps, "2026-12-20-unit2")
        self.assertTrue(os.path.exists(
            os.path.join(folder, "uv5rx-unit2-dump2.bin")))

    def test_existing_folder_refused_before_any_capture(self):
        os.makedirs(os.path.join(self.dumps, "2026-12-20-unit2"))
        capture = make_capture([synthetic_image()] * 2)
        with self.assertRaisesRegex(k.IntakeError, "already exists"):
            k.run_intake(capture, self.dumps, "unit2", "SN123",
                         "2026-12-20", "/dev/ttyUSB9")
        self.assertEqual(capture.calls, [])

    def test_registry_block_leaves_label_facts_blank(self):
        meta = {
            "label": "unit3", "serial": "SN9", "date": "2026-12-21",
            "folder": "2026-12-21-unit3",
            "image_name": "uv5rx-unit3-dump1.bin",
            "image_sha256": "c" * 64,
            "image_plus_ident_sha256": "d" * 64,
            "ident_hex": "aa307604000520dd",
            "firmware_line1": "HN5RV01", "firmware_line2": "1      ",
            "dropped_byte_0x1fcf": False, "port": "/dev/ttyUSB0",
        }
        block = k.render_registry_block(meta)
        self.assertIn("| Dropped-byte quirk at 0x1FCF | absent |",
                      block)
        self.assertIn("| Label bands | |", block)
        self.assertIn("never", k.render_staging(meta))


if __name__ == "__main__":
    unittest.main()
