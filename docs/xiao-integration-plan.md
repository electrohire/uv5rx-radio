<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# XIAO ESP32-S3 integration plan for the UV-5RX

**Status: PLAN, 2026-12-22. Nothing in this document has been performed.**
Owner decision 2026-12-22: the development controller is the Seeed XIAO
ESP32-S3 (no camera; the plain board, not the Sense). The final carrier
board uses a WROOM-1 class ESP32-S3 module in the same firmware. This
plan covers how the XIAO integrates with the stock 5RM3 board during
bring-up: what happens in what order, how the keypad and front board are
handled, how the XIAO is wired to the vacated MCU footprint, and how USB
and data move. It assumes the FD6818B connection guide and the capture
matrix already on file.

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
reachable from the pads after removal. The problem is pin count: the
XIAO breaks out only 11 GPIOs, and the timing-critical and analog lines
already claim most of them. The slow digital lines therefore go on an
I2C GPIO expander:

- **Expander: MCP23017 class, 16 lines.** It carries the keypad matrix,
  the side keys, the LCD control lines, the LCD backlight, and PTT
  sense. Its interrupt-on-change output is wired to a native S3 pin, so
  a keypress or PTT press asserts the interrupt and wakes the S3 from
  deep sleep; the firmware then reads the expander over I2C to learn
  which line changed. The expander stays powered in sleep (its
  quiescent draw is in the microamp range, inside the standby budget)
  because it is the wake source.
- **The FD6818B bus stays on native S3 pins.** The 3-wire bus is the one
  interface whose timing the replacement firmware must reproduce
  faithfully, so SCK, SCN, and SDATA never go through an expander.

### Proposed pin budget

Native XIAO ESP32-S3 pins (11 broken out; USB D-/D+ are dedicated S3
pins, GPIO19/20, and are not part of this budget):

| Pin use | Count | Notes |
|---|---|---|
| FD6818B bus: SCK, SCN, SDATA | 3 | Timing-critical, native only |
| I2C to expander: SDA, SCL | 2 | The XIAO's default I2C pair |
| Expander interrupt (INT) | 1 | Wake source from deep sleep |
| Battery voltage ADC | 1 | Divider point from the census |
| Mic line ADC | 1 | Recognizer tap (the Axiovex codec, owner build) |
| Audio PWM out | 1 | Beeps and sidetone class audio |
| Spare | 2 | Held for census surprises |
| **Total** | **11** | |

Expander lines (MCP23017 class, 16):

| Line use | Count | Notes |
|---|---|---|
| Keypad matrix rows + columns | 8 | Geometry confirmed by the census |
| Side keys | 2 | Monitor and function keys |
| LCD control lines | 3 | Count confirmed by the census |
| LCD backlight | 1 | |
| PTT sense | 1 | Via interrupt-on-change |
| Spare | 1 | |
| **Total** | **16** | |

Two design notes on this budget. First, PTT sense through the expander
costs an I2C read of latency between the press and the firmware knowing;
that is milliseconds and acceptable for keying, but if transmit timing
work later wants it tighter, PTT sense is the first candidate to move
onto a native spare. Second, the WROOM-1 carrier does not have the
XIAO's pin scarcity, so on the final board some expander lines may move
back to native pins; the firmware keeps the expander driver either way,
so the two forms stay one codebase.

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
3. **Expander placement.** The MCP23017 class part needs a home that
   keeps its I2C run short and its 16 lines routable to the footprint;
   decided with the XIAO placement, not separately.
4. **LCD COB control-line census.** How many lines actually drive the
   front board's LCD driver, and on which pads, is the front board's
   one open unknown. If the census shows the COB interface cannot be
   driven as found, the recorded fallback applies: our own minimal
   display, face parity recorded as an exclusion, and the app becomes
   the primary interface (the path already written into the spec).
5. **Keypad matrix geometry.** Rows and columns as actually wired,
   which fixes the expander line allocation in section 2 from a budget
   to a table.

When the home session answers these, this plan gets a dated amendment
with the decisions and the measured pinout table, in the same motion as
the capture record it depends on.
