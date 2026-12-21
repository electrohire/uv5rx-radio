<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# The UV-5RX journey: from a $19.99 handheld to a codec radio

**What this document is.** The complete, dated record of one project:
taking a Baofeng UV-5RX handheld radio bought at Micro Center for
$19.99 and turning it into a phone-free radio that speaks the Axiovex codec, a
semantic voice codec that sends the meaning of a message instead of
its waveform, at the lowest energy per intelligible message we can
manage. This log is written to be the source record for a future
paper. Every entry is dated, every material claim is tied to the
file or measurement it rests on, and three evidence labels are used
throughout and never blurred:

- **Proven**: measured on the actual radio, or read from a primary
  document in hand.
- **Reported**: a named external source says it; we have not
  independently verified it.
- **Inferred**: our reasoning from the above, labeled as such.

Dead ends, mistakes, and unexplained anomalies are recorded in the
same detail as the successes. A reader who wants to check any step
should be able to start from the file names cited here.

**The unit.** One radio carries the whole story: a Baofeng UV-5RX,
Micro Center SKU 957126, serial number 5RX251241703, bought by the
project's owner, Tristen Pierson, a few months before the project
began. In the project records it is "unit 1." Its battery is a BL-5
pack, 7.4 V, 1800 mAh, 13.32 watt-hours. That small number, 13.32 Wh,
ends up governing the entire design.

## Glossary

- **The Axiovex codec**: the owner's semantic codec program. Sender and
  receiver share a model of what can be said; only the small
  residual that picks out the actual message is transmitted.
- **Codec gate**: the project's standing pass/fail test for whether
  the codec earns its place (defined in the 2026-12-16 entry).
- **Clone protocol**: the serial protocol a programming cable uses
  to read and write a radio's configuration memory.
- **Configuration image**: the radio's full 8,192 bytes of settings,
  channels, and calibration data, read out over the clone protocol.
- **OTP**: one-time programmable. Memory that is written once at the
  factory and can never be changed.
- **MCU**: the microcontroller that runs the radio.
- **RF chip / transceiver**: the chip that does the actual radio
  transmission and reception, under the MCU's control.
- **Bus capture**: a recording, made with a logic analyzer, of the
  digital conversation between the MCU and the RF chip.
- **Rendezvous operation**: two radios that sleep almost all the
  time and wake at pre-agreed moments to exchange traffic.
- **OTA**: over-the-air firmware update. **BLE**: Bluetooth Low
  Energy.
- **CHIRP**: the open-source radio programming software whose
  drivers and issue tracker document most of what the public knows
  about this radio family.
- **Dummy load**: a resistor that absorbs transmitted power safely
  in place of an antenna, so a transmitter can be tested without
  radiating.

## 2026-12-16: the question, and the route not taken

The project began with a question from the owner: how would you
hack a Baofeng UV-5RX to support the Axiovex codec?

The obvious first answer was an external modem: keep the radio
stock, plug a small computer into its speaker/microphone jack, and
let that computer run the codec while the radio carries ordinary
analog audio. That route was researched and then **rejected by the
owner the same evening**. His direction, recorded verbatim in the
project record: internal firmware, a hobby project, and find the
digital data path inside the radio. The external-modem route has
never been re-presented as the recommendation since.

So the real question became: can this specific $19.99 radio become
a codec radio from the inside, and can it be remarkable in
energy per intelligible message rather than merely functional?

A plan was written the same day
(`files/uv-5rx-internal-firmware-teardown-plan.md`). It set the
build order (identify the unit, prove code execution, then data
packets, then codec text, then energy work, speech last), named a
headline target rather than a promise (10 days of rendezvous
standby, then a 60-second intelligible message for under 40 joules
of transmit energy on a strong local link), and wrote down kill
criteria in advance, including: the MCU turns out to be one-time
programmable or unidentifiable; the RF chip is of the class with no
internal data path; calibration cannot be preserved; sleep current
cannot beat stock standby by 3 times; emissions cannot be kept
lawful. Writing the failure conditions down before knowing the
answers is a habit this project kept, and several of those criteria
were later exercised for real.

**What was known on day one (proven or reported).** The radio's US
regulatory filing (FCC ID 2AJGM-5RX) is a 2024 Part 15B
scanning-receiver grant; its accessible exhibits identified no
chip, no schematic, and no internal photographs. CHIRP places the
5RX in its WP970I driver family with an 8 KiB configuration space.
Nothing about the actual silicon was known.

**The codec record the project started from (proven, from the
program's own records).** The only codec rates ever authenticated
on air on real hardware were 202.80 and 213.15 bits per second
(pooled 207.91 bit/s, measured 2026-11-03, on ESP32-S3 T-Deck-class
prototype units). Host-side constructions had reached a median of
18.8037 bit/s and a best end-to-end 15.5354 bit/s, but neither host
figure had ever been on air, and this log never describes them as
if they had. The device protocol also carried heavy overhead: a
recorded 160-chunk session totaled 135,520 bits of which only
46,944 were payload, with per-chunk acknowledgments alone costing
41,472 bits. A compact plaintext wire prototype later cut that
session to 52,080 bits in prototype accounting, a 61.6% reduction,
with no encryption charged. Both numbers matter to the ending of
this story.

## 2026-12-16 to 2026-12-17: the research legs, and an honest gate

Before anyone touched the radio, four research legs ran against
generic hardware classes (explicitly not the owner's still
unidentified unit):

1. **Value analysis** (`hidden_files/uv-5rx-teardown/value-analysis.md`).
   The uncomfortable result: as it stood, the codec provided no
   meaningful value on this device against simply sending text.
   Speech as plain text is about 103 bit/s; compressed, about 60;
   compressed with a shared dictionary, about 46. The certain value
   was elsewhere: sleep and rendezvous firmware first, then burst
   text and adaptive transmit power, and only then codec bits. This
   analysis set the project's standing **hard gate**, which has not
   moved since: at least 200 held-out messages, all overhead
   charged, total on-air bits at most 60% of the best
   compressed-text baseline for medium and long messages and at
   most 80% for short ones, exact recovery of every message, on
   real silicon.
2. **Under-20 bit/s feasibility**
   (`files/uv-5rx-under-20-bits-feasibility.md`). Payload rates
   under 20 bit/s are defensible only for domain or template
   traffic batched for about a minute or more on a good link, not
   for general conversation or short messages. Payload-only rates
   must never be quoted as over-the-air rates; the project adopted
   that as a language rule.
3. **Exact codec, frozen corpus, and ARM proof**
   (`files/uv-5rx-exact-corpus-arm-proof.md`, approved
   2026-12-17). A frozen corpus of 212 real messages (43,115
   words) was fixed as the gate test set. Byte-exact recovery was
   proven in a Python prototype (4,000 fuzz cases, 600 session
   cases, all 212 messages, zero failures) at a payload cost of
   +3.17 to +5.39%. The decoder's memory footprint (8,008 bytes of
   SRAM) excluded the smallest hardware class. The fair gate still
   failed everywhere: the best constructions reached 72-82% of the
   compressed-text baseline against the 60% requirement. A tuned
   "projected constraint system" variant earned exactly 0 bits as
   a framework and was killed as a codec claim for this radio.
   ARM assembly and linking of the codec were proven with the
   clang/LLD toolchain, though nothing was executed on ARM and no
   cycle counts were claimed.
4. **Red team and reconfiguration**
   (`files/uv-5rx-red-team.md`,
   `files/uv-5rx-reconfiguration-results.md`). The red team showed
   the headline gate numbers were sensitive to corpus mix and
   baseline choice; the reconfiguration leg improved the system
   honestly and the gate still did not pass (63.6-92.4% across
   classes against stronger baselines). These results are part of
   why the eventual hardware spec carries the gate as a published
   pass-or-fail run rather than a marketing claim.

Also in this period: a portable C99 radio core was written and
tested (plaintext framing with station ID, CRC-16 integrity,
Hamming(12,8) error correction, shared-state repair, cumulative
and selective acknowledgments, a millijoule energy optimizer,
rendezvous drift math, store-and-forward queuing). It passed 77
checks with no failures, and its host object code measured 8,670
bytes. It was written to be radio-agnostic, and it is the same core
the final hardware spec builds on.

**Spectrum and legal direction (researched 2026-12-16, from
47 CFR 97.303, 97.307, 97.309).** US amateur data is authorized on
the relevant bands with sharing constraints; the recommended
starting segment is 223.52-223.64 MHz. The 420-430 MHz range is to
be avoided near the owner's Michigan location. Two rules from this
research govern everything after: initial RF work is cabled,
attenuated, or into dummy loads only; and the codec's encrypted
envelope must never be transmitted on US amateur bands. The
amateur profile is plaintext, publicly documented, with station
identification and licensed operators. The encrypted form belongs
in shielded bench testing or under another lawful authorization.

## 2026-12-18: identifying the actual radio

The owner supplied photographs and readings from his own unit:

- Under-battery label: model UV-5RX, 5 W, 7.4 V, bands 136-174 /
  220-260 / 400-520 MHz, serial 5RX251241703, **no FCC ID printed**
  (all proven, from his photographs).
- Classic keypad and plain segment LCD with blue backlight; battery
  BL-5 7.4 V 1800 mAh; charger CH-5; no USB-C port; the classic
  two-pin speaker/microphone jack.
- Menu behavior is the classic family map; transmit power offers
  exactly two choices, HIGH and LOW. That single fact ruled out the
  newer three-power M-5R variant as this unit's identity.
- The firmware string shown by the radio's own power-on screens
  reads **BFB298210223MU** (proven, owner's reading).
- Band acceptance, receive only: the keypad accepted 118.000,
  200.000, 223.500, 350.000, and 146.520 MHz. At 350.000 MHz the
  green receive LED lit and a tone was heard. Whether that was a
  real signal, an internally generated birdie, or an image response
  was not distinguished at the time, and the record says so.

**The firmware question settled the same day, against us
(proven).** Baofeng's own UV-5R series FAQ states that the firmware
cannot be updated because the microcontroller is one-time
programmable at the factory. No official firmware file, updater, or
UV-5RX-specific programming software exists; the series shares one
programming package (downloaded and hash-verified into the project
tools folder). A debug probe such as a J-Link cannot help: it
speaks to ARM and RISC-V parts, and OTP memory cannot be rewritten
regardless of the probe. From this day on, "internal firmware"
could only mean one of two things: reverse engineer the board and
drive its RF section with our own controller, or stop. A full
reverse-engineering plan was written that evening
(`files/uv-5rx-reverse-engineering-plan.md`): six bodies of
knowledge to recover, non-invasive work first, an explicit owner
gate before opening the case, a bus-capture matrix, RF chip
identification by both marking and behavior, and a decision gate
whose wording was fixed in advance: if the MCU is OTP, every
"flash the stock board" version of the project is dead permanently
for this unit.

Family context gathered the same day (reported): a documented
teardown of a different BFB298-display UV-5R (CHIRP issue 10505)
had found an MCU marked **KDHM8F3K8**, for which no datasheet has
ever been located, no external memory chip, and a 5807M broadcast
FM chip. The earlier BFB297 generation used an ELAN EM78P568, an
8-bit OTP part. Whether the owner's tri-band board matched that
teardown was unknown, and the record was careful not to claim it.

The owner ordered a programming cable himself that day (he shops
Amazon himself; the project's agent cannot). It arrived
2026-12-19.

## 2026-12-19: the first read-out

The cable, plugged into the project's tower computer, enumerated
as a genuine FTDI FT231X serial adapter. That evening, at the
owner's word, the project's read-only dump script ran. The script
was built to be incapable of writing: its send path is an
allowlist of read commands only, and it has no upload path at all.

**Result (proven).** The radio's full 8,192-byte configuration
image was read twice; the two reads were byte-identical, SHA-256
`4707c951ef122e8c509aabe6cc7ebaf2a54050c68342aab31e70c4cec66d7ad3`.
The radio's identification bytes were `aa307604000520dd`. Copies
were preserved in the project archive and on the tower. Nothing
was written to the radio; nothing has ever been uploaded to it by
this program, a fact that matters later in this log.

**Decode (proven where stated).** The image decoded against the
CHIRP family's published map, and two values the owner had read
off the radio days earlier, squelch level 3 and backlight time 5,
matched their mapped bytes exactly, the first independent check
that the map fit this unit. Stored band limits were 136-174,
400-520, and 200-260 MHz; the stored 200 MHz lower bound explains
why 200.000 MHz had been accepted despite the label starting that
band at 220. One VFO still held 118.0000 MHz from the owner's
testing. The populated channels were a factory test ladder (a
frequency and tone ladder with incrementing signaling codes), not
user programming. The firmware field inside the memory read
**HN5RV011**, not the BFB298 string the screens show; exactly the
same display-versus-memory split documented for the torn-down unit
in CHIRP issue 10505 (reported, and now matched on our unit).

An unknowns census was taken the same evening: 12 regions totaling
575 bytes had no attributed role yet, plus 1,575 residual bytes in
deleted channel slots whose origin (factory fill or delete
residue) was unsettled.

One failure belongs in the record: an attempted squelch change
that evening produced a byte-identical re-read, because the edit
had never been confirmed on the radio's keypad. The run sheet
gained a rule from it: confirm every edit on the radio's own
display before trusting the diff.

## 2026-12-20: the controlled-diff session

With the owner at the keypad, the project ran an 8-step controlled
experiment (run sheet `files/uv-5rx-controlled-diffs.md`; full
record `hidden_files/uv-5rx-teardown/dumps/2026-12-19-unit1/SESSION-2026-12-20.md`).
The method never varied: one keypad change, one read-only dump,
one diff, revert the change, verify the revert by reading again.
Every step below was reverted and verified unless stated.

1. **Squelch**: byte 0x0E20, values 3 and 5. Exactly one byte moved.
2. **Transmit power**: there is no settings byte. On VFO B, the
   power setting is bit 7 of byte 0x0F3F in the VFO state record
   (set = LOW). The odd raw value the decode had puzzled over was
   this byte's low bits.
3. **Backlight time**: byte 0x0E26, 5 versus 0 (off = 0).
4. **Battery save**: byte 0x0E23; the menu number is stored
   directly.
5. **Transmit timeout**: byte 0x0E29; the encoding is
   seconds = (raw + 1) x 15, so raw 7 is 120 seconds and raw 3 is
   60. The prediction was made before the test and was exact.
6. **Keypad beep**: byte 0x0E28, 1 versus 0.
7. **VFO frequency**: a VFO record stores its frequency as eight
   single-digit bytes in 10 Hz units. The active-VFO flag is bit 7
   of byte 0x0E4A. A step added live during the session (keying
   440.000 MHz on VFO B) also flipped byte 0x0F3A from 0 to 1,
   inferred to be a VHF/UHF band flag from one transition each way.
8. **Channel save and delete**: the radio's channel 001 is the
   memory slot at 0x0010 (slot index 1), proven when a delete
   emptied exactly that slot to 16 bytes of 0xFF with no residue.
   Slot 0 is a distinct first slot. The original decode's
   "channels 2-23" were really display channels 1-22. Two
   behaviors were observed twice: saving over an occupied channel
   updates only its transmit frequency and clears its transmit
   tone; saving to an empty slot writes a full clean record.

**The 2499 anomaly (unexplained, still open).** During step 3's
revert, VFO B's low frequency digits changed from 0000 to 2499,
so its stored frequency briefly read 118.02499 MHz. The owner
reported nothing unusual at the radio. Step 7 later proved those
bytes are simply B's low frequency digits; what wrote 2499 into
them during menu navigation is unknown to this day. It sits on
the open list with its cheapest next experiment named (repeat
menu navigation while watching those digits). The post-anomaly
image is preserved with its own hash,
`d8d48d637351ba141d7ea9b26745e1e7a17c47faefd188fec11813be6d9feafc`.

**Residue, disclosed.** The session's final image differs from
the 2026-12-19 baseline in exactly bytes 0x0000-0x001F, and both
differences are step-8 artifacts: slot 0 gained a 146.520 MHz
simplex channel (from a save the owner redid after catching his
own error mid-step), and slot 1, channel 001, lost the factory
452.125 MHz channel to the delete step. Restoring the factory
channel would require an upload, which this program does not do;
the channel survives intact in the preserved baseline image. The
owner was presented both residue items and ruled: leave slot 0
as is, close the session. Final image SHA-256:
`62f275a0279471ff6f12109449c3b91b41614a1ace1babd25c149571670e2ced`.
Everything else, settings, VFOs, calibration, auxiliary areas, is
byte-identical to the baseline.

Tooling state at the end of the session: the dump script, the
diff harness, and a multi-unit intake script (built so a second
radio could be preserved the same way) passed 23 of 23 protocol
tests between them.

## 2026-12-20: "read the firmware and find out"

The owner then pushed on the firmware itself: determine which
firmware this could be, even if it meant loading something risky.
Two things came out of that push.

**The candidate dossier**
(`files/uv-5rx-firmware-candidates.md`). CHIRP's own source code
names the memory string HN5RV01 as the base-type identifier of
the UV-82X3 tri-band platform family, and an offline parse showed
the regions at 0x0B08 and 0x0C80 in our image follow that family's
DTMF code-table layout, a region the other family's map leaves
blank. The dossier ranked the surviving candidates: first, the
cost-reduced BFB298 / HN5RV011 build documented in CHIRP issue
10505, whose every comparable fingerprint matched our unit,
including a subtle one (that firmware ignores its stored band
limits for receive entry; ours accepted 118 and 350 MHz against
stored limits that exclude both); second, the HN5RV01 platform
family, likely the same device described at family level. It also
specified a write test that could separate the candidates (change
a stored band limit and see whether the radio obeys it). That
test was designed and risk-assessed but, in the event, never run:
the next day's teardown answered the question directly, which is
the cheaper and safer order of operations. The ladder of write
tests remains on file, unrun and now unnecessary for
identification.

**The address probe** (`PROBE-2026-12-20.md` in the unit folder).
A read-only probe script asked the clone protocol for memory
beyond the configuration space, at addresses from 0x2000 to
0xFFC0. Every address answered with a well-formed header and 64
bytes of 0xFF; a boundary-crossing read at 0x1FF0 returned the
real configuration tail (the "WELCOME" power-on message is
visible in it) and then 0xFF exactly at 0x2000. Conclusion,
measured rather than assumed: the protocol exposes exactly the
8 KiB configuration space and nothing else. There is no hidden
window and no path through the cable to the program firmware.
One scare is recorded honestly: after the first probe run the
radio stopped answering handshakes. Twenty seconds later a
verification read succeeded and hashed to exactly the session's
final image; the radio had simply left clone mode between
back-to-back sessions. Unharmed, state unchanged.

**The JTAG assessment (2026-12-20).** Asked whether a JTAG debug
route was being considered, the project answered with its odds
stated plainly: for JTAG to yield the firmware, the chip would
need a standard debug port (this class of 8-bit one-time
programmable parts usually has none; the earlier generation's
ELAN part uses a proprietary emulator interface), reachable pins,
and readout not fused off (OTP parts are normally code-protected
at the factory). All three would have to hold at once. Checking
for a debug header was put on the teardown checklist; the plan
was never allowed to hinge on it.

## 2026-12-21: the teardown

The owner opened the unit himself and photographed both sides of
the board, 15 photographs, now preserved in the unit folder
(`photos-2026-12-21/`; full record `TEARDOWN-2026-12-21.md` in
the same folder). Two markings settled the program's two gating
questions:

- **The microcontroller is a KDHM8F3K8** (proven, read from the
  owner's close-up photograph; QFP-44 package, second line
  254201T, a 16 MHz crystal beside it). This is the exact marking
  from the CHIRP issue 10505 teardown. The firmware-candidate
  ranking closed on the spot: the owner's tri-band unit is the
  HN5RV011 build on the same undocumented OTP microcontroller.
  No datasheet for this part exists anywhere the project could
  find, and no debug header was observed on the board. The stock
  MCU route is dead by direct observation, not inference.
- **The RF transceiver is an FD6818B** (proven, same
  photographs; QFN package in the shielded RF section, a 26 MHz
  reference crystal beside it). This is the outcome the project
  needed: it is not the AT1846S class, so the kill criterion
  about having no internal data path does not fire.

The board itself is silkscreened **5RM3.V03.6**, dated
2024-04-24: the 5RX is built on the 5RM platform board with the
cost-reduced MCU and this RF chip. Also recorded: a MIX D2822M
audio amplifier by the side jacks, a 3PEAK LM2904B operational
amplifier on the front board, the display driver as a
chip-on-board blob, and two parts not identified from the
photographs (a SOIC-8 marked LT-ZY 2508, and a small 10-pin chip
beside the MCU, the likely broadcast FM tuner).

## 2026-12-21: the FD6818B verdict

Research the same day (`files/uv-5rx-fd6818b-research.md`)
established what the RF chip is, with one twist:

- The FD6818B is **not** register-compatible with the Beken
  BK4819 (the well-documented chip in the Quansheng UV-K5). It is
  register-compatible with the Beken **BK4829**, the chip in the
  UV-K1 and K5 V3, and its ID register reads back 0x4829. The
  plain FD6818 (no B) is the BK4819-compatible one, and the two
  are mutually incompatible: BK4819 initialization values on a B
  chip leave a radio unable to transmit or receive. The proof is
  practical: a community reverse-engineering project for the
  UV-5RM/5RH ported the BK4829 driver onto an FD6818B radio and
  confirmed correct operation (reported, with the project's own
  bus capture planned to confirm the ID readback on this unit).
- What that gives the project today: a complete register
  definition for the chip (registers 0x00-0x7E), the public
  BK4829 datasheet, several working open-source drivers, and a
  control bus of the familiar 3-wire kind (chip select, clock,
  one bidirectional data line).
- Most importantly for the codec: a **full FSK packet modem at
  registers 0x58-0x5F**, with sync bytes, hardware CRC, transmit
  and receive FIFOs, 1.2K and 2.4K FSK plus FFSK modes. The data
  engine the codec needs is already in the silicon.
- Two caveats were recorded with it. One report elsewhere shows
  both FD variants reading 0x4819, so this unit's own ID readback
  must be captured before anything is trusted (expected 0x4829).
  And initialization values differ between board models (in one
  known case by about 9 MHz), so this board's initialization
  sequence will come from captures of this radio, never copied
  blind from another model's driver.

A connection guide followed (`files/uv-5rx-fd6818b-connection-guide.md`):
the bus pins are 25 (SCK), 26 (SCN, chip select), 27 (SDATA) from
the BK4829 datasheet; the supply is 3.0-3.6 V, to be metered on
this board before anything connects; the recommended probing
points are the vias or series parts along the three traces rather
than the chip pins themselves; and the guide was annotated onto
the owner's own close-up photograph of the chip. The capture
sessions themselves wait for the owner's home bench.

## 2026-12-21: the controller decision, and OTA becomes a requirement

Asked what should replace the MCU, the project recommended an
**ESP32-S3 module** (WROOM-1 class), and not a Linux
system-on-module. The deciding argument was the project's own
thesis, energy:

- The pack holds 13.32 Wh. Ten days of standby is a total average
  budget of about 55 mW for the whole radio. A Raspberry Pi
  Compute Module idles at roughly 2-3 W, exhausting the pack in
  about 5 hours of doing nothing: the wrong power class by a
  factor of about 50.
- The ESP32-S3 deep-sleeps at about 10 microamps, wakes on a
  schedule or an interrupt, and bursts only while decoding. It is
  also the silicon the codec T-Deck prototypes already run, so
  the codec work carries over.
- The FD6818B does the RF and the modem in hardware, so the
  controller's compute load is the bus, the exact codec (8.6 KB of
  code, about 8 KB of decoder RAM, trivial), the rendezvous and
  energy scheduling, and a small recognizer. If the recognizer
  outgrows the S3, the named step-up is an STM32N6 at similar
  sleep power, not a Linux board.
- The fit is a full replacement, not a coexistence: the stock MCU
  comes out (first as a development board wired to its pads, later
  as a small carrier in its footprint, once its pinout is
  traced). Two masters on one 3-wire bus would be a fight, and
  the stock chip has nothing the design needs.

The owner accepted the direction and added two orders the same
day: spec the work formally, and document the entire journey (this
log). He also added a hard requirement, recorded verbatim:
**OTA updates are required, and BLE OTA too.** A radio whose
controller can only be updated on a bench cannot carry a research
codec whose wire format is still evolving. The specification
package (`specs/001-uv5rx-radio/`) therefore treats OTA
as a first-class requirement: A/B partitions, signed images,
automatic rollback on a failed health check, BLE OTA as the
infrastructure-free field path, Wi-Fi OTA as the bench path,
updates confined to safe windows so a rendezvous schedule is
never silently broken, and version and health reporting after
every attempt.

The same spec carries the **signal census**: before any carrier
is designed, the project will hold the FD6818B's full register
behavior on this board across the capture matrix, the chip's own
ID readback, the stock MCU's pin functions, the battery divider
ratio, the key and knob inputs, the microphone path (including
tracing that front-board op-amp), and the programming port's
reuse as a console. One item is a named open unknown with a
pre-ruled fallback: the stock keypad and LCD live behind a
chip-on-board driver on the front board, and if that interface
cannot be decoded, the build uses a minimal display of its own
and the radio loses its stock face.

## Where the project stands at the end of this log

**Proven.** The radio's configuration is fully preserved and its
settings map is proven at the byte level for every setting the
keypad can reach. The configuration space ends at exactly
0x2000; the program firmware is not readable over the cable. The
MCU is an undocumented OTP part (KDHM8F3K8) and cannot be
reflashed. The RF chip is an FD6818B with a documented register
map, a known bus, and a hardware FSK modem. The board is a
5RM3.V03.6.

**Decided.** Own firmware means a replacement ESP32-S3
controller driving the FD6818B, in two stages (wired prototype,
then carrier), with signed A/B OTA including BLE OTA as a hard
requirement, the amateur-band plaintext profile, and the standing
codec gate (200+ held-out messages, all overhead charged, at most
60%/80% of compressed text, exact recovery, real silicon) as the
pass/fail run the finished radio must face in public, pass or
fail.

**Still open, honestly.** The 2499 write mechanism. The
auxiliary-area census regions no keypad step could move. The
FD6818B's ID readback on this specific unit (expected 0x4829,
unconfirmed until the first bus capture). Whether the 350 MHz
reception was signal, birdie, or image (the bus capture at a
squelch opening is designed to answer it). The front-board
display interface. Whole-radio current measurements in every
power state. And the codec gate itself, which every prior
host-side run has failed and which the integrated build must now
face on real hardware.

**The next step** is the one the connection guide prepares: with
the radio on the owner's home bench, capture the FD6818B bus at
boot and across the tuning matrix, confirm the 0x4829 ID, and
extract this board's own initialization sequence. Everything
after that is in the spec's task list, in order.

---

## Ownership note (2026-12-21)

This project was ruled an ElectroHire, Inc. open-source project on 2026-12-21 and the repository was transferred the same day from the AXIOVEX GitHub organization to electrohire/uv5rx-radio. The Axiovex codec itself is proprietary to Axiovex Systems, LLC and lives in its own private repository (the Axiovex codec plugin repo); it is not part of this project. Dated entries above keep the names that were true when they were written. In this public edition the codec is referred to generically, by the owner's ruling of the same day; its name lives in the Axiovex codec plugin repo.
