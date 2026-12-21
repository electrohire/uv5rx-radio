<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# UV-5RX modification guide

**Status: IN PROGRESS (skeleton, 2026-12-21).** This guide is being
built from the project's own teardown of unit 1 (Baofeng UV-5RX,
S/N 5RX251241703, board 5RM3.V03.6) and is kept current as work
proceeds (spec FR-045). Steps are labeled:

- **PHOTO-PROVEN** — the step or state is shown in a teardown
  photograph in [`teardown/photos/`](teardown/photos/) and described
  in [`teardown/TEARDOWN-2026-12-21.md`](teardown/TEARDOWN-2026-12-21.md).
- **PENDING** — the step is planned but not yet photographed or
  verified on a unit; text is a placeholder for the verified
  version.
- **PHOTO NEEDED** — a specific photograph is owed; the placeholder
  names exactly what it must show. When the photo lands it is added
  to `teardown/photos/` and the placeholder is replaced by the
  verified step.

Nothing in this guide has been soldered, probed under power, or
otherwise performed on unit 1 yet. The unit was opened and
photographed only. Do not treat PENDING steps as instructions until
they are marked verified.

## Safety and ESD

- Remove the battery pack before opening the case or touching the
  board. The pack is 7.4 V, 1800 mAh; shorting its rails on the
  board can destroy the radio.
- Work on an ESD mat with a wrist strap, or at minimum discharge
  yourself on a grounded metal surface before handling the board
  and avoid synthetic clothing at the bench. The RF transceiver is
  a fine-pitch CMOS part.
- Power the opened board only from a current-limited bench supply
  set to pack voltage, never from the charger, until the bench rig
  step (spec task T-16) is verified and written up here.
- Transmit tests are into a dummy load or cabled and attenuated,
  never into an antenna, until a build is verified lawful and
  clean. See the README's legal and safety section.
- The stock MCU is one-time-programmable. No step in this guide
  reflashes it, and no step attempts to defeat readout or write
  protection on any chip. The modification replaces the controller;
  it does not patch the stock one.

## Tools needed

Proven in hand (used for the work recorded so far):

- Precision screwdrivers for the case screws (size to be confirmed
  against the screw-location photo below).
- Spudger / plastic opening tools for the case seams.
- A programming cable of the FTDI class for the Kenwood K1 two-pin
  jack (read-only configuration work; see `tools/`).
- Camera: every step of this guide exists because it was
  photographed. Photograph yours as you go.

Needed for the coming steps (per the FD6818B connection guide,
[`fd6818b-connection-guide.md`](fd6818b-connection-guide.md)):

- Logic analyzer, 4+ channels, 25 MSa/s or better, for the
  MCU-to-FD6818B bus captures.
- Fine probe tips, micro-grabbers, or pogo pins for the bus traces
  (the guide's probing order: vias/series parts first, MCU-side
  QFP pins second, chip pins last).
- Current-limited bench supply (pack voltage, adjustable current
  ceiling) and a multimeter.
- Dummy load and an SMA adapter set for transmit tests.
- Soldering: fine-tip iron, thin solder, flux, and hot air for the
  QFP-44 MCU removal (stage 1, spec task T-17) — that step is
  PENDING and will be written up only after it is performed.

## Before you open it: preserve the configuration

The stock configuration (channels, settings, calibration-derived
values) lives in the radio's 8 KiB configuration space and is the
only copy of your unit's factory state. Read it out first, with
the read-only tools in [`../tools/`](../tools/), and keep the
image and its SHA-256 somewhere safe. The tools cannot write to
the radio. Unit 1's baseline image hash is on record in the
teardown record; yours will differ.

## Disassembly

The order below follows unit 1's teardown photographs
(2026-12-21). Unit 1's configuration state was not changed by the
teardown. Whether the unit has since been reassembled is not
stated in the teardown record, and this guide does not claim it;
the record states the unit was opened and photographed only.

1. **Remove the battery pack.** PHOTO-PROVEN (the board views show
   the radio with the pack off and the case open).
   > **PHOTO NEEDED — battery latch and pack removal.** A shot of
   > the rear of the radio showing the latch and the pack sliding
   > off, so a first-time reader does not force it.
2. **Remove the case screws and open the case.** PENDING.
   > **PHOTO NEEDED — case screw locations.** The rear case with
   > every screw circled, screw sizes noted, and the opening order
   > (which seam releases first) shown. The current photos begin
   > with the case already open, so screw count and locations are
   > not yet on record.
3. **Main board, component side.** PHOTO-PROVEN
   (`photos/board-overview.jpg`): the full main board in the front
   case half — MCU lower left, shielded RF section lower right,
   K1 jacks and audio parts on the left edge, antenna connector and
   RF filter inductors at the top.
4. **Front board separation.** PHOTO-PROVEN as a state
   (`photos/front-board-overview.jpg`): the front (keypad/LCD)
   board separated and viewed from its LCD side — keypad contacts,
   the chip-on-board LCD driver blob, and the board silkscreen
   **5RM3.V03.6 / 24.04.24**.
   > **PHOTO NEEDED — front-board connector.** A close-up of the
   > connector or flex that joins the front board to the main
   > board, mid-separation, showing how it releases. This interface
   > is a named open unknown in the spec (FR-017); the photo feeds
   > the census, not just this guide.
5. **Board details.** PHOTO-PROVEN: MCU and crystal
   (`photos/mcu-closeup.jpg`), RF section
   (`photos/rf-section-closeup.jpg`), FD6818B and its crystal
   (`photos/fd6818b-closeup.jpg`), K1 jack area
   (`photos/k1-jack-area.jpg`), PA and filter areas
   (`photos/rf-pa-area.jpg`, `photos/pa-closeup.jpg`,
   `photos/rf-filters-closeup.jpg`), top header area
   (`photos/top-header-area.jpg`), front-board op-amp and
   silkscreen (`photos/front-board-lm2904b.jpg`,
   `photos/front-board-silk.jpg`), front-board edge and LCD flex
   area (`photos/front-board-edge.jpg`).

Reassembly is the reverse order. It is PENDING as a written step
until a unit is reassembled and function-checked on record.

## Chip map (main board, component side)

All identifications are from unit 1's teardown photographs; see
the teardown record for the evidence status of each.

| Part | Marking | Package / location | Role |
|---|---|---|---|
| MCU | **KDHM8F3K8** / 254201T | QFP-44, lower left | Stock controller. OTP, undocumented; replaced by this project, never reflashed. |
| MCU crystal | 16.000 MHz | Can, directly above the MCU | MCU clock. |
| RF transceiver | **FD6818B** / CS4372XC | QFN, shielded RF section, lower right | The radio. BK4829 register-compatible (to be confirmed on-unit, register 0x00 expected 0x4829); 3-wire bus; FSK packet modem at registers 0x58-0x5F. |
| RF reference crystal | 26 MHz (can marked 26.4S1 / JPL) | Beside the FD6818B | Transceiver reference. |
| Audio amplifier | MIX **D2822M** | Near the K1 jacks, left edge | Speaker audio amp (TDA2822M class). |
| Op-amp | 3PEAK **LM2904B** | Front board | Dual op-amp; its exact role is a census item (traced, not guessed). |
| LCD driver | (chip-on-board) | Front board, epoxy blob | Drives the stock display; interface is spec FR-017's named unknown. |
| **Not identified** | (illegible) | MSOP-10, immediately right of the MCU | FM-tuner candidate (RDA5807M class). **Not identified; no role claimed.** |
| **Not identified** | LT-ZY / 2508 | SOIC-8, near the MCU (visible in `photos/rf-section-closeup.jpg`) | Function not yet identified. |

Also on record: no external EEPROM package and no JTAG/debug
header were found on either side of the board.

### The FD6818B bus connection points

From the BK4829 datasheet (see the connection guide for the full
method and its evidence labels):

- **Pin 25 = SCK** (clock), **pin 26 = SCN** (chip select, active
  low), **pin 27 = SDATA** (bidirectional data). Supply 3.0-3.6 V;
  meter the rail at pin 11 before connecting anything; analyzer
  threshold near 1.6 V.
- Probe the vias or series parts on the traces leaving pins
  25-27, not the QFN pins themselves. The marked-up photograph
  `photos/fd6818b-bus-edge-annotated.jpg` shows the bus edge on
  unit 1's chip.
- Capture from before power-on, trigger on SCN falling: the first
  frame of interest is the boot read of register 0x00.

> **PHOTO NEEDED — QFP-44 pad close-up.** The MCU footprint after
> removal (stage 1), pads clean, so the interposer/carrier
> soldering step can be written against a real photograph.
>
> **PHOTO NEEDED — bus trace vias.** A close-up of the three bus
> traces between the MCU and the FD6818B with the chosen probe
> points marked, once the traces are continuity-confirmed
> (census task T-10).
>
> **PHOTO NEEDED — the two unidentified parts.** Straight-down,
> flash-off-center close-ups of the MSOP-10 beside the MCU and the
> SOIC-8 marked LT-ZY / 2508, close enough to read any marking.

## Modification steps

PENDING. The modification itself (MCU isolation/removal, ESP32-S3
stage-1 wiring, carrier fitting) has not been performed on any
unit yet. Each step will be added here, with photographs, as it is
performed and verified under the spec's tasks (T-16, T-17, T-35,
T-36). Until then this section is deliberately empty of
instructions: a mod guide that guesses at an unperformed mod is
worse than no guide.

## Verification after modification

PENDING, with the spec's tasks: boot + chip ID (T-19), tune and
receive agreement (T-20), dummy-load transmit (T-22), the
1,000-frame modem test (T-24), the OTA fault battery (T-25 to
T-29), and the rev-1 parity matrix against a stock unit (T-38).
Each will be written up here with its measurements when it runs.
