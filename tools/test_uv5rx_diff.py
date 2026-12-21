#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Host tests for uv5rx_diff.py, using synthetic image pairs.

No radio involved. Run: python3 -m unittest test_uv5rx_diff -v
"""

import unittest

import uv5rx_diff as d

SIZE = 0x2000


def blank(fill=0xFF):
    return bytearray([fill]) * 1 if False else bytearray([fill] * SIZE)


def pair(*changes):
    """changes: (offset, new_value). Returns (old_bytes, new_bytes)."""
    a = blank()
    b = blank()
    for off, val in changes:
        b[off] = val
    return bytes(a), bytes(b)


class TestDiff(unittest.TestCase):
    def test_identical_pair(self):
        a, b = pair()
        self.assertEqual(d.find_diff_ranges(a, b), [])
        self.assertIn("IDENTICAL", d.format_diff(a, b, "a", "b"))

    def test_settings_byte_change(self):
        a, b = pair((0x0E20, 0x05))  # squelch byte
        self.assertEqual(d.find_diff_ranges(a, b), [(0x0E20, 0x0E21)])
        out = d.format_diff(a, b, "base", "sql5")
        self.assertIn("squelch (SQL)", out)
        self.assertIn("ff", out)
        self.assertIn("05", out)

    def test_channel_byte_change(self):
        off = 16 * 9 + 2  # channel 10, byte 2
        a, b = pair((off, 0x46))
        self.assertEqual(d.find_diff_ranges(a, b), [(off, off + 1)])
        self.assertIn("channel 10", d.format_diff(a, b, "a", "b"))

    def test_aux_byte_change(self):
        a, b = pair((0x1F10, 0x42))
        self.assertEqual(d.find_diff_ranges(a, b), [(0x1F10, 0x1F11)])
        self.assertIn("aux area 1", d.format_diff(a, b, "a", "b"))

    def test_adjacent_changes_coalesce(self):
        a, b = pair((0x0E20, 1), (0x0E21, 2), (0x0E22, 3), (0x1000, 65))
        self.assertEqual(d.find_diff_ranges(a, b),
                         [(0x0E20, 0x0E23), (0x1000, 0x1001)])

    def test_change_at_image_end(self):
        a, b = pair((SIZE - 1, 0x00))
        self.assertEqual(d.find_diff_ranges(a, b), [(SIZE - 1, SIZE)])

    def test_length_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            d.find_diff_ranges(b"\x00" * 16, b"\x00" * 17)

    def test_region_labels(self):
        self.assertIn("VFO A", d.region_label(0x0F08))
        self.assertIn("band limits", d.region_label(0x1FC5))
        self.assertIn("firmware message", d.region_label(0x1EF5))
        self.assertIn("name slot", d.region_label(0x1000))


if __name__ == "__main__":
    unittest.main()
