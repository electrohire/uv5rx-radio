<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# Unit 1 unknowns census: every byte region not yet attributed

Unit: Baofeng UV-5RX, S/N 5RX251241703. Image:
`uv5rx-unit1-dump1.bin`, SHA-256
`4707c951ef122e8c509aabe6cc7ebaf2a54050c68342aab31e70c4cec66d7ad3`.
Compiled 2026-12-19 (evening) from the verified image and
`unit1-config-map.md`. Every figure below was recomputed from the
image bytes for this census, not copied from the map.

## Headline

**12 regions, 575 bytes** of the 8,192-byte image have no
attributed role yet. Separately, **1,575 bytes** in the deleted
channel slots have an attributed location but an unattributed
origin (region 13). Everything else in the image is either decoded
in the config map or proven 0xFF/empty content.

**Revision, 2026-12-20** (after the controlled-diff session,
`SESSION-2026-12-20.md`): region 13 is **settled and removed**
from the unknowns (the step 8 delete wrote a full 16 x 0xFF, so
the deleted-slot residual pattern is factory fill, not delete
residue; the 1,575 bytes now have an attributed origin).
Regions 4, 5, 9, and 12 gained passive results from the
session and are re-labeled in place. One new open item was
added (region 14: the 2499 write mechanism; the field it wrote
to is attributed, the trigger is not, so it adds no
unattributed bytes). The headline count for regions 1-12 stands
at 12 regions, 575 bytes.

"Cheapest experiment" uses three routes, cheapest first:

- **Keypad diff**: a step on the controlled-diff run sheet
  (`files/uv-5rx-controlled-diffs.md`), or a new one-change step in
  the same style. Settles anything a menu, a VFO action, or a
  channel operation writes.
- **CPS operation**: perform the corresponding operation in the
  Baofeng series CPS or CHIRP on a *copy* workflow that ends in a
  re-dump of this unit (never an upload to unit 1; observe what
  the software reads/writes by comparing captures around a
  keypad change the software documents).
- **Bus capture**: logic-analyzer capture of the MCU-to-RF-chip
  bus during the operation that plausibly owns the region. Most
  expensive; reserved for calibration-candidate regions no keypad
  or CPS step can move.

A standing warning applies to regions 8-11: if any keypad diff
step moves a byte in an aux area, that is a major finding (a user
setting tied to a calibration-candidate region) and the run sheet
says stop and report.

## The regions

### 1. PTT-ID gap with structured tail, 0x0BF0-0x0CA9, 186 bytes

Hex summary: 176 bytes 0xFF, one 0x00, and one structured 16-byte
span at 0x0C80-0x0C8F: `02 02 02 ff ff 03 03 03 ff ff 01 01 09 ff
ff 00`.
Structure: an erased field with a single small record in the
middle; the record's shape (tripled values 02/03, a 01 01 09 pair)
resembles the PTT-ID code style of the block just above it at
0x0B00-0x0BEF.
Cheapest experiment: keypad diff, a new step that changes a
PTT-ID / S-CODE related setting (menu items for PTT-ID are
covered indirectly by run sheet step 8's channel save, which
writes an S-CODE index). If nothing moves, CPS operation (edit
signal codes in a CPS session against a sacrificial unit's image
workflow) before any bus capture.
Run sheet cross-reference: step 8 may touch it; no dedicated step
yet.

### 2. ANI code and DTMF timing block, 0x0CAA-0x0CB9, 16 bytes

Hex: `08 00 08 00 08 fe ff ff 03 03 ff ff ff ff ff ff`.
Structure: partially decoded by the map (ANI code `08 00 08 00
08`, aniid bits in 0xFE, dtmfon/dtmfoff = 3/3), but the decode is
unproven and the 0xFE/0xFF bytes inside a structured block are
anomalous. Counted here because no field in it is PROVEN.
Cheapest experiment: keypad diff, a new step changing the ANI /
DTMF sidetone settings (menu 30/DTMFST area of the classic map);
the settings byte dtmfst (0x0E30) is MAP-ONLY and the same step
tests both.
Run sheet cross-reference: none yet; candidate step after the
sheet's 8 steps.

### 3. Unassigned settings bytes, 12 bytes, scattered in 0x0E20-0x0E4D

Offsets and values (all 0x00): 0x0E22 (unknown_e22), 0x0E25
(unknown_e25), 0x0E2A-0x0E2D (unknown_e2a[4]), 0x0E2F
(unknown_e2f), 0x0E31 (unknown_e31), 0x0E3A-0x0E3C
(unknown_e3a[3]), 0x0E41 (named "band" in the map, meaning not
decoded).
Structure: zero-filled single bytes and short arrays interleaved
with proven settings; the classic shape of reserved fields, or of
fields this variant's firmware does not expose in its menus.
Cheapest experiment: keypad diff, free of charge: every run sheet
step's diff already covers the whole settings block, so if any of
these bytes ever moves, the step that moved it names it. No
dedicated step; CPS operation (a full CPS settings pass) is the
fallback.
Run sheet cross-reference: all steps, passively.

### 4. Settings tail / worktime area, 0x0E4E-0x0E77, 42 bytes

Hex: `80 00` then 40 bytes 0xFF (the last two, 0x0E76-0x0E77, are
the map's work-mode channel bytes mrcha/mrchb, both at the 0xFF
unset sentinel).
Structure: two lone non-FF bytes at the head, then erased space.
0x0E4E = 0x80 looks like a flags byte with one bit set; nothing
else in the area is populated on this unit.
Cheapest experiment: keypad diff, run sheet step 8 (first channel
save) and its delete revert: entering channel mode is exactly
what would populate mrcha/mrchb, and the diff will show whether
0x0E4E moves with any of steps 1-8.
Run sheet cross-reference: steps 1-8 passively; step 8 directly.
Session result, 2026-12-20: **not settled.** All 8 steps ran and
this area never moved; mrcha/mrchb stayed at the 0xFF sentinel
even through the step 8 save and delete, which were performed
from VFO mode. Entering channel (MR) mode and switching display
channels remains the attributing experiment.

### 5. VFO unknown prefix bytes, 0x0F00-0x0F07 and 0x0F20-0x0F27, 16 bytes

Hex: all 0xFF in both VFO records.
Structure: the first 8 bytes of each 32-byte VFO record are
unnamed in the map and erased on this unit. (Bit-level unknowns
also remain inside two decoded VFO bytes: the high bits of byte
31 alongside txpower3, and the unnamed byte 27/29 positions hold
0x00; these are noted here, not byte-counted.)
Cheapest experiment: keypad diff, run sheet step 7 (VFO A
frequency entry): if the radio keeps per-VFO state beyond the
decoded fields (last-used band data, a second frequency), a VFO
edit is what would write it. Switching to VFO B and editing it is
the natural follow-up step.
Run sheet cross-reference: step 7 (A side); B side is a candidate
follow-up.
Session result, 2026-12-20: steps 7 and 7b both ran (A and B
frequency edits, there and back). The prefix bytes **did not
move** in either edit, and the rest of each VFO record is now
attributed (digit frequency field PROVEN, byte 26 band bit
INFERRED, byte 31 bit 7 TXP flag PROVEN for B; see the config
map). The prefix bytes stay UNKNOWN, narrowed: they are not
written by VFO frequency entry on either side.

### 6. Broadcast FM preset, 0x0F4E-0x0F4F, 2 bytes

Hex: `ff ff`, the unset sentinel.
Structure: a 2-byte field the map names but this unit has never
populated (the FM broadcast receiver has apparently never been
tuned on it).
Cheapest experiment: keypad only, no dump step on the sheet:
tune the FM broadcast receiver once, power-cycle, re-dump. Ten
seconds at the radio; add it opportunistically to any desk
session.
Run sheet cross-reference: none; opportunistic.

### 7. Ramping records and post-record gap, 0x1E80-0x1ECF, 80 bytes

Four 16-byte records plus a 16-byte 0xFF row before the message
area:

| Record | Hex | Structure |
|---|---|---|
| 0x1E80 | `dc dc dc dc dc dc e1 e6 eb eb eb eb eb ff ff ff` | plateaus: 0xDC x6, step +5 (0xE1), +5 (0xE6), 0xEB x5, 0xFF x3 |
| 0x1E90 | `01` x13, `ff ff ff` | flat plateau |
| 0x1EA0 | identical to 0x1E80 | duplicate of record 1 |
| 0x1EB0 | `19 19 19 19 1a 1a 1c 1d 1d 20 20 ff ff ff ff ff` | slow ramp, +1 steps with repeats |
| 0x1EC0 | `ff` x16 | erased row |

Structure note: two identical ramp records (possibly one per
band or one per VFO), one flat record, one finer ramp. Monotonic
plateau-and-step shapes are what factory alignment tables look
like; calibration candidate, no role claimed.
Cheapest experiment: none on the keypad; no menu plausibly writes
here. CPS operation first (service/factory modes in the series
CPS, observed on a sacrificial unit), bus capture last (correlate
with RF behavior across frequency).
Run sheet cross-reference: none; any movement here during a
keypad step is the run sheet's stop-and-report trigger.

### 8. Aux area 1, 0x1F00-0x1F5F, 96 bytes

Hex runs: `fd`x4, `fa`x4, `fc`x2, `f8`x3, `fa`x2, `dc`, `f8`x2,
`f6`, `f5`x4, `f4`x6, `ff`x3, `01`x29, `ff`x3, `b4`x15, `96`,
`b4`x13, `ff`x3. 12 distinct byte values; no 0x00.
Structure: three sub-blocks: a descending staircase (0xFD down to
0xF4, values near the top of the byte range), a long 0x01
plateau, and a 0xB4 plateau with a single 0x96 step in the middle
(at 0x1F4F). Staircase + plateaus = swept alignment data shape.
Calibration candidate.
Cheapest experiment: CPS operation / bus capture, as region 7.
Keypad diffs only as a tripwire (see standing warning).
Run sheet cross-reference: none; tripwire only.

### 9. Aux area 2, 0x1F6A-0x1F7F, 22 bytes

Hex: `ff ff ff ff ff 3f 03 02 03 05 06 07 08 09 0b 0b 0b 0b 0b 19
19`.
Structure: sits between the two proven squelch tables. A 0x3F
marker, then a short rising sequence (03 02 03 05 06 07 08 09),
a 0x0B plateau, and a 0x19 pair. The rising-sequence shape echoes
the squelch tables it sits between; plausibly a third table
(hysteresis or RSSI steps) rather than free calibration data.
Cheapest experiment: keypad diff, run sheet step 1 (SQL 3 -> 5)
and any future SQL step: if a squelch-related table moves with
the SQL level, this is the first place to look. SQL changes the
*selected* level, not the table, so a null result is expected and
still informative; CPS service mode is the fallback.
Run sheet cross-reference: step 1, passively.
Session result, 2026-12-20: step 1 ran; this area did not move,
the expected null. Still UNKNOWN; CPS service mode is next.

### 10. Aux area 3, 0x1F8A-0x1FBF, 54 bytes

Hex runs: `ff`x5, `3f`, `03`x2, `06`, `07`, `08`, `0a`x11, `1e`,
`41`, `2d`, `31`, `6a`x2, `00`x2, `ff`, `09`, `70`, `73`, `76`,
`82`, `8e`, `a0`, `04`x3, `03`x7, `ff`x2, `00`x4.
Structure: the most varied aux region (21 distinct values): a
rising head like region 9's, an 0x0A plateau, then an embedded
stretch `1e 41 2d 31 6a 6a 00 00 ff 09 70 73 76 82 8e a0` whose
second half (70 73 76 82 8e a0) rises in widening steps, then
small plateaus and a 0x00 tail at 0x1FBC-0x1FBF, just before the
band limits at 0x1FC0.
Cheapest experiment: CPS operation / bus capture, as region 7.
The 0x00 tail next to the proven limits struct makes a
limits-adjacent role (a fourth limit, or limit checksums) the
first hypothesis a CPS band-limit edit would test.
Run sheet cross-reference: none; tripwire only.

### 11. Byte 0x1FCF, 1 byte

Value 0x15. This is the byte the dropped-byte quirk concerns: in
0x40-byte block reads the radio drops it and shifts the rest;
the value here comes from the dump script's 0x10-byte tail
re-read and is trusted.
Structure: a lone byte between the proven band-limits struct
(ends 0x1FCE) and the 0xFF tail. Position suggests a
limits-related fourth field or a checksum over the limits.
Cheapest experiment: CPS operation (a band-limit change in CPS
against a sacrificial unit, then compare); no keypad operation
edits band limits.
Run sheet cross-reference: none.

### 12. Tail, 0x1FD0-0x1FFF, 48 bytes

Hex: 32 bytes 0xFF (0x1FD0-0x1FEF), then 16 bytes 0x00
(0x1FF0-0x1FFF).
Structure: two clean fill runs of different values at the very
end of the image. The 0x00 block is the only large 0x00 area in
the image; everything else unused is 0xFF. A different fill value
usually means a different writer (factory programmer vs firmware)
or a deliberately zeroed field (counters, worktime log).
Cheapest experiment: keypad diff, passively: it is inside every
capture, so if ordinary use (power cycles, transmissions, menu
changes) ever writes here, a step diff will catch it. If the run
sheet finishes with the tail untouched, CPS operation next.
Run sheet cross-reference: all steps, passively.
Session result, 2026-12-20: the run sheet finished with the
tail untouched through all 8 steps and every revert. Still
UNKNOWN; CPS operation is the next route, per above.

### 13. Deleted-slot residual bytes: SETTLED 2026-12-20, removed from the unknowns

Channels 24-128 in the original labeling (slot indices 23-127,
105 slots): first byte 0xFF (deleted marker), bytes 1-15
byte-identical to slot 22's bytes 1-15 (`25 89 25 00 25 89 25
00 00 00 00 00 00 00 44`). Verified for all 105 slots in this
census.
Settlement: run sheet step 8 ran on 2026-12-20. The delete of
CH-001 wrote a **full 16 x 0xFF** to its slot, no residue. This
firmware's delete therefore does not produce the residual
pattern, so the pattern in the free slots is **factory fill**.
The 1,575 bytes have an attributed origin and leave the census.

### 14. The 2499 write (mechanism unknown; field attributed, trigger not)

During the 2026-12-20 session's step 3 (ABR 5 -> OFF -> 5),
VFO B's low frequency digits at 0x0F2C-0x0F2F changed from
00 00 00 00 to 02 04 09 09, making B's stored frequency
118.02499 in the (now PROVEN) 8-digit field. Tristen reported
nothing unusual at the radio. No other step wrote there except
deliberate frequency entry (step 7b overwrote the field
cleanly). What menu or firmware action wrote those digits is
unknown.
Cheapest experiment: repeat plain menu navigation (open and
exit menus without changing values, then with a change) while
re-reading after each exit and watching B's low digits; the
first navigation that moves them names the trigger.
Run sheet cross-reference: none; candidate micro-steps in any
future desk session.

## What this census does not cover

- MAP-ONLY fields (decoded, named, unproven) are not unknowns;
  they are listed in `unit1-config-map.md` and the run sheet
  promotes them. The TXP question (no global byte; VFO raw value
  3) was the largest of those and was **settled by run sheet
  step 2 on 2026-12-20**: TXP is bit 7 of the VFO state byte
  (0x0F3F on VFO B), PROVEN; see the config map and
  `SESSION-2026-12-20.md`.
- Chip-level unknowns (MCU, RF chip, bus) cannot be settled from
  the image at all; they wait on the opening gate in the RE plan.
