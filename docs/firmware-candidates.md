<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# UV-5RX candidate firmware dossier

Date: 2026-12-20. Hobby reverse-engineering spike, throwaway.
Question: which firmware/platform is Tristen's UV-5RX (S/N 5RX251241703)
actually running, and what test settles it?

Labels used throughout: **Proven** = measured on Tristen's unit or read
from a primary source in hand. **Reported** = a named external source
says it; not independently verified here. **Inferred** = reasoning from
the above, labeled as such.

## The evidence in hand (all proven on this unit unless noted)

- Display screens (hold-3 / hold-6 at power-on): `BFB298` and a second
  string Tristen read as `210223MU` concatenated, i.e. a build/date code
  of the form 210223M plus a trailing letter.
- Verified read-only dump, 2026-12-19 (two reads, byte-identical,
  SHA-256 4707c951…7ad3): the firmware field at 0x1EF0 reads
  **HN5RV011** (line 1 `HN5RV01`, line 2 `1`); the 6+ power-on message
  area in memory reads `151123H`; ident bytes `aa307604000520dd`;
  dropped-byte quirk at 0x1FCF present.
- Stored band limits in the image: 136–174 / 200–260 / 400–520 MHz.
  Keypad nevertheless accepted 118.000, 200.000, 223.500, 350.000 and
  146.520 (receive only, no PTT), and 350.000 opened squelch. The
  firmware does not enforce its own stored limits for receive entry.
- Controlled keypad diffs, 2026-12-20 (8/8 steps proven): the classic
  menu set and settings bytes behave exactly as the CHIRP uv5r-family
  map predicts (SQL 0x0E20, ABR 0x0E26, SAVE 0x0E23, TOT 0x0E29,
  BEEP 0x0E28, TXP as bit 7 of the VFO byte 0x0F3F).
- Offline parse, 2026-12-20: the areas at 0x0B00–0x0BEF and around
  0x0C80–0x0CB9 parse as uv5r-family DTMF / PTT-ID code tables (15
  S-CODE strings, ANI and DTMF timing fields) in a region the WP970I
  driver map leaves unattributed.
- The unit answered the clone magic `50 BB FF 20 12 07 25` and read out
  a full 8 KiB image at 9600 baud with the WP970I block plan.

## Candidate 1: WP970I-family "5RX" (the CHIRP BF5RXRadio identity)

What it is: a protocol identity, not a silicon identity. CHIRP's 5RX
model (in the baofeng_wp970i driver family) was built in issue 11046 by
taking the UV-S9X3 support, adjusting the valid bands, and concluding
the 5RX and M-5R are the same radio after comparing images
(https://chirpmyradio.com/issues/11046).

For it:
- The unit answers the UV-S9X3 magic and follows the WP970I download
  plan exactly, including the dropped-byte workaround. **Proven.**
- The ident response `aa 30 76 04 00 05 20 dd` is byte-identical to the
  ident in the one published real 5RX CHIRP log (chirp_users list,
  2024-01-15, FTDI cable, 9600 8N1). **Reported**, and it matches ours.
- That same 5RX log's firmware bytes also read **HN5RV011** with the
  dropped-byte flag set. So the reference 5RX itself carries the
  HN5RV01 string; candidates 1 and 2 are not rivals at the protocol
  level, they are the same device seen at two levels.
  (https://www.mail-archive.com/chirp_users@intrepid.danplanet.com/msg05894.html)

Against / limits: the WP970I map leaves the DTMF table region
unattributed, and the WP970I family's own radios (UV-S9X3, BF-A58S)
are a different product line. "WP970I family" describes the clone
protocol dialect, nothing more.

CPS: RT Systems sells a BAO-5RX package; Baofeng's download area lists
a UV-5RX entry (contents unverified). No firmware tool exists under
this name.

Verdict: **proven as the protocol identity; silent on firmware and
silicon.**

## Candidate 2: the HN5RV01 platform (UV-82X3 / UV-5RX3 firmware family)

What it is: CHIRP's uv5r.py defines `BASETYPE_UV82X3 = [b"HN5RV01"]`
and special-cases a radio whose firmware line 1 equals `HN5RV01`,
including a different DTMF character set for those radios (CHIRP
source, chirp/drivers/uv5r.py; the basetype line is visible in the
packaging diff at
https://git.hibbian.org/hibbian/chirp/diff/chirp/drivers/uv5r.py?h=upstream&id=6f19923a918f7fb63a444b0c99950fdbe9d2f74c).
Radios documented carrying this firmware family include the Radioddity
UV-5RX3 and UV-82X3 (tri-band, 128 channels, 2 power levels), the
BTECH/Baofeng GT-5R, and the UV-82L.

For it:
- Our memory firmware field is `HN5RV01` + line 2 `1`, exactly the
  string CHIRP keys the UV82X3 basetype on. **Proven** (our dump) and
  **proven** (CHIRP source).
- Our 6+ memory string is `151123H`. RadioReference's UV-5R wiki lists
  the full firmware version of a 2023 GT-5R and a 2023 UV-82L as
  **HN5RV01 151123H** — the same pairing of the HN5RV01 name with the
  151123H code (https://wiki.radioreference.com/index.php?title=Baofeng_UV-5R&oldid=360864).
- Shape match: tri-band, 2 power levels, 128 channels is exactly the
  UV-5RX3 / UV-82X3 type in the same wiki's platform list.
- HN5RV01 firmware in a tri-band UV-5R-shaped radio is independently
  reported in CHIRP issue 6771 (a 220-capable UV-5R whose owner traced
  the HN5RV01 string to the dual-band 5R line)
  (https://chirpmyradio.com/issues/6771).
- The DTMF / PTT-ID tables in our image sit where the uv5r-family map
  puts them, not where the WP970I map puts anything. **Proven** (our
  parse).

Against / limits:
- Baofeng put HN5RV01 in a great many radios. A CHIRP maintainer wrote
  in 2019 that Baofeng "seems to be putting HN5RV01 in everything,"
  which is exactly why CHIRP cannot use it alone to detect the model
  (https://lists.chirpmyradio.com/hyperkitty/list/users@lists.chirpmyradio.com/message/FCALMA5TZRDMCU3MRERTBYJD4NJ7SIUA/).
  The string is a firmware-family marker, not a model marker.
- The documented HN5RV01 151123H units (GT-5R, UV-82L) are dual-band.
  Our unit is tri-band with a different date code on its display
  (210223M), so if this candidate holds, ours is a tri-band build of
  the family, not the GT-5R build.

CPS: the X3 models have their own factory CPS, separate from the
classic UV-5R CPS: Radioddity distributes "UV-5RX3 Programming
Software" (v2.6 is the version named in the Baofeng user group,
https://groups.io/g/Baofeng/messages?expanded=1&msgnum=358), and
Baofeng hosts a "Programming Software UV-5RX3.zip" for the model
(link published in the Radioddity UV-5RX3 listing Q&A,
https://www.desertcart.sc/products/75686171-x-radioddity-uv-5rx3-tri-band-radio-vhf-1-25m).
Radioddity's manual warns that programming an X3 with the wrong
software can remove the 1.25 m band and that the official CPS cannot
restore it (https://manuals.plus/asin/B07FLH4R3Y). On the brief's
specific claim about Miklor: **not verified as stated.** Miklor's
UV-5R software page splits the classic CPS by firmware generation
(BFB290 and prior vs BFB291 and later, plus a BFBALL build that covers
all releases), not by HN5RV01
(https://www.miklor.com/UV5R/UV5R-Software.php). The HN5RV01-era split
that is documented is the X3 models' own CPS above.

Teardown / MCU for this platform: the UV-82X3's chip set is listed as
"not documented" in the K0TFU Baofeng family tree, and no teardown or
schematic of a UV-5RX3 or UV-82X3 was found in this pass
(https://www.k0tfu.org/handheld-ham-radio-buyers-guide/baofeng-family-tree).

Verdict: **strong.** This is the firmware family the memory string
names, and the shape fits. It does not by itself settle the board.

## Candidate 3: the BFB298-display cost-reduced build (CHIRP issue 10505)

What it is: a documented AliExpress UV-5R, display firmware BFB298,
whose owner (Bogdan N.) disassembled it after CHIRP misbehaved. Full
record: https://chirpmyradio.com/issues/10505.

Its fingerprints, all **reported** from that issue:
- Display (hold-3) shows BFB298; the 6+ screen shows **210223M**.
- CHIRP's version readback from memory returns `HN5RV011` followed by
  zero padding — line 1 HN5RV01, line 2 "1".
- Aux-area write behavior: band limits and VHF/UHF TX-enable are
  written to the radio but **not used**; the 6+ power-on message
  strings are neither written nor used (the radio shows 210223M even
  though that memory area is all FF); the ordinary power-on messages
  are written and used. A stock CHIRP upload can leave the aux area
  reading back as FF; the owner fixed his unit by forcing CHIRP to
  write the full range 0x1808–0x1948, after which the settings took
  effect.
- Native receive range is wider than the stored limits: his unit
  accepts 130.000 with a stored VHF lower limit of 136.
- Teardown: MCU marked **KDHM8F3K8** (no datasheet located, by the
  owner or by this pass — a web search for the marking returns the
  10505 thread and nothing else); the external BL24C64 EEPROM is
  **absent** (the MCU appears to carry its own EEPROM area); the FM
  broadcast chip is a **5807M** instead of the classic 5802, on the
  other side of the board. The owner calls the unit a likely knockoff
  of the original UV-5R.
- An independent sighting of the same triple: in CHIRP issue 10478 a
  poster lists a Baofeng's firmware as "**BF298 HN5RV01 210223M**"
  (https://chirpmyradio.com/issues/10478).

Match against our unit:
- Display BFB298: match. Date code 210223M: match (ours carries a
  trailing U). Memory HN5RV011 with line 2 "1": match.
- Stored limits ignored for receive entry: match in pattern (his:
  130 accepted against a stored 136; ours: 118 and 350 accepted
  against stored limits that exclude both).
- Wider-than-classic receive: match in pattern.

Differences: his unit is a dual-band UV-5R shape; ours is tri-band
with a 220 band and 350 MHz receive. Nothing in 10505 speaks to a
tri-band build. **Inferred:** ours could be a tri-band sibling on the
same cost-reduced platform (same firmware build date, same memory
strings), or a different board that happens to run the same firmware
build. The config evidence cannot separate those; only the board can.

MCU for this candidate: **KDHM8F3K8**, marking reported by the 10505
teardown, no datasheet or vendor documentation found anywhere. If
this candidate is ours, the MCU is an undocumented part, most likely
an OTP or mask part in the same class as the classic line's EM78P568
(inference from the missing EEPROM, the missing datasheet, and the
part's role), with no debug interface documented.

Verdict: **strongest single fingerprint match.** Every checkable
string on our unit matches this build exactly. The open question is
the tri-band RF section, which 10505 does not cover.

## Candidate 4: the classic BFB298 UV-5R line (EM78P568)

What it is: the long-running genuine UV-5R line. The reference
teardown (All About Circuits, UV-5R/UV-5RB) found an **EM78P568**
microcontroller (ELAN 8-bit, 26 KB one-time-programmable ROM), a
BL24C64 external EEPROM, an AT1846S transceiver chip, and an RDA5802N
FM chip
(https://www.allaboutcircuits.com/news/teardown-tuesday-baofeng-amateur-radio-transceiver/).
RadioReference's forum summary agrees: the UV-5R and UV-82 series use
the RDA1846 (the AT1846S is its later marking) and the EM78P568
(http://forums.radioreference.com/threads/are-the-cheap-baofeng-radios-just-sdrs-at-heart.303062/).

Against it for our unit:
- Genuine classic units can carry HN5RV01 in memory (CHIRP bug 5207:
  a BFB297-display UV-5R with FW message 1 = HN5RV01,
  https://chirpmyradio.com/issues/5207), so the string alone does not
  exclude this candidate. The combination does: BFB298 display +
  210223M date + HN5RV011 + tri-band + 118/350 receive is not a
  documented classic-line combination.
- The AT1846S is a 134–174 / 400–500 MHz part (RDA1846 datasheet,
  http://www.alauda.ro/wp-content/uploads/2020/01/RDA1846-Single-Chip-Transceiver-for-Walkie-Talkie.pdf).
  It does not explain real 118 MHz and 350 MHz receive. Our 350 MHz
  squelch opening is proven; whether it is a true tuned signal, a
  birdie, or an image is not yet distinguished, so this argument is
  **inferred**, not proven.

Verdict: **unlikely, not formally excluded.** A teardown photo kills
or revives it in one look (EM78P568 marking + a BL24C64 present).

## Candidate 5: the 2025 M-5R variant — ruled out

CHIRP issue 12211 documents a 2025 M-5R with 3 power levels and
firmware ID `5RM8NRF FCC-V03` (https://chirpmyradio.com/issues/12211).
Our unit has 2 power levels (HIGH/LOW only, proven at the keypad) and
a BFB298 display string. **Ruled out** on both counts. Kept here so
the ruling is on the record.

## Not a firmware candidate: the RF chip question

Our unit's receive coverage (118 AM airband accepted, 350 MHz
squelch) fits the BK4819/FD6818 class better than the AT1846S: the
K0TFU family tree dates the BK4819 class to 2023 and credits it with
bringing airband and wideband receive to the line
(https://www.k0tfu.org/handheld-ham-radio-buyers-guide/baofeng-family-tree).
But no BK4819 radio is known to carry BFB298/HN5RV01 firmware strings
or speak the WP970I clone protocol; the BK4819 handhelds (UV-K5
family) use a different protocol and firmware naming entirely.
**Inferred:** firmware identity and RF chip identity are separate
questions on this unit. The config tests below settle the firmware;
the RF chip is settled by the bus-capture step or the teardown, not
by config reads.

## Ranked candidate list

1. **Candidate 3, the BFB298 / HN5RV011 cost-reduced build (10505).**
   Exact match on every comparable string and on the
   limits-ignored behavior pattern.
2. **Candidate 2, the HN5RV01 platform (UV-82X3 / UV-5RX3 family).**
   The firmware family name itself; overlaps candidate 3 and may be
   the same thing described at the family level. Ranked second only
   because its documented builds are dual-band or dual-PTT shapes,
   while candidate 3 matches our exact display/date/memory triple.
3. **Candidate 1, WP970I-family 5RX.** Proven, but it is a protocol
   label, not a competing firmware; it stands alongside 2 and 3.
4. **Candidate 4, classic EM78P568 line.** Unlikely on the combined
   evidence; excluded or revived by one board photo.
5. **Candidate 5, 2025 M-5R.** Ruled out.

## Discriminating test matrix

Tests already run:

| Test | Kind | Result | Effect |
|---|---|---|---|
| Clone magic + full 8 KiB read | Read-only | Answered WP970I plan, ident aa307604000520dd | Settles candidate 1 at protocol level; matches the published 5RX log |
| Firmware field read at 0x1EF0 | Read-only | HN5RV011 | Rules in candidates 2 and 3; classic-line BFB29x memory string absent |
| Display screens (hold-3, hold-6) | Read-only | BFB298 / 210223MU | Rules out candidate 5; matches candidate 3's 210223M |
| Keypad band acceptance vs stored limits | Read-only | 118 and 350 accepted against stored limits | Pattern-matches candidate 3's written-but-ignored aux behavior; consistent with 2 |
| Keypad controlled diffs (8 steps) | Read-only (keypad writes by the radio itself) | Settings bytes exactly per the uv5r-family map | Confirms the classic menu/settings layer under the firmware |
| DTMF table parse of the dump | Offline | uv5r-family PTT-ID tables at 0x0B00–0x0BEF, 0x0C80–0x0CB9 | Supports 2/3 over a pure WP970I identity |

Tests not yet run, cheapest first:

| # | Test | Kind | Separates | Reading of results |
|---|---|---|---|---|
| T1 | Decode the 15 factory PTT-ID codes in the existing dump under both DTMF charsets (classic vs the HN5RV01 set CHIRP special-cases) | Offline, no radio | 2/3 vs a generic build | The factory codes came from a known test ladder with incrementing S-CODEs; the charset that yields the sensible digit strings is the one the firmware uses. Zero risk; do first |
| T2 | First-command block-read quirk: read block 0x1EC0 as the first block after ident, then again mid-download, and compare padding/content | Read-only | 3 vs 2/1 | Bogdan's unit answers the version-check read differently from a download read (that mismatch is what breaks stock CHIRP's aux write). Quirk present = candidate 3's firmware build; quirk absent = a conforming build |
| T3 | CPS read attempts, in order: UV-5RX3 CPS v2.6 read; classic BFBALL CPS read | Read-only (a CPS read is a download) | 2 vs 3/4 | Whichever factory CPS completes a clean read with a coherent settings page speaks this unit's dialect. A failed or garbage read is evidence against that platform, not proof |
| T4 | FM broadcast check: enter the FM broadcast band from the keypad and tune a known local station | Read-only | Weak: 3/4 vs a stripped build | Both documented boards have an FM chip (5807M vs 5802); presence is consistent with either, absence would argue for a further-stripped build. Low value, near-zero cost |
| T5 | **Aux-honoring write test**: change ONE reversible aux value and see if the radio obeys it. Cleanest form: set the VHF lower band limit from 136 to 130 in the image, write the aux range with the forced full-range write (the 10505 owner's method, range 0x1808–0x1948), then try keying 130.000 at the keypad; restore the preserved baseline image afterward | **Write-required** | **3 vs 2/1, decisively** | Radio still refuses (or still accepts) exactly as before the write = aux written-but-ignored = candidate 3 confirmed. Radio obeys the new limit = candidate 3 ruled out; a conforming HN5RV01/WP970I build wins. Risk, stated plainly: this is the operation class that left Bogdan's aux area reading FF under stock CHIRP. His unit was not bricked (the firmware fell back to defaults) and the forced-range write fixed it, and our full baseline image is preserved and hash-verified. It is still a write to the only unit, so it needs Tristen's explicit go |
| T6 | Power-on message write test: write a distinctive power-on line, reboot, observe; restore after | Write-required | Sub-variants of 3 | On Bogdan's unit power-on messages ARE written and used while 6+ messages are not. A different split would separate our build from his. Weaker than T5, same risk class |
| T7 | Teardown photo: MCU marking, FM chip marking, EEPROM presence, RF chip marking | Physical, gated on Tristen's go | All, decisively for silicon | KDHM8F3K8 + no BL24C64 + 5807M = candidate 3's board. EM78P568 + BL24C64 + AT1846S = candidate 4. Any other marking rewrites the list |

**The single most discriminating next test is T5**, the aux-honoring
write test, because the written-but-ignored aux area is the one
behavior that candidate 3's documentation predicts and the other
surviving candidates do not. T1–T3 are free and should run first;
they can narrow the field but none of them is decisive alone. T7
settles more, but it is the opening decision, which is Tristen's
separate call.

## What the HN5RV01 identification changes for the endgame

If the HN5RV01 identification holds (candidates 2/3), three things
change, and the big one does not:

1. **More software surface than the "5RX" name suggested.** The
   platform has a factory CPS of its own (the X3 CPS), a CHIRP
   basetype with its own DTMF charset handling, and a documented
   quirk literature (issues 5207, 5593, 6771, 10505, 10478). The
   config layer is better understood than the bare 5RX label implied,
   which strengthens the config-map and bus-RE work already planned.
2. **No firmware, service, or MCU documentation appears.** No
   firmware file, updater, or service manual exists for the HN5RV01
   platform under any of its model names; Baofeng's position (its own
   FAQ, recorded in the tools package) is that this firmware cannot
   be updated because the MCU is one-time-programmable at the
   factory. For the MCU specifically: the classic line's EM78P568 at
   least has a public datasheet (and is documented OTP, 26 KB ROM).
   The candidate-3 MCU, KDHM8F3K8, has **no datasheet, no vendor
   page, no documentation of any kind** that this pass could find;
   the only mention of the marking on the public web is the 10505
   teardown itself.
3. **The own-firmware endgame is unchanged.** On every surviving
   candidate the stock MCU is a dead end for custom firmware: OTP or
   undocumented, no toolchain, no debug interface on record. Own
   firmware still means our own controller driving the RF section
   through the recovered register map. What the identification does
   buy is a better map of which RF chip to expect: if the board is
   the wideband build its receive coverage suggests, the BK4819 /
   FD6818 register documentation already in the project's reference
   map applies, and that chip family is far better documented than
   the MCU next to it.
