<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# XIAO ESP32-S3 integration plan for the UV-5RX

**Status: PLAN, 2026-12-22. Nothing in this document has been performed.**
Owner decision 2026-12-22: the development controller is the Seeed XIAO
ESP32-S3 (no camera). The final carrier board uses a WROOM-1 class
ESP32-S3 module in the same firmware. This plan covers how the XIAO
integrates with the stock 5RM3 board during bring-up: what happens in
what order, how the keypad and front board are handled, how the XIAO is
wired to the vacated MCU footprint, and how USB and data move. It
assumes the FD6818B connection guide and the capture matrix already on
file.

**Hardware on hand (owner photos, 2026-12-22):** the owner's unit is
the XIAO ESP32-S3 **Sense** variant, not the plain board. His photos
show the Sense main board (camera B2B connector and U.FL antenna socket
on the shield side; MTDO/MTDI/MTCK/MTMS JTAG pads, USB D+/D- pads, and
the D0-D10 castellations on the underside) and its plug-in expansion
board (silkscreen "XIAO ESP32S3 Exp. Board v1.1", with the camera FPC
connector, a microSD slot, a PDM microphone, and D11/D12 breakout
labels). The camera is NOT used by this project, per the owner's
ruling; the Sense is simply the board he has. That turns out to matter
for pin count: the Sense routes a second and third tier of GPIOs to
connectors and pads that the plain board does not expose at all, and
section 2's budget is built in those three tiers (revision added
2026-12-22).

## 1. Order of operations (binding)

The stock MCU comes off the board LAST, not first. The order below is a
hard sequence, not a preference:

1. **Boot capture.** Logic analyzer on the FD6818B 3-wire bus per the
   connection guide, recording from before power-on. The capture must
   include the stock firmware's read of register 0x00, the chip ID
   readback (expected 0x4829 on this FD6818B; the readback, not the
   expectation, is the record).
2. **Full capture matrix.** Tuning across the bands, power toggle,
   squelch events, a short PTT into a dummy load at LOW, CTCSS, scan:
   the labeled register map and this board's init sequence come out of
   these captures.
3. **Signal census.** Battery divider ratio and ADC point, PTT line,
   side keys, volume pot wiper, mic line, the LM2904B's role, the K1
   port lines, and the QFP-44 continuity trace in section 2.
4. **Only then, MCU removal** (section 3).

The reason is simple: once the KDHM8F3K8 is desoldered, the stock boot
sequence can never be captured again. The stock firmware's init writes
are the ground truth the replacement firmware is built from, and they
exist only while the stock MCU is on the board and booting. MCU removal
is a one-way door, and it is gated on the capture record being complete
and filed. If a capture is missing or unreadable, the MCU stays on.

## 2. Keypad and front board

**Expectation, to be verified, not yet proven on this board:** every
UV-5R-family teardown to date shows NO keypad controller or decoder
chip. The keypad is a passive switch matrix that the MCU scans directly
on its own pins, and the front board's epoxy chip-on-board blob is the
LCD driver only. If this board follows the family pattern, there is no
decoder to wire to; the matrix itself lands on MCU pins, and the
replacement controller scans it the same way the stock MCU did.

Verification is part of the signal census, while the MCU is still in
place: continuity from each front-board connector contact to a specific
QFP-44 pad, for the keypad lines, the side keys, and the LCD control
lines. The trace either confirms the family pattern pad by pad or finds
the exception before anything is desoldered. The result is recorded as
the QFP-44 pinout table, and that table is what the wiring in section 3
is built from.

**Integration.** The keypad rows and columns, the side keys, and the LCD
control lines all terminate at the QFP-44 footprint, so they are all
reachable from the pads after removal. The problem is pin count, and
the Sense on hand changes the arithmetic: its GPIOs are reachable in
three tiers, not one.

### The three tiers of XIAO I/O

**Tier 1: the 11 castellated pins (D0-D10).** The pins on the board
edges, the same 11 the plain XIAO breaks out. Full-featured: ADC on
most, touch, and, being GPIO1-10 class pins (plus the UART pair), the
ones that can serve as deep-sleep wake sources. This is the tier the
original budget was built on, and it is still where the timing-critical
and analog lines belong.

**Tier 2: the 4 underside JTAG pads (+4, 15 native total).** The
underside of the main board carries test pads labeled MTDO, MTDI,
MTCK, MTMS. Per Seeed's XIAO ESP32-S3 pin multiplexing documentation
these are plain ESP32-S3 GPIOs: MTDO = GPIO40, MTDI = GPIO41, MTCK =
GPIO39, MTMS = GPIO42. They are the chip's JTAG signals, and they are
usable as general digital I/O whenever pad JTAG is not in use, which
for this project is always: the S3's debugging and flashing run over
the built-in USB Serial/JTAG controller on the native USB pins
(GPIO19/20), independently of the pad interface, so committing the
pads to GPIO costs nothing the project uses. Seeed itself assigns
these same GPIOs to the Sense's own peripherals (below), which is as
close to a vendor blessing as repurposed pads get. Their limits, all
verified against the chip and Seeed's documentation:

- **Digital only, no ADC.** GPIO39-42 are not ADC channels on the
  ESP32-S3 (ADC1 is GPIO1-10, ADC2 is GPIO11-20). Seeed's own caution
  confirms GPIO41/42 do not support ADC despite the D11/D12 "analog"
  labeling in some of their tables.
- **Not deep-sleep wake sources.** Deep-sleep wake on the S3 works
  only on RTC GPIOs (GPIO0-21). Nothing on Tier 2 can wake the radio;
  wake stays a Tier 1 job.
- **Good for:** LCD control lines, status lines, backlight, side keys,
  and spares for the FD6818B bus. Anything digital, non-wake, and
  tolerant of a hand-soldered joint.
- **Soldering note:** these are small flat test pads, not
  castellations. Fine magnet wire (the same 30 AWG enamel as the QFP
  work), soldered under magnification, with Kapton and strain relief
  as in section 3. On the Sense, note that GPIO41 and GPIO42 are also
  the expansion board's D11 and D12 (next paragraph): the pads and the
  expansion board are two doors to the same two pins, not four pins.

**The expansion board's D11/D12 are Tier 2 pins, not new pins.** The
Sense expansion board (v1.1, in hand) labels two breakouts D11 and
D12. Per Seeed, D11 = GPIO42 and D12 = GPIO41, the MTMS and MTDI nets.
On the expansion board they are connected to its PDM microphone (CLK =
GPIO42, DATA = GPIO41) through jumpers J1/J2; cutting that connection
frees D11/D12 and gives up the microphone. The project does not use
the Sense microphone (the radio's own mic line is the audio source),
so on the bench the expansion board is a solderless way to reach
GPIO41/42. It adds no pins beyond Tier 2 and must never be counted as
if it did.

**Tier 3: the camera connector GPIOs (bench resource).** The Sense's
camera interface carries 14 GPIOs (Seeed's camera documentation): the
8 DVP data lines Y2-Y9 on GPIO15, 17, 18, 16, 14, 12, 11, 48; PCLK on
GPIO13; VSYNC on GPIO38; HREF on GPIO47; the camera clock XMCLK on
GPIO10; and the SCCB control pair on GPIO40 (SDA) and GPIO39 (SCL).
With no camera fitted, every one of them is a free GPIO in silicon.
Two of the 14 (GPIO39/40) are the Tier 2 MTCK/MTDO nets again, reached
through the connector instead of the pads. The genuinely new lines
are the other 12 (GPIO10-18, 38, 47, 48), which would bring the
theoretical total to 27 native GPIOs. The same connector system also
carries one more line worth naming: microSD chip select on GPIO21,
which the expansion board uses for its SD slot. The honest limit is
mechanical, not electrical: these lines exist only on a 24-pin FPC
connector (and the board-to-board connector behind it), and soldering
to FPC pins inside the radio is impractical. Tier 3 is therefore a
**bench and prototype resource**, reached with an FPC breakout board
or the expansion board on the bench, where it is genuinely useful for
instrumenting bring-up. It enters the in-radio design only if the
final carrier board adopts the connector, which is a carrier decision
for later, not a plan assumption now.

### Two configurations, census decides

With Tier 2 counted, the project has 15 real native pins, and the
MCP23017 expander is demoted from required to **optional**. Both
configurations below are legitimate; the signal census (the true
keypad geometry and LCD line count) decides between them, and the
decision is recorded with the census.

**Configuration A: native only (Tiers 1 + 2, no expander).**

Tier 1 (11):

| Pin use | Count | Notes |
|---|---|---|
| FD6818B bus: SCK, SCN, SDATA | 3 | Timing-critical, native only |
| Battery voltage ADC | 1 | Divider point from the census |
| Mic line ADC | 1 | Recognizer tap (the Axiovex codec, owner build) |
| Audio PWM out | 1 | Beeps and sidetone class audio |
| PTT sense | 1 | On an RTC-capable pin: it is a wake source |
| Spare / wake-capable reserve | 4 | Keypad wake arrangement lives here if used |
| **Total** | **11** | |

Tier 2 (4, all digital, no ADC, no wake):

| Pin use | Count | Notes |
|---|---|---|
| LCD control lines | 3 | Count confirmed by the census |
| LCD backlight | 1 | |
| **Total** | **4** | |

That leaves the keypad matrix (budgeted 8 lines) and the side keys
(2) unassigned, and this is where Configuration A earns or loses its
keep. It closes only if one of these holds after the census: the front
board needs fewer lines than budgeted (a serial LCD COB, a 4x3
matrix), freeing Tier 1 spares for the matrix; or the keypad is read
as an analog resistor ladder on one spare ADC pin (one line for the
whole keypad, the classic trick, at the cost of no keypress wake from
deep sleep). If neither holds, Configuration A does not close and the
project uses Configuration B. That is a census outcome, not a defect
in this plan.

**Configuration B: native + MCP23017 expander (the tidy answer).**

Tier 1 as in Configuration A, except 2 pins become the expander's I2C
pair (SDA, SCL, the XIAO's default I2C pins) and 1 pin takes the
expander's interrupt output, leaving 2 spares. Tier 2 keeps the LCD
lines as above, or the LCD can move to the expander; either way it
fits. The expander (16 lines) carries:

| Line use | Count | Notes |
|---|---|---|
| Keypad matrix rows + columns | 8 | Geometry confirmed by the census |
| Side keys | 2 | Monitor and function keys |
| LCD control lines | 3 | Alternative to Tier 2 placement |
| LCD backlight | 1 | |
| PTT sense | 1 | Via interrupt-on-change; or native per Config A |
| Spare | 1 | |
| **Total** | **16** | |

The expander's interrupt-on-change output is wired to a native S3 pin,
so a keypress or PTT press asserts the interrupt and wakes the S3 from
deep sleep; the firmware then reads the expander over I2C to learn
which line changed. The expander stays powered in sleep (its
quiescent draw is in the microamp range, inside the standby budget)
because it is the wake source. This remains the tidy answer for the
keypad matrix plus wake interrupt: one part, one bus, every slow line
in one place, and wake behavior that does not depend on matrix
gymnastics.

Two design notes that survive both configurations. First, **the
FD6818B bus stays on native S3 pins** in both: the 3-wire bus is the
one interface whose timing the replacement firmware must reproduce
faithfully, so SCK, SCN, and SDATA never go through an expander.
Second, PTT sense through the expander (Configuration B) costs an I2C
read of latency between the press and the firmware knowing; that is
milliseconds and acceptable for keying, but if transmit timing work
later wants it tighter, PTT sense is the first candidate to move onto
a native spare, as Configuration A already does. The WROOM-1 carrier
does not have the XIAO's pin scarcity, so on the final board the line
assignments rebalance again; the firmware keeps both the native and
expander drivers either way, so all forms stay one codebase.

**Sources for the tier facts (Seeed Studio, checked 2026-12-22):**
the XIAO ESP32-S3 pin multiplexing page (JTAG pad table: MTDO =
GPIO40, MTDI = GPIO41, MTCK = GPIO39, MTMS = GPIO42; D11 = GPIO42,
D12 = GPIO41; PDM microphone on GPIO41/42; microSD CS on GPIO21; the
GPIO41/42 no-ADC caution; the J1/J2 microphone note), at
wiki.seeedstudio.com/xiao_esp32s3_pin_multiplexing/; and the XIAO
ESP32S3 Sense camera page (the camera slot's 14-GPIO table), at
wiki.seeedstudio.com/xiao_esp32s3_camera_usage/.

## 3. Pad wiring method (bring-up form)

The bring-up form is flying wires from the vacated footprint to the
XIAO. The interposer/carrier board remains the final form; flying wires
are how the design is proven before the carrier is laid out.

1. **Removal.** Hot air rework with flux, temperature controlled, the
   surrounding parts shielded. The removed KDHM8F3K8 is kept, labeled,
   and stored with the unit's records; it is the only stock MCU this
   board will ever have. Every step is photographed for the mod guide,
   including the bare footprint before any wire touches it.
2. **Wiring.** 30 AWG enamel (magnet) wire, one wire per pad, soldered
   under magnification, routed short and flat to the XIAO's edge pads.
   Each wire is identified against the pinout table from section 2 as
   it is soldered, not after.
3. **Mechanical discipline.** Kapton tape over the wired area, a strain
   relief point so no wire's flex reaches its pad joint, and no wire
   routed over the RF section. The board gets handled by its edges for
   the rest of bring-up.
4. **Power discipline.** First power-ups run on a current-limited bench
   supply in place of the battery, limit set low and raised only on
   evidence. The battery returns only after the board draws what the
   census says it should. ESD discipline throughout: mat, strap, and
   the board in a tray when it is not on the bench.

## 4. USB and data rates

There are three data paths, with three different honest rates. They are
not interchangeable.

**(a) The K1 serial port (mic/speaker jacks) stays the compatibility
path.** After the MCU swap, both ends of the clone protocol are ours,
but the lines and the stock protocol stay exactly as they are, because
FR-048 promises CHIRP parity: CHIRP's existing driver speaks the stock
clone protocol at the family's standard 9600 baud, and that rate and
framing are the fallback that must always work. Because both ends are
ours, our own tools may negotiate a faster UART rate on those same
lines for our own transfers; that is an optimization layered on top,
never a change to the stock path. The audio contacts on the same jacks
keep their analog job: microphone, speaker, and the AFSK path ride them
as they always have.

**(b) The XIAO's native USB is the high-rate path.** USB 2.0 full speed
with CDC throughput on the order of 1 MB/s. Firmware images, bulk
memory transfer, logs, and bench debugging move here, not over the K1
port. This is also the wired path the future CAT control (FR-049)
rides.

**(c) BLE carries app traffic.** The coupling protocol's traffic is
small state and commands; BLE's rate is not the constraint and is not
used for bulk transfer.

**USB accessibility options, ranked:**

1. **Mount the XIAO so its USB-C connector sits under the existing K1
   rubber cover area**, if the fit check (section 5) shows the
   geometry works. No case modification, the port stays protected, and
   the cover the radio already has becomes the USB door.
2. **A documented case cutout** aligned to the XIAO's port, filed and
   photographed as a named step in the mod guide. More work and a
   permanent case change, but the most robust access.
3. **Remote-mount USB-C.** The S3's USB signals are dedicated pins
   (GPIO19/20), not part of the broken-out GPIO budget, so a USB-C
   connector of our choosing can be wired from those pins and mounted
   where the case has room, with the XIAO placed wherever it fits best.
   This decouples XIAO placement from port placement entirely.

**Explicitly not recommended: USB over the K1 contacts.** The K1 jacks
are a standard accessory interface; re-purposing their contacts for USB
breaks standard accessories and the CHIRP programming cable, and two
spring contacts in a 2.5/3.5 mm jack are poor signal integrity for USB
in any case. The K1 port keeps its stock meaning.

## 5. Open fit questions for the home session

None of these can be answered from the desk; all of them are answered
with the radio open and a ruler and camera in hand:

1. **XIAO placement.** Candidate positions inside the case, judged on
   wire length to the QFP footprint, distance from the RF section, and
   whether the board clears the battery and the case ribs. Tristen's
   photos of the candidates, with the XIAO (or a paper template of it)
   in place, decide this.
2. **USB option selection.** Option 1 above lives or dies on the fit
   check at the K1 cover; the home session picks between options 1, 2,
   and 3 on measurements, and the pick is recorded as a dated decision
   in this plan's successor note.
3. **Configuration and expander placement.** The census results pick
   Configuration A or B (section 2). If B, the MCP23017 class part
   needs a home that keeps its I2C run short and its 16 lines routable
   to the footprint; decided with the XIAO placement, not separately.
   Either way, which Tier 2 pads get wired, and whether the expansion
   board stays in the bench setup, is settled in the same session.
4. **LCD COB control-line census.** How many lines actually drive the
   front board's LCD driver, and on which pads, is the front board's
   one open unknown. If the census shows the COB interface cannot be
   driven as found, the recorded fallback applies: our own minimal
   display, face parity recorded as an exclusion, and the app becomes
   the primary interface (the path already written into the spec).
5. **Keypad matrix geometry.** Rows and columns as actually wired,
   which fixes the section 2 line allocation from a budget to a table
   and, with the LCD line count, picks Configuration A or B.

When the home session answers these, this plan gets a dated amendment
with the decisions and the measured pinout table, in the same motion as
the capture record it depends on.
