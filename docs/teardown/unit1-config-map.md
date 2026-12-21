<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# Unit 1 configuration map: full decode of the 2026-12-19 dump

Unit: Baofeng UV-5RX, S/N 5RX251241703 ("unit 1" in
`../../dumps/DEVICES.md`).
Image: `uv5rx-unit1-dump1.bin`, 8,192 bytes, SHA-256
`4707c951ef122e8c509aabe6cc7ebaf2a54050c68342aab31e70c4cec66d7ad3`
(two reads byte-identical; see the JSON sidecar in this folder).
Ident bytes: `aa307604000520dd`. Dropped-byte quirk at 0x1FCF:
present (handled by the dump script's small-block tail re-read).
Decoded: 2026-12-19, offline, against the WP970I-family memory map
from CHIRP's `baofeng_wp970i.py` / `baofeng_common.py` (read as text
from the source snapshot in `../../tools/`; no CHIRP code executed).

## Evidence labels

- **PROVEN**: the decoded value matches a value Tristen read off
  this physical radio (label, menus, or keypad tests, 2026-12-18),
  or two independent records agree.
- **MAP-ONLY**: the field name, encoding, and value come from the
  CHIRP WP970I map applied to this image. Plausible, internally
  consistent, not yet proven on this unit. The controlled-diff phase
  (`files/uv-5rx-controlled-diffs.md`) is what promotes these.
- **UNKNOWN**: bytes are preserved and reported verbatim; no role is
  claimed. Regions that vary per unit and are not channels or
  settings are calibration *candidates*, never conclusions.

## Headline results

- Settings block matches every value Tristen reported: **SQL 3**
  (menu 0), **ABR 5** (menu 6). No mismatches.
- **TXP (menu 2, reported HIGH) has no byte in the settings block.**
  In this family transmit power lives in the per-channel power field
  and the per-VFO power field, not in global settings. Every stored
  channel decodes to High, which is consistent with the report, and
  the VFO power field holds a raw value outside the family's valid
  set (see VFO section). **Resolved 2026-12-20** (controlled-diff
  session, `SESSION-2026-12-20.md` step 2): the menu writes bit 7
  of the VFO state byte (0x0F3F on VFO B), not the per-VFO power
  field. PROVEN for VFO B; see the VFO section.
- The firmware field in memory reads **HN5RV011**, not the
  BFB298210223MU string Tristen concatenated from the hold-3 and
  hold-6 screens. The two-line power-on message field holds
  "151123H" and "WELCOME". See the messages section; this mismatch
  is a finding, matching the documented behavior of the BFB298 unit
  in CHIRP issue 10505, whose memory field also read HN5RV011 while
  its screens showed BFB298-family strings.
- Channels 2-23 hold a factory test/default set (frequencies and
  tones sweep in patterns; no names). Channels 24-128 are in the
  deleted state. Nothing in the channel area looks user-programmed.
- VFO B holds **118.0000 MHz**, one of the frequencies Tristen
  keyed in during his 2026-12-18 band-acceptance tests. VFO A holds
  155.5000 MHz.

> **Numbering correction, 2026-12-20** (controlled-diff session,
> `SESSION-2026-12-20.md` step 8): the radio's CH-001 is slot
> index 1 (0x0010), proven by the delete emptying exactly that
> slot. Slot 0 (0x0000) is a distinct first slot, not a display
> channel. The table below was written with slot 0 labeled
> "channel 1", so its Ch column is slot index + 1: subtract 1 to
> get the radio's display channel for every populated row. The
> factory ladder is display channels **1-22**. The session also
> changed slots 0 and 1 after this decode: the final image
> (`uv5rx-unit1-final.bin`) holds a 146.520 simplex record in
> slot 0 and 16 x 0xFF in slot 1 (CH-001 deleted). This map
> describes the baseline image; the session record describes
> the changes.

## Channels, 0x0000-0x07FF (128 slots x 16 bytes)

Per-slot layout (MAP-ONLY, WP970I struct): bytes 0-3 RX frequency
(lbcd, x10 Hz), bytes 4-7 TX frequency, bytes 8-9 RX tone (ul16),
bytes 10-11 TX tone, byte 12 bits: isuhf (bit 4), scode (bits 0-3,
S-CODE = value + 1), byte 13: txtoneicon bit and unknowns, byte 14:
lowpower (bits 0-1; on this tri-band class 0 = High, 2 = Low),
byte 15 bits: wide (bit 6; 1 = wide/FM), bcl (bit 3), scan (bit 2;
1 = in scan list), pttid (bits 0-1). A slot is empty when its first
byte is 0xFF (CHIRP's rule). Tone encoding: 0 or 0xFFFF = none;
>= 0x0258 = CTCSS in 0.1 Hz; below that, DTCS code index (values
> 0x69 are reversed-polarity). Names: separate area at 0x1000,
7 chars per slot.

All 22 populated slots have RX = TX (simplex), power index 0
(High), wide = 1, scan = 1, bcl = 0, pttid = 0, byte 13 = 0x00,
byte 14 high bits = 0, and **isuhf = 0 in every slot including the
UHF ones** (MAP-ONLY anomaly: the bit does not track band here).
Every name slot in 0x1000-0x17FF is all 0xFF: no channel has a name.

| Ch | RX = TX (MHz) | RX tone | TX tone | S-CODE |
|---|---|---|---|---|
| 2 | 452.1250 | CTCSS 69.3 Hz | CTCSS 69.3 Hz | 1 |
| 3 | 453.2250 | CTCSS 91.5 Hz | CTCSS 91.5 Hz | 2 |
| 4 | 454.3250 | CTCSS 136.5 Hz | CTCSS 136.5 Hz | 3 |
| 5 | 455.4250 | CTCSS 151.4 Hz | CTCSS 151.4 Hz | 4 |
| 6 | 456.5250 | CTCSS 192.8 Hz | CTCSS 192.8 Hz | 5 |
| 7 | 457.6250 | CTCSS 241.8 Hz | CTCSS 241.8 Hz | 6 |
| 8 | 458.7250 | DTCS 025 | DTCS 025 | 7 |
| 9 | 459.8250 | DTCS 143 | DTCS 143 | 8 |
| 10 | 461.9250 | DTCS 311 | DTCS 311 | 9 |
| 11 | 462.2250 | DTCS 364 | DTCS 364 | 10 |
| 12 | 463.3250 | DTCS 523 | DTCS 523 | 11 |
| 13 | 464.4250 | DTCS 074 (rev pol) | DTCS 074 (rev pol) | 12 |
| 14 | 465.5250 | DTCS 732 (rev pol) | DTCS 732 (rev pol) | 13 |
| 15 | 402.2250 | none | none | 14 |
| 16 | 437.4250 | none | none | 15 |
| 17 | 479.9750 | none | none | 1 |
| 18 | 138.5500 | none | none | 1 |
| 19 | 157.6500 | none | none | 1 |
| 20 | 172.7500 | none | none | 1 |
| 21 | 220.5500 | none | none | 1 |
| 22 | 235.2250 | none | none | 1 |
| 23 | 258.9250 | none | none | 1 |

Reading of the pattern (inference, labeled): channels 2-14 sweep
UHF frequencies with a CTCSS-then-DTCS tone ladder and an
incrementing S-CODE, which is a factory test sequence, not user
programming. Channels 15-23 spot one frequency per band region the
radio covers (402, 437, 480, 138, 157, 172, 220, 235, 258 MHz).
All MAP-ONLY as decode; the pattern reading is inference.

Empty/deleted slots:

- Slot 0 (labeled channel 1 in the table above): all 16 bytes
  0xFF. Empty in the baseline. Per the 2026-12-20 numbering
  correction it is a distinct first slot, not radio CH-001.
- Slot indices 23-127 (labeled channels 24-128 above): first byte
  0xFF (CHIRP: empty), but bytes 1-15 are **not** erased; in every
  one of the 105 slots they are byte-identical to slot 22's
  bytes 1-15
  (`25 89 25 00 25 89 25 00 00 00 00 00 00 00 44`). PROVEN as a
  byte pattern in this image. Origin **settled 2026-12-20**: the
  step 8 delete wrote a full 16 x 0xFF with no residue, so this
  pattern is factory fill, not delete residue.

Save behavior (observed 2026-12-20, session step 8; mechanism
unknown): saving to an **empty** slot writes the full 16-byte
record. Saving over an **occupied** channel changed only the TX
frequency bytes and the TX tone (TX set to the current VFO
frequency, TX tone cleared), leaving RX frequency and RX tone
untouched; observed identically twice on CH-001 (the factory
452.125 channel). Recorded as observed behavior, not a rule.

## PTT-ID / signal codes, 0x0B00-0x0BEF (15 x 16 bytes)

MAP-ONLY. Each entry: 5 code bytes, rest 0xFF. Factory defaults:
entry 1 `02 00 02 00 02`; entry 2 `01 01 01 01 01`; entries 3-10 are
`0N` repeated 5 times (N = entry number - 1 pattern: 02,03,...,09);
entry 11 `01 02 01 02 01`; 12 `03 04 03 04 03`; 13 `05 06 05 06 05`;
14 `07 08 07 08 07`; 15 `03 00 03 00 03`. These are the 15 S-CODE
DTMF strings the channel scode field indexes.

Gap 0x0BF0-0x0CA9: 0xFF except a small structured tail at
0x0C7E-0x0CA9: `02 02 02 ff ff 03 03 03 ff ff 01 01 09 ff ff 00`
followed by 0xFF. UNKNOWN.

## ANI and DTMF timing, 0x0CAA-0x0CB9

MAP-ONLY / UNKNOWN. Raw: `08 00 08 00 08 fe ff ff 03 03 ff ff ff
ff ff ff`. Per the map: code[5] = `08 00 08 00 08`, aniid (low 2
bits of byte 5, 0xFE) = 2, dtmfon (byte 8) = 3, dtmfoff (byte 9) =
3. The 0xFE/0xFF bytes inside a supposedly structured block are
unusual; treat the whole block as not yet understood.

## Settings block, 0x0E20-0x0E4D

Raw: `03 00 00 03 00 00 05 00 01 07 00 00 00 00 01 00 03 00 00 00
05 02 02 00 00 00 00 00 00 03 01 02 00 00 01 05 05 01 00 01 00 9f
00 00 00`. Field-by-field (offset, field, raw, decoded value,
label):

| Offset | Field | Raw | Value | Label |
|---|---|---|---|---|
| 0x0E20 | squelch (menu 0 SQL) | 03 | **3** | **PROVEN** (Tristen: SQL 3; byte movement proven 2026-12-20, session step 1) |
| 0x0E21 | step | 00 | 2.5 kHz (list index 0) | MAP-ONLY |
| 0x0E22 | unknown_e22 | 00 | - | UNKNOWN |
| 0x0E23 | save (menu 3 SAVE) | 03 | menu number 3 (stored directly) | **PROVEN** (2026-12-20, session step 4: 03 -> 02 -> 03; the byte holds the menu number itself) |
| 0x0E24 | vox (menu 4 VOX) | 00 | Off | MAP-ONLY |
| 0x0E25 | unknown_e25 | 00 | - | UNKNOWN |
| 0x0E26 | abr (menu 6 ABR) | 05 | **5** | **PROVEN** (Tristen: ABR 5; byte movement proven 2026-12-20, session step 3: 05 -> 00 for OFF -> 05) |
| 0x0E27 | tdr (menu 7 TDR) | 00 | Off | MAP-ONLY |
| 0x0E28 | beep (menu 8 BEEP) | 01 | On | **PROVEN** (2026-12-20, session step 6: 01 -> 00 for Off -> 01) |
| 0x0E29 | timeout (menu 9 TOT) | 07 | 120 s; encoding seconds = (raw + 1) x 15 | **PROVEN** (2026-12-20, session step 5: raw 07 = 120 s, raw 03 = 60 s) |
| 0x0E2A-2D | unknown_e2a[4] | 00 00 00 00 | - | UNKNOWN |
| 0x0E2E | voice | 01 | English (index 1 of Off/English/Chinese) | MAP-ONLY |
| 0x0E2F | unknown_e2f | 00 | - | UNKNOWN |
| 0x0E30 | dtmfst | 03 | DT+ANI (index 3) | MAP-ONLY |
| 0x0E31 | unknown_e31 | 00 | - | UNKNOWN |
| 0x0E32 | screv (low 2 bits) | 00 | TO (index 0 of TO/CO/SE); high 6 bits 0 | MAP-ONLY |
| 0x0E33 | pttid | 00 | Off | MAP-ONLY |
| 0x0E34 | pttlt | 05 | 5 (PTT-ID delay, units per CHIRP UI: 0-50 range) | MAP-ONLY |
| 0x0E35 | mdfa | 02 | Frequency (index 2 of Channel/Name/Frequency) | MAP-ONLY |
| 0x0E36 | mdfb | 02 | Frequency | MAP-ONLY |
| 0x0E37 | bcl | 00 | Off | MAP-ONLY |
| 0x0E38 | autolk | 00 | Off | MAP-ONLY |
| 0x0E39 | sftd | 00 | Off (settings-level shift direction) | MAP-ONLY |
| 0x0E3A-3C | unknown_e3a[3] | 00 00 00 | - | UNKNOWN |
| 0x0E3D | wtled | 03 | Purple (index 3 of Off/Blue/Orange/Purple) | MAP-ONLY |
| 0x0E3E | rxled | 01 | Blue | MAP-ONLY |
| 0x0E3F | txled | 02 | Orange | MAP-ONLY |
| 0x0E40 | almod | 00 | Site | MAP-ONLY |
| 0x0E41 | band | 00 | - (named "band" in the map; meaning not decoded) | UNKNOWN |
| 0x0E42 | tdrab | 00 | Off | MAP-ONLY |
| 0x0E43 | ste | 01 | On | MAP-ONLY |
| 0x0E44 | rpste | 05 | 5 (index 5 of Off/1..10) | MAP-ONLY |
| 0x0E45 | rptrl | 05 | 500 ms (index 5) | MAP-ONLY |
| 0x0E46 | ponmsg | 01 | Message (index 1 of Full/Message) | MAP-ONLY, corroborated: the power-on message field below holds "WELCOME" |
| 0x0E47 | roger | 00 | Off | MAP-ONLY |
| 0x0E48 | rogerrx | 01 | On (CHIRP-only setting, no classic menu) | MAP-ONLY |
| 0x0E49 | tdrch | 00 | 0 | MAP-ONLY |
| 0x0E4A | displayab + flags | 9F | bit 7 (0x80) = active VFO: 1 = B active (0x9F), 0 = A active (0x1F); remaining bits per map split: displayab/fmradio/alarm/reset/menu, two unknown bit fields 0 | Bit 7 **PROVEN** (2026-12-20, session step 7); other bits MAP-ONLY |
| 0x0E4B | singleptt / vfomrlock | 00 | both 0 | MAP-ONLY |
| 0x0E4C | workmode | 00 | Frequency mode (index 0) | MAP-ONLY, corroborated by VFO state below |
| 0x0E4D | keylock | 00 | Off | MAP-ONLY |

Notes:

- There is **no global TXP byte** in this block. See headline.
- LED color fields (wtled/rxled/txled) name colors this unit's
  single-color display hardware may not implement; values are
  recorded as decoded, roles MAP-ONLY.
- Settings tail: 0x0E4E = `80`, 0x0E4F = `00`, 0x0E50-0x0E75 all
  0xFF. UNKNOWN.
- Work-mode channels at 0x0E76: `ff ff` -> mrcha = mrchb = 127,
  the unset sentinel, consistent with frequency (VFO) work mode.
  MAP-ONLY.
- Gap 0x0E78-0x0EFF: all 0xFF. PROVEN as content of this image.

## VFO state, 0x0F00-0x0F3F (2 x 32 bytes)

Layout per VFO (MAP-ONLY except where the 2026-12-20 session
promoted a field): bytes 0-7 unknown (all 0xFF here),
bytes 8-15 frequency as 8 single-digit BCD bytes (value x10 Hz)
(**PROVEN**, session steps 7 and 7b), bytes 16-21 offset (same
digit encoding, x1000 in CHIRP's UI conversion), bytes 22-23 RX
tone, 24-25 TX tone, byte 26 band bit (**INFERRED** as
0 = VHF / 1 = UHF, session step 7b), byte 28: sftd (bits 4-5),
scode (bits 0-3), byte 30: step (bits 4-6), byte 31: widenarr
(bit 6; index into Wide/Narrow), txpower3 (bits 0-1), and
**bit 7 = TXP flag (set = LOW, clear = HIGH), PROVEN for VFO B**
(session step 2).

| Field | VFO A | VFO B |
|---|---|---|
| Frequency | **155.5000 MHz** | **118.0000 MHz** |
| Offset | 0 | 0 |
| RX / TX tone | none / none | none / none |
| Band bit (byte 26) | 0 | 0 |
| Shift (sftd) | Off | Off |
| S-CODE | 1 | 1 |
| Step | 25.0 kHz (index 6) | 25.0 kHz (index 6) |
| Bandwidth | Wide (widenarr index 0) | Wide |
| Power (txpower3) | raw **3** | raw **3** |

Labels, updated 2026-12-20: both VFO frequency fields are
**PROVEN** (session steps 7 and 7b moved A 155.5000 ->
146.5200 -> back and B 118.0000 -> 440.0000 -> back, digit
field only). The band bit is **INFERRED** (0 = VHF, 1 = UHF)
from step 7b's single transition each way on VFO B (byte 0x0F3A
for B; the A-side byte 0x0F1A was not exercised). One session
anomaly is recorded in the session record: during step 3's ABR
restore, B's low frequency digits became 02 04 09 09 (stored
frequency 118.02499) with no identified cause; step 7b's full
frequency entry overwrote the field cleanly.

The VFO power raw value 3 is **outside the valid set** for this
class: CHIRP's tri-band VFO power accepts only 0 (High) and 2
(Low) and silently falls back to High for anything else. The
2026-12-20 session resolved the apparent conflict: menu TXP
does not write this field at all. It writes bit 7 of the same
byte (byte 31): on VFO B, 0x0F3F went 0x3F -> 0xBF for LOW and
back for HIGH, so bit 7 set = LOW, clear = HIGH, **PROVEN for
VFO B** (session step 2). The low bits (raw 3) remain as decoded
here, MAP-ONLY, and are not the menu's TXP storage.

Broadcast FM preset at 0x0F4E: `ff ff`, unset. Gaps 0x0F40-0x0F4D
and 0x0F50-0x0FFF: all 0xFF.

## Messages and firmware field, 0x1ED0-0x1EFF

| Offset | Field | Bytes | Text |
|---|---|---|---|
| 0x1ED0 | 6+power-on message | `31 35 31 31 32 33 48 ff ff ff ff ff ff ff` | "151123H" + 0xFF fill |
| 0x1EE0 | power-on message | `57 45 4c 43 4f 4d 45 20 20 20 20 20 20 20` | "WELCOME" + spaces |
| 0x1EF0 | firmware message | `48 4e 35 52 56 30 31 31 1d 20 20 ff ff ff` | "HN5RV011", then 0x1D, two spaces, 0xFF fill |

The firmware field does **not** contain BFB298210223MU, the string
Tristen read from the hold-3 (BFB298) and hold-6 (210223MU)
screens. In CHIRP issue 10505 the documented BFB298 unit shows the
same split: screens show BFB298-family strings while the memory
firmware field reads HN5RV011. So on this family the displayed
strings and the memory field are different data, and at most one of
them is stored in this image. PROVEN as a byte-level fact about
this image; which source the screens render from is UNKNOWN
(presumably firmware ROM, not configuration memory).

Also structured, in the "gap" before the messages: four 16-byte
records at 0x1E80, 0x1E90, 0x1EA0, 0x1EB0, e.g. 0x1E80:
`dc dc dc dc dc dc e1 e6 eb eb eb eb eb ff ff ff`, 0x1EA0 similar
with `19 19 19 19 1a 1a 1c 1d 1d 20 20` in the second half.
Ramping byte patterns like these are calibration-candidate data.
UNKNOWN; preserved verbatim. The rest of 0x1800-0x1E7F is 0xFF.

## Squelch tables, 0x1F60 / 0x1F80

MAP-ONLY (named by the map; per-unit service data; level 0 is
read-only in CHIRP):

- VHF (0x1F60-0x1F69): `00 74 75 76 77 78 79 7a 7b 7c`
  (levels 0-9: 0, 116, 117, 118, 119, 120, 121, 122, 123, 124)
- UHF (0x1F80-0x1F89): `00 5d 5e 5f 60 61 62 63 64 65`
  (levels 0-9: 0, 93, 94, 95, 96, 97, 98, 99, 100, 101)

Between/after them, bytes the map calls unknown, preserved:
0x1F6A-0x1F7F: `ff ff ff ff ff 3f 03 02 03 05 06 07 08 09 0b 0b
0b 0b 0b 19 19`; 0x1F8A-0x1F8F: `ff ff ff ff ff 3f`. These ramps
are calibration candidates. UNKNOWN.

## Band limits, 0x1FC0-0x1FCE

Parsed per the map's limit struct (1 enable byte + bbcd lower[2] +
bbcd upper[2], MHz; bbcd digits are nibble pairs, so bytes
`01 36` read as 0136 = 136):

| Limit | Raw | Enable | Lower | Upper | Label |
|---|---|---|---|---|---|
| VHF | `01 01 36 01 74` | 1 | 136 MHz | 174 MHz | **PROVEN** (matches under-battery label 136-174 and CHIRP 5RX band) |
| UHF | `01 04 00 05 20` | 1 | 400 MHz | 520 MHz | **PROVEN** (label 400-520) |
| VHF2 | `01 02 00 02 60` | 1 | 200 MHz | 260 MHz | **PROVEN** (label 220-260 covers the top; the stored 200 lower bound matches his accepted 200.000 keypad test, below the label's 220) |

Byte 0x1FCF (just past the limits struct): `15`. UNKNOWN. This is
also the byte the dropped-byte quirk concerns: in 0x40-byte block
reads the radio drops it and shifts; the value here is from the
script's 0x10-byte tail re-read. Tail 0x1FD0-0x1FEF: 0xFF;
0x1FF0-0x1FFF: 0x00. UNKNOWN.

## Aux areas (opaque, per-unit)

SHA-256 (from the dump sidecar): 0x1F00-0x1F60
`308aeaacafab...`, 0x1F70-0x1F80 `feaf6ebf8290...`,
0x1F90-0x1FC0 `ea2af986ac0e...` (full hashes in the JSON sidecar).

Contents are structured ramps and plateaus, not random data:
0x1F00-0x1F5F runs `fd fd fd fd fa fa fa fa fc fc f8 f8 f8 fa fa
dc f8 f8 f6 f5...` then long 0x01 and 0xB4 plateaus; 0x1F90-0x1FBF
runs `03 03 06 07 08 0a...` with an embedded `1e 41 2d 31 6a 6a
00 00 ff 09 70 73 76 82 8e a0` stretch. This shape is consistent
with factory calibration tables (the RE plan's calibration
candidates). No field inside any aux area is named or interpreted.
UNKNOWN throughout; preserved verbatim; never copied to another
unit.

## Region inventory (whole image)

| Range | Content | Label |
|---|---|---|
| 0x0000-0x07FF | channels (above) | MAP-ONLY decode |
| 0x0800-0x0AFF | all 0xFF | PROVEN content |
| 0x0B00-0x0BEF | PTT-ID codes | MAP-ONLY |
| 0x0BF0-0x0CA9 | 0xFF + structured tail at 0x0C7E | UNKNOWN |
| 0x0CAA-0x0CB9 | ANI / DTMF | MAP-ONLY / UNKNOWN |
| 0x0CBA-0x0E1F | all 0xFF | PROVEN content |
| 0x0E20-0x0E4D | settings (above) | mixed, see table |
| 0x0E4E-0x0FFF | tail bytes, work-mode channels, VFO, FM preset, rest 0xFF | mixed |
| 0x1000-0x17FF | channel names, all 0xFF (no names set) | PROVEN content |
| 0x1800-0x1E7F | all 0xFF | PROVEN content |
| 0x1E80-0x1EBB | four ramping 16-byte records | UNKNOWN (calibration candidate) |
| 0x1ED0-0x1EFF | messages + firmware field | above |
| 0x1F00-0x1FBF | aux areas + squelch tables | above |
| 0x1FC0-0x1FCE | band limits | PROVEN |
| 0x1FCF-0x1FFF | single byte 0x15, 0xFF fill, 0x00 fill | UNKNOWN |

## What would change these labels

Every MAP-ONLY settings/channel/VFO entry is one controlled diff
away from PROVEN: change exactly that setting on the keypad,
re-dump, and diff with `../../protocol/uv5rx_diff.py`. The run
sheet is `files/uv-5rx-controlled-diffs.md`. UNKNOWN regions stay
UNKNOWN until a diff or a bus capture gives them a cause; nothing
in this document guesses at them.
