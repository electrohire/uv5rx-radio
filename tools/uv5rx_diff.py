#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Byte-level diff for Baofeng 5RX / UV-5RX configuration images.

Companion to uv5rx_readonly_dump.py. Takes two image files captured
with that script (read-only captures; this tool never touches a
radio), finds every differing byte range, and annotates each range
with the WP970I-family memory-map region it falls in, using the map
decoded and evidence-labeled in dumps/2026-12-19-unit1/
unit1-config-map.md.

Purpose: the controlled-diff protocol (files/
uv-5rx-controlled-diffs.md). One setting is changed on the radio
keypad, a fresh dump is taken, and this tool shows exactly which
bytes moved. A change that moves exactly the expected bytes promotes
a map entry from MAP-ONLY to PROVEN.

Stdlib only. Exit status: 0 = images identical, 1 = differences
found, 2 = usage / input error.
"""

from __future__ import annotations

import argparse
import sys

# --- Memory-map regions (WP970I family, per unit1-config-map.md) ------------
# (start, end_exclusive, label). Finer labels are computed dynamically
# for channels, channel names, and individual settings bytes.
REGIONS = [
    (0x0000, 0x0800, "channels (128 x 16 bytes)"),
    (0x0800, 0x0B00, "gap, all 0xFF in unit 1"),
    (0x0B00, 0x0BF0, "PTT-ID / signal codes (15 x 16 bytes)"),
    (0x0BF0, 0x0CAA, "gap (small structured tail at 0x0C7E-0x0CA9)"),
    (0x0CAA, 0x0CBA, "ANI code and DTMF timing"),
    (0x0CBA, 0x0E20, "gap, all 0xFF in unit 1"),
    (0x0E20, 0x0E4E, "settings block"),
    (0x0E4E, 0x0E76, "settings tail / reserved (0x80 0x00 then 0xFF)"),
    (0x0E76, 0x0E78, "work-mode A/B channel numbers"),
    (0x0E78, 0x0F00, "gap, all 0xFF in unit 1"),
    (0x0F00, 0x0F20, "VFO A state"),
    (0x0F20, 0x0F40, "VFO B state"),
    (0x0F40, 0x0F4E, "gap, all 0xFF in unit 1"),
    (0x0F4E, 0x0F50, "broadcast FM preset"),
    (0x0F50, 0x1000, "gap, all 0xFF in unit 1"),
    (0x1000, 0x1800, "channel names (128 x 16 bytes)"),
    (0x1800, 0x1ED0, "gap (structured records at 0x1E80-0x1EBB)"),
    (0x1ED0, 0x1EDE, "6+power-on message"),
    (0x1EDE, 0x1EE0, "gap"),
    (0x1EE0, 0x1EEE, "power-on message"),
    (0x1EEE, 0x1EF0, "gap"),
    (0x1EF0, 0x1EFE, "firmware message field"),
    (0x1EFE, 0x1F00, "gap"),
    (0x1F00, 0x1F60, "aux area 1 (opaque, per-unit; calibration candidate)"),
    (0x1F60, 0x1F6A, "VHF squelch thresholds"),
    (0x1F6A, 0x1F80, "aux area 2 (opaque, per-unit)"),
    (0x1F80, 0x1F8A, "UHF squelch thresholds"),
    (0x1F8A, 0x1FC0, "aux area 3 (opaque, per-unit)"),
    (0x1FC0, 0x1FCF, "band limits (VHF / UHF / VHF2)"),
    (0x1FCF, 0x2000, "tail (0x1FCF single byte, then 0xFF / 0x00 fill)"),
]

# Settings block fields, offset -> name (WP970I struct at 0x0E20).
SETTINGS_FIELDS = {
    0x0E20: "squelch (SQL)", 0x0E21: "step", 0x0E22: "unknown_e22",
    0x0E23: "save (SAVE)", 0x0E24: "vox (VOX)", 0x0E25: "unknown_e25",
    0x0E26: "abr (ABR)", 0x0E27: "tdr (TDR)", 0x0E28: "beep (BEEP)",
    0x0E29: "timeout (TOT)", 0x0E2E: "voice", 0x0E30: "dtmfst",
    0x0E32: "screv (scan resume, low 2 bits)", 0x0E33: "pttid",
    0x0E34: "pttlt", 0x0E35: "mdfa", 0x0E36: "mdfb", 0x0E37: "bcl",
    0x0E38: "autolk", 0x0E39: "sftd", 0x0E3D: "wtled", 0x0E3E: "rxled",
    0x0E3F: "txled", 0x0E40: "almod", 0x0E41: "band (settings)",
    0x0E42: "tdrab", 0x0E43: "ste", 0x0E44: "rpste", 0x0E45: "rptrl",
    0x0E46: "ponmsg", 0x0E47: "roger", 0x0E48: "rogerrx",
    0x0E49: "tdrch", 0x0E4A: "display/flags byte e4a",
    0x0E4B: "flags byte e4b", 0x0E4C: "workmode", 0x0E4D: "keylock",
}
for _off in (0x0E2A, 0x0E2B, 0x0E2C, 0x0E2D):
    SETTINGS_FIELDS[_off] = "unknown_e2a"
for _off in (0x0E3A, 0x0E3B, 0x0E3C):
    SETTINGS_FIELDS[_off] = "unknown_e3a"
SETTINGS_FIELDS[0x0E2F] = "unknown_e2f"
SETTINGS_FIELDS[0x0E31] = "unknown_e31"


def region_label(addr: int) -> str:
    """Map annotation for a single address."""
    for start, end, label in REGIONS:
        if start <= addr < end:
            if start == 0x0000:
                return f"channel {addr // 16 + 1} (byte {addr % 16} of 16)"
            if start == 0x1000:
                return (f"channel {((addr - 0x1000) // 16) + 1} name slot "
                        f"(byte {(addr - 0x1000) % 16} of 16)")
            if start == 0x0E20:
                return "settings: " + SETTINGS_FIELDS.get(
                    addr, f"byte 0x{addr:04X}")
            return label
    return "outside known regions"


def find_diff_ranges(a: bytes, b: bytes) -> list:
    """Return [(start, end_exclusive), ...] of maximal differing runs."""
    if len(a) != len(b):
        raise ValueError(
            f"image lengths differ: {len(a)} vs {len(b)} bytes; "
            "only equal-length captures can be diffed")
    ranges = []
    start = None
    for i in range(len(a)):
        if a[i] != b[i]:
            if start is None:
                start = i
        elif start is not None:
            ranges.append((start, i))
            start = None
    if start is not None:
        ranges.append((start, len(a)))
    return ranges


def format_diff(a: bytes, b: bytes, label_a: str, label_b: str) -> str:
    ranges = find_diff_ranges(a, b)
    lines = []
    total = sum(end - start for start, end in ranges)
    lines.append(f"{label_a}: {len(a)} bytes")
    lines.append(f"{label_b}: {len(b)} bytes")
    if not ranges:
        lines.append("IDENTICAL: no differing bytes.")
        return "\n".join(lines)
    lines.append(f"{total} differing byte(s) in {len(ranges)} range(s):")
    for start, end in ranges:
        lines.append("")
        lines.append(f"0x{start:04X}-0x{end - 1:04X} "
                     f"({end - start} byte(s))  {region_label(start)}")
        if region_label(start) != region_label(end - 1):
            lines.append(f"         (range ends in: "
                         f"{region_label(end - 1)})")
        lines.append(f"  {label_a}: {a[start:end].hex()}")
        lines.append(f"  {label_b}: {b[start:end].hex()}")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Diff two UV-5RX configuration captures and "
                    "annotate changes against the WP970I memory map. "
                    "Read-only: this program never touches a radio.")
    ap.add_argument("old", help="first (baseline) image file")
    ap.add_argument("new", help="second image file")
    ap.add_argument("--label-a", default=None,
                    help="label for the first image (default: filename)")
    ap.add_argument("--label-b", default=None,
                    help="label for the second image (default: filename)")
    args = ap.parse_args(argv)

    try:
        with open(args.old, "rb") as fh:
            a = fh.read()
        with open(args.new, "rb") as fh:
            b = fh.read()
        out = format_diff(a, b, args.label_a or args.old,
                          args.label_b or args.new)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(out)
    return 0 if a == b else 1


if __name__ == "__main__":
    sys.exit(main())
