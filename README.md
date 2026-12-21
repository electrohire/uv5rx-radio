<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# UV-5RX MPCodec Radio

An open reverse-engineering and firmware project that rebuilds a
$19.99 Baofeng UV-5RX handheld around a new controller: first as a
full stock-parity radio with BLE and a phone app (revision 1, fully
open), and, in its owner's private builds, as a low-energy MPCodec
radio. MPCodec is a semantic voice codec: sender and receiver share
a model of what can be said, so only the small residual that picks
out the actual message crosses the air. This project gives that
codec a real radio body, and gives everyone else the complete
radio without it. The stock microcontroller is one-time-programmable and can never
be reflashed, so the build replaces it with an ESP32-S3 that drives the
radio's own FD6818B RF transceiver (register-compatible with the Beken
BK4829) directly, uses the chip's hardware FSK packet modem as the
physical layer, and is designed around one governing number: the
13.32 Wh battery pack, a 10-day rendezvous standby target, and the
lowest energy per intelligible message we can measure. Firmware
updates are over-the-air, including BLE OTA with signed images and
automatic rollback.

## What is open source here, and what is not

This repository is a public open-source project (Apache 2.0), and
the system it describes is complete without anything proprietary:

- **Open (this repo):** the reverse engineering, the teardown
  breakdown and mod guide, the replacement-controller firmware, the
  BLE coupling protocol, and the Android app. **Revision 1** of the
  firmware reproduces the stock radio's full feature set on the new
  controller, adds BLE coupling and the phone app, and includes a
  documented plain data mode over the FSK modem.
- **Not open (not in this repo): MPCodec itself.** The MPCodec
  codec is proprietary and lives in its owner's private repository.
  The firmware treats it as an optional component behind a defined
  interface: the public build links a null-codec stub and loses no
  non-codec feature; the owner's own build process adds the codec
  component privately. Others build and use the full system without
  the codec. See FR-043 in [`specs/spec.md`](specs/spec.md).

## Status: what is proven, and what is next

Work began 2026-12-16. As of 2026-12-21, on the project's unit 1
(UV-5RX, serial 5RX251241703):

**Proven** (measured on the actual radio, or read from a primary
document in hand):

- The radio's full 8,192-byte configuration was read out over the
  programming cable, twice, byte-identical (SHA-256
  `4707c951ef122e8c509aabe6cc7ebaf2a54050c68342aab31e70c4cec66d7ad3`),
  and decoded field by field. A controlled-diff session (one keypad
  change, one read, one diff, revert, verify) then proved the memory
  map byte by byte: squelch, TX power, battery save, timeout timer,
  beep, VFO state, channel save/delete behavior.
- The clone protocol exposes exactly the 0x0000-0x2000 configuration
  space and nothing else (address probe, 2026-12-20). The stock
  program ROM is not readable over the cable.
- The stock MCU is a **KDHM8F3K8** (QFP-44, photo-proven at teardown),
  an undocumented one-time-programmable part. Baofeng's own FAQ states
  the series firmware cannot be updated. **This project does not
  flash, patch, or read out the stock MCU.**
- The RF transceiver is an **FD6818B** (photo-proven), register-
  compatible with the Beken **BK4829**: a 3-wire serial control bus
  (chip pins 25 SCK, 26 SCN, 27 SDATA) and a complete FSK packet
  modem at registers 0x58-0x5F.
- The board is a 5RM3.V03.6 (silkscreen, dated 24.04.24). The battery
  is a BL-5 pack, 7.4 V, 1800 mAh, 13.32 Wh.

**Next:** logic-analyzer bus captures of the MCU-to-FD6818B
conversation (boot, tuning, squelch, transmit), confirmation of the
chip ID readback on this unit (register 0x00, expected 0x4829), the
stock MCU pinout trace, and the full signal census. Then a
flying-wire ESP32-S3 prototype, the modem and OTA work, and
**revision 1: full stock feature parity plus BLE coupling and the
Android app** (spec Amendment 1, 2026-12-21). The MPCodec gate run
follows on the owner's private build only, and a carrier board
closes the program. The full specification is in
[`specs/`](specs/), and the complete dated project record is
[`docs/journey-log.md`](docs/journey-log.md).

## Repository layout

| Path | Contents |
|---|---|
| `docs/` | The journey log, the teardown and reverse-engineering plans, the firmware-candidate dossier, the FD6818B research and connection guide, and the modification guide ([`docs/mod-guide.md`](docs/mod-guide.md), in progress). |
| `apps/` | The Android companion app (lands with revision 1, after its wireframes are approved by frame name). |
| `docs/teardown/` | Unit 1 evidence records: the decoded configuration map, the unknowns census, the controlled-diff session record, the address-probe record, and the teardown record, with board photographs in `photos/`. |
| `specs/` | The spec-kit + AEE package: `spec.md` (requirements), `plan.md`, `tasks.md` (37 tasks in 7 phases), and `claims.md` (the claims register; every material claim carries a falsifier and a named test case). |
| `tools/` | The protocol tools used to read the radio. **They are read-only against the radio by construction** (see below). |
| `firmware/` | Where the ESP32-S3 / ESP-IDF firmware will land. Nothing is built yet. |

## Tools are read-only

Everything in `tools/` can only *read* a radio. The dump script's
every transmitted payload passes a send allowlist (handshake bytes
and bounded read requests only); it has no upload path at all, and
the address probe likewise sends nothing but read requests. This
project has never uploaded anything to a radio. Raw configuration
image binaries are deliberately not published in this repository;
the records cite their SHA-256 hashes instead.

## Roadmap (spec phase order)

1. **Bus captures and chip confirmation** — logic-analyzer captures
   across the boot/tune/squelch/transmit matrix; FD6818B ID readback.
2. **Pinout trace and signal census** — stock MCU pin functions at
   the QFP-44 footprint; every board signal the new controller needs.
3. **Dev-prototype bring-up** — ESP32-S3 wired to the board: boot,
   chip ID, tune and receive.
4. **Transmit and modem** — dummy-load transmit; the 1,000-frame FSK
   modem test.
5. **OTA implementation and tests** — A/B partitions, signed images,
   BLE OTA and Wi-Fi OTA, forced-failure rollback battery.
6. **Revision 1: stock parity + BLE + app** — every stock feature
   working on the new controller (parity matrix against a stock
   unit), the BLE coupling protocol, and the Android app.
7. **Codec integration and the gate (owner's build only)** — the
   proprietary MPCodec component added by the owner's private build
   process; the frozen-corpus gate run on real silicon; the 72-hour
   standby run. The public build ships the same system with the
   plain data mode and no codec.
8. **Carrier** — a designed board in the stock MCU footprint.

## Legal and safety

This project modifies amateur radio equipment and is written for
licensed amateur operators working on their own radios.

- Transmissions on amateur bands must comply with the rules of the
  operator's jurisdiction (in the US, 47 CFR Part 97): licensed
  control operators, station identification, authorized bands,
  bandwidth, and power.
- The amateur-band profile of this project is **plaintext and
  non-obscuring**: publicly documented formats, integrity checks,
  station identification in the clear. Encryption does not belong on
  amateur bands and is not part of the on-air design.
- Bench transmit work is done cabled, attenuated, or into a dummy
  load, never into an antenna, until a build is verified lawful and
  clean.
- Opening a radio, probing a live board, and removing surface-mount
  parts can destroy the radio and can injure the operator. Work
  current-limited, mind the battery, and do not repeat a step you do
  not understand.
- The stock MCU is one-time-programmable. Nothing here reflashes it,
  and no step in this project attempts to defeat readout or write
  protection on any chip.

## License

Apache License 2.0; see [`LICENSE`](LICENSE). Copyright ElectroHire, Inc. Contributions are welcome; see
[`CONTRIBUTING.md`](CONTRIBUTING.md) and the project's
[`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
