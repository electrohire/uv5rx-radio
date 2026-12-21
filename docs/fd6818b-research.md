<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# FD6818B RF transceiver research

Date: 2026-12-21. Purpose: identify the RF chip found on Tristen's UV-5RX board
(marked FD6818B, second line CS4372XC, QFN in the shielded RF section, 26 MHz
reference crystal beside it; MCU KDHM8F3K8; board silkscreen 5RM3.V03.6 dated
24.04.24) and determine what documentation and community work exist for driving
it from a replacement (piggyback) controller.

Sections: Proven (measured or documented in a primary artifact), Reported
(credible community sources, not independently verified here), Inferred
(reasoning from the above).

## Bottom line

- The FD6818B is **not** register-compatible with the Beken BK4819. Do not use
  the Quansheng UV-K5 / BK4819 register map or BK4819 init values on it.
- The FD6818B **is** register-compatible with the Beken **BK4829** (the chip in
  the Quansheng UV-K1 and UV-K5 V3), on the strength of a working driver port
  and repeated chip-ID readbacks. Its register 0x00 reads **0x4829**.
- A full register definition document for the FD6818B circulates publicly, and
  several open firmware projects already drive the chip, including a complete
  FSK modem block. A usable register map exists today.

## 1. Who makes the FD6818 / FD6818B, and is documentation public?

**Proven**

- No manufacturer datasheet for the FD6818 or FD6818B was found in any public
  source searched (English and Chinese). No vendor page, distributor listing,
  or official programming guide is public. The chip appears in Chinese radio
  service manuals only as a BOM line, e.g. the Kydera CDR-300UV / Retevis RT73
  service manual lists "101-1FD6818X-000 FD6818 QFN-0.5-32"
  (https://manuals.plus/m/58dc63dc250d4b169447030919a681b6859a5f11100ce52d5a480b7bd461ef60).
- A full register-level document titled "FD6818B Registers Definition", dated
  2025/1/11, is publicly downloadable as a GitHub attachment in the Baofeng
  UV-5RM/5RH reverse-engineering community. It defines registers 0x00 through
  at least 0x7E with bit fields and defaults
  (https://github.com/user-attachments/files/25532008/FD6818B.Registers.Definition.pdf).
- Beken's own datasheet for the BK4829 **is** public (DS-BK4829-E01 V1.0,
  © 2023 Beken Corporation), including pinout: pin 25 SCK, pin 26 SCN,
  pin 27 SDATA (https://www.alldatasheet.com/html-pdf/2171272/BEKEN/BK4829/3053/17/BK4829.html).

**Reported**

- RadioFoundry's measured FD6818 page documents the control bus from bench
  work and treats the FD6818 and FD6818B as two synthesizer "set-ups" (A and B)
  of one chip family (https://radiofoundry.pages.dev/docs/spec/rf-fd6818).

**Inferred**

- The silicon vendor behind the FD6818 marking is not publicly named anywhere
  found. The part behaves as a Beken-compatible second source: the plain
  FD6818 mirrors the BK4819 register map and ID, and the FD6818B mirrors the
  BK4829. Whether it is licensed, cloned, or a re-mark is not documented.

## 2. Is the FD6818B register-compatible with the BK4819?

**Verdict: No. It matches the BK4829 instead.**

**Proven**

- FD6818B is not register-compatible with the FD6818, and the FD6818 is the one
  that matches the BK4819. The Aura firmware project (open Rust firmware for
  the Baofeng UV-K6 family) states the two FD chips "are not
  register-compatible — firmware built for one will not work correctly (or at
  all) on the other," and gives the readback test: register 0 (CHIPID) reads
  0x4819 on an FD6818 and 0x4829 on an FD6818B
  (https://github.com/sophiel-meow/bf-k61-firmware-aura).
- Direct measurement on three Baofeng UV-5R Mini units, matching chip marking
  to register 0 readback on the same radio: FD6818B-marked chips read 0x4829
  (two units), the FD6818-marked chip read 0x4819
  (https://blog.mm9pdy.net/posts/uv5r-nrfb-single-build/).
- A 5RH Pro owner read register 0x00 as 0x4829 on an FD6818B unit with a
  CH341A, and found the stock firmware had sent BK4819-style (FD6818)
  initialization, which broke TX/RX audio until patched to BK4829-style
  settings (https://www.facebook.com/groups/808920029174333/permalink/29406211742351780/).
- The amoxu UV-5RM/UV-5RH reverse-engineering project ported the **BK4829
  driver from the Quansheng UV-K1 / UV-K5 V3 firmware** to an FD6818B radio
  (UV-5RH "YP07" version) and confirmed by practical testing that the driver
  operates correctly, concluding the FD6818B is register-compatible with the
  BK4829. The same report notes the BK4819 and FD6818 driver layers share
  identical three-wire serial timing, near-identical code, identical register
  address tables, and identical initialization magic values
  (https://github.com/amoxu/Baofeng-UV-5RM-5RH-RE/issues/18).
- Control bus: the FD6818 family uses a **three-wire serial register bus**
  (chip select active low, clock, one bidirectional data line) — the same
  style as the BK4819 and BK4829. RadioFoundry measured the frame format:
  CS low, 8-bit address (bit 7 = 1 for read, 0 for write), 16-bit data MSB
  first, CS high; about 1 µs clock half-periods
  (https://radiofoundry.pages.dev/docs/spec/rf-fd6818). On the UV-5RH board
  the lines are MCU pins PA2 (SCLK), PA3 (SDIO), PC13 (enable/latch)
  (https://github.com/amoxu/Baofeng-UV-5RM-5RH-RE/issues/18).

**Reported**

- On the Baofeng DM-32UV, the dm32-info project cautions that the ID register
  may not separate the two FD6818 variants: per OpenDMR's test notes, both RF
  sections read back 0x4819 there, and RadioFoundry instead distinguishes them
  by synthesizer lock behavior and register 0x3D. This conflicts with the
  0x4829 readbacks above and is unresolved; it may reflect a third variant or
  a board-level difference
  (https://github.com/Chicago-Offline/dm32-info/blob/main/FIRMWARE.md).
- Baofeng's own firmware naming tracks the chip: builds named NRF target the
  FD6818, builds named NRFB target the FD6818B, and BK builds target a real
  BK4819, on otherwise identical boards
  (https://blog.mm9pdy.net/posts/uv5r-nrfb-single-build/,
  https://github.com/pkkshadow/UV-5RM-Radio-Mod).

**Inferred**

- For Tristen's unit, the chip marking FD6818B is already read directly off
  the package, so the expected register 0x00 readback is 0x4829. The bus
  capture planned for this program should still record the actual readback,
  both to confirm the marking and to settle the DM-32UV discrepancy for this
  board.

## 3. Which production radios use the FD6818B, and what open work exists?

**Proven (teardown, marking, or working firmware on the model)**

- Baofeng UV-5RM / UV-5RH, NRFB builds including the "YP07" hardware version
  (teardown confirmed FD6818B). Open work: the amoxu reverse-engineering repo,
  the open bf-5rh-firmware-open firmware, and the UV-5RM Radio Mod, which
  ships a dedicated image for CHIPID 0x4829 units
  (https://github.com/amoxu/Baofeng-UV-5RM-5RH-RE/issues/18,
  https://github.com/pkkshadow/UV-5RM-Radio-Mod).
- Baofeng UV-5R Mini, NRFB builds (marking and 0x4829 readback on the same
  units) (https://blog.mm9pdy.net/posts/uv5r-nrfb-single-build/).
- Baofeng UV-K6 family (UV-K6, K61, K63, K67, K69, Aigo E618S rebrands), B-chip
  units. Open work: Aura's fd6818b branch ("TX/RX works, still
  incomplete/experimental") and the Flux firmware, whose current target is
  specifically the FD6818B K6
  (https://github.com/sophiel-meow/bf-k61-firmware-aura,
  https://github.com/tcarwash/flux_radio).
- Baofeng DM-32UV (newer production, stock firmware DM32.NRFB.01.050) and
  Baofeng DM-36 (board DM36-C7000-V2.0, FD6818B fitted). Open work: OpenDMR
  (FD6818B support fixed in v0.9.3), WaveX, and RadioFoundry's from-scratch
  firmware and measured hardware documentation
  (https://www.n6jet.com/opendmr-dm32uv-firmware.html,
  https://radiofoundry.org/docs/spec/hardware-dm36).
- BTECH BF-F8HP Pro, NRFB hardware variant: FD6818B on a 3-wire bus, with an
  open bring-up project (OpenF8HP) that has the sibling FD6818 receiving;
  FD6818B support is the project's other variant
  (https://sarahsforge.dev/projects/OpenF8HP).
- Baofeng 5RH Pro (FD6818B found on teardown after a bad factory update)
  (https://www.facebook.com/groups/808920029174333/permalink/29406211742351780/).
- Tristen's UV-5RX (this program, 2026-12-21): board silkscreen 5RM3.V03.6,
  which places it in the same KDH board family as the UV-5RM line above.

**Reported**

- Baofeng UV-17 Pro GPS and UV-18 Pro ship with the plain FD6818 (teardown of
  a UV-17 Pro GPS shows an FD6818; factory firmware packages for both are
  named "6818"), not the B — listed here because the task asked; treat the B
  as unproven for the 17/18 line
  (https://www.glaver.org/blog/?p=1653,
  https://github.com/amoxu/Baofeng-UV-5RM-5RH-RE/issues/6).
- Radioddity GD-88 and Kydera CDR-300UV / Retevis RT73 use FD6818 (plain) as
  one of several fitted RF chips across batches
  (https://radiofoundry.pages.dev/docs/spec/radios,
  https://manuals.plus/m/58dc63dc250d4b169447030919a681b6859a5f11100ce52d5a480b7bd461ef60).

**Inferred**

- The FD6818B is Baofeng's current-production substitute across the whole KDH
  analog line and the newer DMR line: any recent Baofeng analog handheld is
  more likely to carry it than a real Beken part. That is good news for this
  program, because the community driver work is active and current.

## 4. What this gives a piggyback controller

The chip is documented well enough to drive today, from three independent
sources that agree: the FD6818B register definition document, Beken's public
BK4829 datasheet, and working open-source drivers (Aura fd6818b branch, the
5RH BK4829-driver port, RadioFoundry's measured FD6818 driver).

From the FD6818B register definition
(https://github.com/user-attachments/files/25532008/FD6818B.Registers.Definition.pdf)
and the BK4829 datasheet
(https://www.alldatasheet.com/html-pdf/2171272/BEKEN/BK4829/3053/17/BK4829.html):

- **Tuning**: registers 0x38/0x39 hold the channel frequency as a 32-bit word
  in 10 Hz units. Register 0x3B is the crystal reference word (26 MHz mode
  selected in 0x3C). VCO calibration is triggered by register 0x30 bit 15;
  synthesizer lock reads back in register 0x0C bit 9 (RadioFoundry measured).
- **RSSI and squelch**: register 0x67 gives RSSI (0.5 dB per step, RSSI in dBm
  ≈ value/2 − 160); register 0x62 gives post-ADC signal strength; squelch
  thresholds and delays are in 0x78 and 0x4D–0x4F, with squelch state in
  0x0C bit 1.
- **FSK modem (the MPCodec-relevant block)**: registers 0x58–0x5F implement a
  complete packet modem — FSK 1.2K/2.4K, FFSK 1200/1800 and 1200/2400, and
  NOAA SAME modes; programmable preamble and up to 4 sync bytes (0x5A/0x5B);
  optional hardware CRC (0x5C); TX FIFO 128 words and RX FIFO through the
  single data register 0x5F; scrambling and data invert options (0x59);
  sync-found, CRC-pass, and FIFO interrupts in 0x02/0x3F and status in 0x0B.
- **Signaling**: CTCSS/CDCSS transmit in 0x51, detection in 0x52, tone
  generators in 0x70–0x72, DTMF/5-tone detection enable in 0x24 with decoded
  digits read from 0x0B.
- **Board control through the RF chip**: register 0x33 drives the chip's GPIO
  pins, which on the 5RH board switch the TX and RX band filters (the same
  role is expected on the 5RX board, to be confirmed by capture). Register
  0x36 sets the PA bias (VRAMP) output.
- **Audio**: AF output select and gains in 0x47/0x48, including an "FSK out
  for RX test" AF routing (0x47 bits 11:8 = 0x8) that can feed raw modem audio
  to a controller ADC if the hardware FIFO path is not wanted.

**Caveats (proven or reported)**

- BK4819 (UV-K5) register *values* do not transfer: KDH used similar-looking
  setup tables for both chips, which misled early identification attempts,
  and a BK4819-style init on an FD6818B chip leaves the radio unable to
  transmit or receive correctly (sources in section 2). Use BK4829 values and
  the FD6818B definition, not the UV-K5 corpus.
- Initialization is not just the register map: RadioFoundry found two
  synthesizer set-up tables (A and B) with different lock edges and a gap
  between VCO halves, and OpenDMR 0.9.2 shipped B support that transmitted
  about 9 MHz off frequency before 0.9.3 fixed it. The per-board init values
  for Tristen's 5RM3 board should come from this program's own bus captures of
  the stock firmware, checked against the open drivers, rather than copied
  blind from another model
  (https://radiofoundry.pages.dev/docs/spec/rf-fd6818,
  https://www.n6jet.com/opendmr-dm32uv-firmware.html).
- The stock MCU (KDHM8F3K8) remains undocumented; none of this changes the
  piggyback plan. It strengthens it: the RF chip is the one part of the radio
  that no longer needs register-level reverse engineering from scratch.

## Sources

- Aura firmware (UV-K6), hardware-variant note and CHIPID values:
  https://github.com/sophiel-meow/bf-k61-firmware-aura
- amoxu, UV-5RH reverse engineering issue 18 (FD6818B, BK4829 driver port):
  https://github.com/amoxu/Baofeng-UV-5RM-5RH-RE/issues/18
- FD6818B Registers Definition (2025/1/11):
  https://github.com/user-attachments/files/25532008/FD6818B.Registers.Definition.pdf
- MM9PDY, "Why there are three firmware files for the UV-5R Mini":
  https://blog.mm9pdy.net/posts/uv5r-nrfb-single-build/
- RadioFoundry, FD6818 RF transceiver (bus timing, lock):
  https://radiofoundry.pages.dev/docs/spec/rf-fd6818
- RadioFoundry, Baofeng DM-36 hardware:
  https://radiofoundry.org/docs/spec/hardware-dm36
- Beken BK4829 datasheet (public):
  https://www.alldatasheet.com/html-pdf/2171272/BEKEN/BK4829/3053/17/BK4829.html
- UV-5RM Radio Mod (0x4829 image): https://github.com/pkkshadow/UV-5RM-Radio-Mod
- Flux firmware (K6 FD6818B): https://github.com/tcarwash/flux_radio
- OpenDMR notes (N6JET): https://www.n6jet.com/opendmr-dm32uv-firmware.html
- dm32-info firmware tracking (ID-register caveat):
  https://github.com/Chicago-Offline/dm32-info/blob/main/FIRMWARE.md
- OpenF8HP (BF-F8HP Pro): https://sarahsforge.dev/projects/OpenF8HP
- UV-17 Pro GPS teardown: https://www.glaver.org/blog/?p=1653
