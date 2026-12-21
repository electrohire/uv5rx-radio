<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# Firmware

The replacement-controller firmware lands here. Nothing is built yet.

Per the project specification (`../specs/spec.md`), the firmware is:

- **Target:** an ESP32-S3 module (WROOM-1 class) that fully replaces
  the stock KDHM8F3K8 microcontroller and drives the radio's FD6818B
  (BK4829-register-compatible) RF transceiver over its 3-wire bus.
- **Framework:** ESP-IDF.
- **Radio services:** tuning, receive, dummy-load-verified transmit,
  and the FD6818B hardware FSK packet modem (registers 0x58-0x5F) as
  the physical layer for MPCodec semantic messages, in the plaintext,
  station-identified amateur-band profile defined by the spec.
- **Power:** rendezvous operation against the spec's standby budget
  (10 days on the 13.32 Wh pack; see FR-003 in the spec).
- **Updates:** A/B OTA partitions with signed images, anti-rollback,
  and automatic rollback on a failed boot health check. **BLE OTA is
  the required field path** (no Wi-Fi infrastructure assumed); Wi-Fi
  OTA is the bench path; a wired recovery floor remains available.

Build stages, per `../specs/tasks.md`: a flying-wire dev prototype
first (Phase 3), transmit and modem next (Phase 4), OTA with its
fault battery (Phase 5), codec integration and the gate run
(Phase 6), and a designed carrier board last (Phase 7).

The MPCodec codec core itself is a separate program and is not part
of this repository; this firmware will consume it as a component
when the integration phase arrives.
