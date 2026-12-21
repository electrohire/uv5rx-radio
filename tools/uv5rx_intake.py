#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
# SPDX-License-Identifier: Apache-2.0

"""Multi-unit intake for Baofeng 5RX / UV-5RX configuration captures.

Wraps uv5rx_readonly_dump.py: for a new physical unit it takes the
read-only dump twice, requires the two image hashes to match (the
project acceptance rule from dumps/DEVICES.md), saves both captures
with their JSON sidecars into a new per-unit folder under dumps/,
and renders a registry entry block into a staging file
(dumps/intake-<label>.md) for a human or agent to merge into
DEVICES.md. The staging file is deliberate: this script never edits
the registry itself.

Safety design (inherited, not weakened):
  * The only radio operation available here is the download leg of
    uv5rx_readonly_dump.py. There is no upload / program / erase
    path in this file, and none is reachable through it: every byte
    sent to the radio passes that module's send-allowlist.
  * An existing unit folder is never reused or overwritten; a hash
    mismatch fails loudly and keeps both captures for the record,
    but produces no staging file, so an unverified unit cannot
    enter the registry by accident.

POSIX only (termios), same as the dump script. On Windows, capture
with CHIRP and file the images by hand per protocol/README.md.
"""

from __future__ import annotations

import argparse
import datetime
import os
import re
import sys

import uv5rx_readonly_dump as d

LABEL_RE = re.compile(r"^unit[0-9]+$")


class IntakeError(RuntimeError):
    pass


def unit_folder_name(date_str: str, label: str) -> str:
    """Per-unit folder name, dumps/YYYY-MM-DD-unitN (DEVICES.md)."""
    if not LABEL_RE.match(label):
        raise IntakeError(
            f"unit label must look like 'unit2', got {label!r}")
    try:
        datetime.date.fromisoformat(date_str)
    except ValueError:
        raise IntakeError(f"date must be YYYY-MM-DD, got {date_str!r}")
    return f"{date_str}-{label}"


def image_name(label: str, index: int) -> str:
    return f"uv5rx-{label}-dump{index}.bin"


def hashes_match(record_a: dict, record_b: dict) -> bool:
    """Acceptance rule: two captures of an untouched radio, one hash."""
    return (record_a["image_sha256"] == record_b["image_sha256"]
            and record_a["ident_hex"] == record_b["ident_hex"])


def render_registry_block(meta: dict) -> str:
    """A DEVICES.md entry block in the registry's template shape.

    Fields only a capture can know are filled in; label facts (power,
    bands, battery, display) are left blank for the person holding
    the unit, exactly as the registry template leaves them.
    """
    fw = f"{meta['firmware_line1']}{meta['firmware_line2']}".strip()
    lines = [
        f"## Unit {meta['label'][4:]}",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| Unit ID | {meta['label']} |",
        "| Model (label) | |",
        f"| Serial (under-battery label) | {meta['serial']} |",
        "| Label power / voltage | |",
        "| Label bands | |",
        "| FCC ID on label | |",
        "| Battery | |",
        "| Firmware string (display, hold-3 + hold-6) | |",
        f"| Firmware field (memory, 0x1EF0) | {fw} |",
        f"| Ident bytes | {meta['ident_hex']} |",
        "| Power levels | (count the TXP choices on the radio; "
        "do not assume) |",
        "| Display | |",
        "| Ports | |",
        "| Dropped-byte quirk at 0x1FCF | "
        f"{'present' if meta['dropped_byte_0x1fcf'] else 'absent'} |",
        f"| First verified dump | {meta['date']}, "
        f"`{meta['folder']}/{meta['image_name']}` |",
        f"| Image SHA-256 | {meta['image_sha256']} |",
        f"| Image + ident SHA-256 | {meta['image_plus_ident_sha256']} |",
        f"| Cable used | {meta['port']} (see session notes) |",
        f"| Config map | `{meta['folder']}/` (decode pending) |",
        "| Role | (reference / teardown / sacrificial; only on "
        "Tristen's ruling) |",
        "| Notes | (band tests, antenna markings, anything "
        "unit-specific) |",
        "",
    ]
    return "\n".join(lines)


def render_staging(meta: dict) -> str:
    """The staging file: the registry block plus merge instructions."""
    return (
        f"# Intake staging: {meta['label']} ({meta['date']})\n"
        "\n"
        "Produced by uv5rx_intake.py from two read-only captures "
        "whose\nSHA-256 hashes matched. Merge the block below into "
        "dumps/DEVICES.md\nby hand (fill the blank label fields from "
        "the physical unit first),\nthen delete this staging file. "
        "Images are per-unit and are never copied\nbetween units.\n"
        "\n"
        f"Capture folder: `{meta['folder']}/`\n"
        f"Image: `{meta['image_name']}` "
        f"(SHA-256 {meta['image_sha256']})\n"
        "\n"
        + render_registry_block(meta)
    )


def capture_once(port: str, out_path: str) -> dict:
    """One real capture: download leg only, via the dump module."""
    transport = d.PosixSerial(port)
    try:
        ident, image, firmware, dropped = d.RadioReader(
            transport).download()
    finally:
        transport.close()
    record = d.fingerprint(ident, image, firmware, dropped)
    d.save(out_path, ident, image, record)
    return record


def run_intake(capture, dumps_dir: str, label: str, serial: str,
               date_str: str, port: str) -> dict:
    """capture(port, out_path) -> fingerprint record dict.

    Returns the merged metadata dict on success. Raises IntakeError
    on any refusal: bad label/date, folder already present, or the
    two captures disagreeing.
    """
    folder_name = unit_folder_name(date_str, label)
    folder = os.path.join(dumps_dir, folder_name)
    if os.path.exists(folder):
        raise IntakeError(
            f"{folder} already exists; each unit gets a fresh folder "
            "and captures are never overwritten")
    os.makedirs(folder)

    records = []
    for index in (1, 2):
        out = os.path.join(folder, image_name(label, index))
        records.append(capture(port, out))

    if not hashes_match(records[0], records[1]):
        raise IntakeError(
            "the two captures do NOT match: "
            f"dump1 sha256 {records[0]['image_sha256']}, "
            f"dump2 sha256 {records[1]['image_sha256']}. Both "
            f"captures are kept in {folder} for the record, but no "
            "registry staging file was written. Do not register "
            "this unit until a repeat pair matches (see "
            "protocol/README.md: cable seating first).")

    meta = dict(records[0])
    meta.update({
        "label": label,
        "serial": serial,
        "date": date_str,
        "folder": folder_name,
        "image_name": image_name(label, 1),
        "port": port,
    })
    staging = os.path.join(dumps_dir, f"intake-{label}.md")
    if os.path.exists(staging):
        raise IntakeError(
            f"{staging} already exists; merge or remove it before "
            "intaking another unit under this label")
    with open(staging, "w", encoding="utf-8") as fh:
        fh.write(render_staging(meta))
    meta["staging_path"] = staging
    meta["folder_path"] = folder
    return meta


def default_dumps_dir() -> str:
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(here, "..", "dumps"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Intake a new UV-5RX unit: two read-only dumps, "
                    "hash acceptance, per-unit folder, registry "
                    "staging file. This program cannot write to "
                    "the radio.")
    ap.add_argument("--port", required=True,
                    help="serial device, e.g. /dev/ttyUSB0")
    ap.add_argument("--unit-label", required=True,
                    help="registry label, e.g. unit2")
    ap.add_argument("--serial", required=True,
                    help="serial from the under-battery label")
    ap.add_argument("--dumps-dir", default=None,
                    help="default: ../dumps relative to this script")
    ap.add_argument("--date", default=None,
                    help="folder date, YYYY-MM-DD (default: today)")
    args = ap.parse_args(argv)

    date_str = args.date or datetime.date.today().isoformat()
    try:
        meta = run_intake(capture_once, args.dumps_dir
                          or default_dumps_dir(), args.unit_label,
                          args.serial, date_str, args.port)
    except (IntakeError, d.ProtocolError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"unit {meta['label']}: two captures match, "
          f"sha256 {meta['image_sha256']}")
    print(f"ident {meta['ident_hex']}, firmware field "
          f"{meta['firmware_line1']!r} {meta['firmware_line2']!r}, "
          f"dropped-byte quirk "
          f"{'present' if meta['dropped_byte_0x1fcf'] else 'absent'}")
    print(f"captures: {meta['folder_path']}")
    print(f"registry staging file: {meta['staging_path']} "
          "(merge into DEVICES.md by hand)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
