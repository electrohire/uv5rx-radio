<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# UV-5RX read-only configuration capture: protocol and procedure

> **Repository note.** These are the project's protocol tools, and
> they are read-only against the radio by construction: the dump
> script sends only allowlisted handshake bytes and bounded read
> requests and has no upload path, and the address probe likewise
> sends nothing but read requests. Paths mentioned below refer to
> the project's working records; in this repository the unit 1
> records live under `docs/teardown/` and the journey log is
> `docs/journey-log.md`. Raw configuration image binaries are not
> published here; records cite their SHA-256 hashes.

Date: 2026-12-16; updated 2026-12-19 after first real contact.
Leg B of the UV-5RX internal-firmware hobby spike.
The download procedure below ran successfully against Tristen's
unit 1 on 2026-12-19 (two byte-identical captures; see
`dumps/2026-12-19-unit1/` and `dumps/DEVICES.md`). Nothing in this
directory can write to, flash, or transmit from a radio.

## Sources read

- CHIRP driver, `BF5RXRadio` (vendor Baofeng, model `5RX`), at the
  pinned revision from the teardown plan:
  https://git.hibbian.org/hibbian/chirp/tree/chirp/drivers/baofeng_wp970i.py?id=a07fb6c62db75414a4a3b04006f52e0efb0c450c
- CHIRP common Baofeng download code (note: retrieved at a different
  revision id than the pinned driver; the download leg is the long
  established family code, but the revision mismatch is on the record):
  https://git.hibbian.org/hibbian/chirp/tree/chirp/drivers/baofeng_common.py?id=261582ca78b59d466b32f3b5ab0e0e20fd314d26
- Development issue: https://chirpmyradio.com/issues/11046
  A UV-5RX and an M-5R were both read successfully during development
  in January 2024; the reporter used a Prolific PL2303 cable on
  Windows 10. Model selection is Baofeng / 5RX.

Protocol facts below are paraphrased from that GPL source; the script
in this directory is an original implementation of the download leg.

## What the 5RX class actually is in CHIRP

`BF5RXRadio` inherits BF-A58S, which inherits WP970I. It overrides only
the magic and the valid bands (108-136, 136-174, 200-260, 350-390,
400-520 MHz). Everything else, memory size, block size, image map, is
WP970I family. This is protocol evidence only; it identifies no chip.

## Serial parameters

- 9600 baud, no parity, 1.5 second read timeout: set explicitly by
  the driver.
- 8 data bits, 1 stop bit, no flow control: not set by the driver;
  these are the defaults CHIRP opens the pyserial port with. Our
  script sets 8N1 and no flow control explicitly.
- Before the handshake CHIRP drains up to 256 stale bytes with a
  5 ms timeout.
- 50 ms pause after acknowledging each block.

## Handshake, byte for byte

Magic for the 5RX is the UV-S9X3 magic, 7 bytes:
`50 BB FF 20 12 07 25`

1. Host sends the magic. Radio replies one byte, `06` (ACK).
2. Host sends `02`. Radio replies 8 identification bytes, which must
   start `AA` and end `DD`. CHIRP does not interpret the middle 6
   bytes; we preserve all 8 verbatim.
3. Host sends `06`. Radio replies `06`. The radio is in clone mode.

## Block reads actually performed

A read request is 4 bytes: `53` ('S'), address high, address low,
length. The radio answers a 4-byte header (`58` 'X', address, length)
followed by the data. The host then sends `06` and pauses 50 ms.

ACK ordering matters and is easy to get wrong: the very first read
request is answered with the header directly, no ACK in front. Every
later request is answered `06` first, then the header and data. The
script reproduces exactly that order.

Download sequence:

1. Pre-read `0x1E80`, 0x40 bytes, discarded. CHIRP's comment says some
   radios return bad auxiliary-area data unless a block outside the
   auxiliary area (which starts at 0x1EC0) is read first.
2. Pre-read `0x1EC0`, 0x40 bytes. Bytes 48-61 of this block are the
   firmware version at `0x1EF0`, 14 bytes.
3. Pre-read `0x1FC0`, 0x40 bytes. If byte 15 (address `0x1FCF`) is
   `FF`, CHIRP treats the radio as a dropped-byte radio: in 0x40-byte
   reads such radios drop 0x1FCF, shift the rest forward, and pad the
   end. Note this is a heuristic; a legitimate `FF` there would also
   trigger it, and the workaround below is harmless either way.
4. Full image: `0x0000` to `0x2000` (8 KiB) in 0x40-byte blocks,
   128 blocks. Dropped-byte radios instead read `0x0000-0x1FC0` in
   0x40-byte blocks, then `0x1FC0-0x2000` in four 0x10-byte blocks.

Important correction to a common reading of the driver: the `_ranges`
list in the WP970I class (`0x0000-0x0DF0`, `0x0E00-0x1800`,
`0x1EE0-0x1EF0`, `0x1F60-0x1F70`, `0x1F80-0x1F90`, `0x1FC0-0x1FD0`)
is the upload range list, not the download. The download reads the
whole 8 KiB, gaps and opaque bytes included. This project implements
no upload at all.

CHIRP appends the 8 identification bytes after the image, so its raw
clone payload is 0x2008 bytes; saved `.img` files can be larger again
because of metadata. Our script saves the clean 8192-byte image, the
8 ident bytes separately, and a JSON fingerprint, and hashes both the
image alone and image-plus-ident.

## Image map (WP970I structure, as inherited)

| Address | Contents |
|---|---|
| 0x0000 | 128 channels, 16 bytes each (to 0x0800) |
| 0x0B00 | 15 PTT-ID / signal codes, 16 bytes each |
| 0x0CAA | ANI code and DTMF timing |
| 0x0E20 | Settings (squelch, step, save, VOX, display, menus, etc.) |
| 0x0E76 | Work-mode A/B channel numbers |
| 0x0F00 | VFO A and B state, 32 bytes each |
| 0x0F4E | Broadcast FM preset (u16, encoding varies by era) |
| 0x1000 | 128 channel names, 16 bytes each, 7-char name first (to 0x1800) |
| 0x1ED0 | 6+power-on message, two 7-char lines |
| 0x1EE0 | Power-on message, two 7-char lines |
| 0x1EF0 | Firmware message, two 7-char lines, 14 bytes |
| 0x1F60 | VHF squelch thresholds, 10 bytes (level 0 read-only in CHIRP) |
| 0x1F80 | UHF squelch thresholds, 10 bytes |
| 0x1FC0 | Band limits, VHF / UHF / VHF2, 5 bytes each (to 0x1FCF) |

Firmware version parsing: 14 bytes at 0x1EF0, shown as two
7-character lines with non-ASCII replaced by spaces, not editable in
CHIRP. The 5RX class carries no `_fileid` list, so CHIRP cannot
recognize a bare old-style 5RX image by firmware bytes alone; it relies
on saved-file metadata. That is one more reason to keep our JSON
fingerprint beside every binary.

## What must be preserved

The whole 8192 bytes plus the 8 ident bytes, per unit, before the case
is opened. Specifically opaque and possibly factory or service data:

- Auxiliary areas CHIRP itself compares before it will trust an image:
  `0x1F00-0x1F60`, `0x1F70-0x1F80`, `0x1F90-0x1FC0`.
- All gaps between named structures, including `0x1800-0x1ED0`,
  `0x0800-0x0B00`, and the tail after the band limits.
- Squelch thresholds and band limits, which are named but still
  per-unit service data.

CHIRP does not prove which opaque bytes are frequency, deviation,
power, RSSI, or battery calibration, or that any of them are. Preserve
first, interpret later, never normalize an image.

## Cable needed

A purpose-built Kenwood K1 two-pin programming cable, after confirming
the actual unit really has the K1 jack (teardown plan Phase 0). The
plan's candidate is the BTECH PC03 FTDI cable; the CHIRP issue reporter
succeeded with a Prolific PL2303 cable, so FTDI is a reliability
preference, not a protocol requirement. An FTDI FT231X K1 cable
was validated on Tristen's unit 1 on 2026-12-19.

Voltage levels: the driver says nothing electrical, and no UV-5RX
measurement is on record. Do not improvise with a bare RS-232 port or
an unmeasured 5 V TTL adapter. Use the purpose-built K1 cable, or
measure the jack first with the logic analyzer / scope during Phase 0.
If a home-made interface is ever wanted, levels and pinout get measured
on the actual unit first, not copied from a sibling.

## Procedure, ready to run

Recommended order (recommended): CHIRP first, because its download is
proven on this model; our script second, for the clean binary and
hashes. If they disagree, keep both and stop to compare.

Safety: download only, never upload. No PTT, no transmit, antenna
state does not matter for a cable read but do not key the radio.
Charged battery, radio off the charger, no other program holding the
serial port. Seat the K1 plug fully; a partly seated plug is the
classic Baofeng no-response cause.

1. Photograph labels and the firmware screen first (plan Phase 0), and
   write down the unit's local ID.
2. Radio off. Connect the cable to radio and computer. Radio on.
   (CHIRP's own prompt order.)
3. CHIRP: vendor Baofeng, model 5RX, correct port, Download From
   Radio. Save the unedited `.img` immediately, before touching any
   setting. Note the firmware message lines CHIRP shows.
4. Power-cycle the radio, then run our script on Linux:

   `python3 uv5rx_readonly_dump.py --port /dev/ttyUSB0 --out uv5rx-unit1-YYYY-MM-DD.bin`

   Stdlib only, POSIX termios, no pyserial needed. On Windows use
   CHIRP alone and hash the `.img`.
5. Run the script a second time to a different filename and compare
   SHA-256. Identical hashes with the radio untouched between runs is
   the acceptance check. If they differ, preserve both, record what
   changed, and do not open the case on a single unverified capture.
6. Record in the as-built file: unit ID, date, cable, port, ident hex,
   firmware lines, dropped-byte flag, image SHA-256, CHIRP version and
   `.img` hash.

Failure reading: silence at the magic usually means cable seating,
wrong port, radio off, or wrong model family, in that order. A bad
ident or bad block header is evidence to record verbatim, not to retry
blindly with other magics. Trying sibling magics is a deliberate
decision, not a reflex, and this script will not do it.

## Adding another unit

The procedure above is family-level and needs no per-unit changes:
the magic, the block plan, the dropped-byte detection, and the
8 KiB range are properties of the WP970I/5RX class, not of one
radio. What changes per unit is only bookkeeping:

1. Give the unit the next unit number and its own folder,
   `dumps/YYYY-MM-DD-unitN/`. Never share a folder between units.
2. Record the label facts and screen strings for that unit first
   (the registry template in `dumps/DEVICES.md` lists the fields),
   including counting its TXP choices on the radio itself: the
   5RX name covers more than one variant.
3. Run the same read-only dump twice; the unit is registered only
   when the two SHA-256 hashes match. Keep the `.bin`, `.ident.bin`,
   and `.json` sidecar together.
4. Fill in the unit's registry block in `dumps/DEVICES.md` and
   decode its own config map. Expect the ident bytes, the aux
   areas, the squelch tables, and parts of the settings to differ
   from unit 1; that is normal and is exactly why images are
   per-unit.
5. **Never cross-flash or copy images between units.** Calibration
   and factory data are per-unit. (This project has no upload path
   at all; the rule binds any future step anyone proposes.)

One variant caveat: if a future unit answers with a different
firmware field or refuses this magic, that is a finding about a
different variant, not a reason to try sibling magics. Record it
and stop, per the failure-reading rules below.

Diffing two captures (same unit, before/after a keypad change) is
`uv5rx_diff.py` in this directory; see `files/
uv-5rx-controlled-diffs.md` for the run sheet.

## The script and its limits

`uv5rx_readonly_dump.py` has no upload path. Every payload sent passes
a send-allowlist: the magic, `02`, `06`, or a 4-byte read request
inside 0x0000-0x2000 with block size 0x40 or 0x10. Anything else
raises before reaching the port. The byte `58` appears only as the
expected response opcode. Existing outputs are not overwritten without
`--force`.

`test_uv5rx_readonly_dump.py` runs 7 host tests against a synthetic
mock radio implementing the expected ACK order: normal full download,
dropped-byte tail re-read, only-read-payloads audit, allowlist
refusals, bad ACK / bad ident, silence, and fingerprint plus save.
All 7 pass (2026-12-16).

What the mock proves: this script's sequencing, header checking,
firmware parsing, hashing, and refusal logic are self-consistent with
the protocol as read from CHIRP source.

What it does not prove: anything about a real UV-5RX. Not that
Tristen's unit answers this magic, not real timing or electrical
levels, not that the termios settings work with a specific cable and
driver, not what the ident or firmware bytes will say, and not that
the configuration space is a discrete EEPROM. First real contact is
still an experiment, which is why CHIRP goes first.
