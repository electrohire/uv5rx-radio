<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# FD6818B connection guide: what to connect to for a bus capture

Date: 2026-12-21. Purpose: everything Tristen needs, in one place, to hook a
logic analyzer onto the FD6818B control bus in his UV-5RX (board 5RM3.V03.6,
MCU KDHM8F3K8) when he does the capture at home. Companion to
`uv-5rx-fd6818b-research.md` (what the chip is) — this file is only about the
physical and electrical connection.

Sections: Proven (datasheet or primary document), Reported (community
projects, not re-verified here), Inferred (reasoning from the above).

## Bottom line

- The three bus wires land on FD6818B **pin 25 (SCK, clock), pin 26 (SCN,
  chip select, active low), pin 27 (SDATA, bidirectional data)** — Beken
  BK4829 datasheet pin table. The FD6818B is register-compatible with the
  BK4829 and is fitted in the same QFN-32 package, so these pin numbers are
  the ones to probe. Confirm them on the board by the checks in section 4
  before trusting a capture.
- The bus runs in the chip's 3.0 to 3.6 V supply domain (nominal 3.3 V).
  Measure the rail on the board first; do not take the number on faith.
- Recommended first probing point: the vias or series components on the
  three traces leaving pins 25–27, not the chip pins themselves. Details
  and the fallback order are in section 5.
- First thing to look for in the capture: an early read of register 0x00
  returning 0x4829. That single frame confirms the right wires, the right
  chip variant, and the frame encoding all at once.

## 1. Package and pinout (BK4829 datasheet, DS-BK4829-E01 V1.0)

**Proven**

- Package: **QFN-32, 4 mm × 4 mm** (datasheet features page: "QFN32
  package, 4 x 4 mm"). The service-manual BOM line for the FD6818 agrees:
  "FD6818 QFN-0.5-32" (0.5 mm pitch, 32 pins), per the prior research file.
- Pin description table (datasheet p. 17), the pins that matter here:

  | Pin | Name | Direction | Notes |
  |---|---|---|---|
  | 25 | SCK | Input | Serial (SPI) clock |
  | 26 | SCN | Input | Serial enable (chip select), active low |
  | 27 | SDATA | I/O | Serial data, bidirectional (one wire both ways) |
  | 11 | VCC | Input | Analog power supply, 3.0 V to 3.6 V |
  | 3 | VCC | Input | Second supply pin (from the application schematic, below) |
  | 17 | PAOUT | Output | On-chip PA output (do not probe for the bus capture) |
  | 18 | VRAMP | Output | Programmable PA bias, 0 V to 3.2 V |
  | 15 | LNAIN | Input | Receiver input (do not probe) |
  | 13 / 14 | MICN / MICP | Input | Microphone inputs |
  | 28–32 | GPIO6, GPIO5, GPIO4, GPIO3, GPIO2 | I/O | Chip GPIOs; on the 5RH board GPIO3–GPIO6 switch the TX/RX band filters (see section 2) |
  | 10, 12, 16, 19–24 | NC | — | No connect |

- Crystal pins, from the datasheet's typical application schematic
  (p. 18), whose chip symbol lists the low-numbered pins in order:
  **pin 1 = GPIO1, pin 2 = GPIO0, pin 3 = VCC, pin 4 = XO, pin 5 = XI,
  pin 6 = NC, pin 7 = NC, pin 8 = EARO** (earphone/audio output). The
  26 MHz crystal connects between XI and XO (pins 5 and 4) with a load
  capacitor from each side to ground (datasheet section 2.7). This matches
  Tristen's board: the 26 MHz crystal sits right beside the FD6818B in his
  teardown photos, so pins 4 and 5 are the two pins facing the crystal.
  That gives a physical anchor for counting to pins 25–27 (section 5).
- Pin 9 is not named in the datasheet material retrieved for this guide
  (the pin table's first page was only partly readable through the
  datasheet mirror). It is not a bus pin, a supply pin named anywhere, or
  the crystal; nothing in this guide depends on it.
- Ground: the QFN exposed center pad is the chip's ground in this package
  family, and the board's shield cans and battery negative are ground.
  Treat "exposed pad = ground" as inferred until a meter confirms
  continuity between the pad/shield and battery negative (a 10-second
  check, worth doing once).

**Where sources disagree**

- Frame encoding of the address byte. RadioFoundry's bench measurements of
  the FD6818 family describe: CS low, then an 8-bit address byte with
  **bit 7 = 1 for read, 0 for write**, then 16 data bits MSB first.
  A BK4829 bit-bang write-up (elektroda) describes the Beken convention
  differently: the first byte is **(address << 1) | R/W**, with the R/W bit
  in bit 0 (1 = read). These are not the same wire encoding, and this
  guide does not pick a winner. It does not matter for a passive capture:
  record the raw bytes. The register 0x00 read at boot (section 3) settles
  it on Tristen's own board — the first byte of that frame will be 0x80
  under the first encoding or 0x01 under the second.
- Clock speed. The datasheet rates the 3-wire interface at up to 8 Mbps.
  RadioFoundry measured the stock firmware on an FD6818 board running it
  at about 1 µs per half-period, i.e. roughly 500 kHz. Both can be true:
  the chip allows 8 MHz, the radio uses about 0.5 MHz. Size the analyzer
  for the measured case (section 5).

## 2. What other boards on this platform show

**Reported**

- **Baofeng UV-5RH, FD6818B version "YP07"** (amoxu reverse-engineering
  project, issue 18 — the closest published relative of Tristen's board;
  the 5RH is the color-screen sibling of the 5RM line). That board's MCU
  is an AT32F421 (Artery), and its firmware survey found the RF bus on:
  - **PA2 = SCLK** (clock)
  - **PA3 = SDIO** (the bidirectional data line) — and this line is
    *shared* with the FM broadcast chip's (RDA5807M) I2C data line on
    that board
  - **PC13 = LE** (the latch/enable line, i.e. the SCN function)
  Two practical consequences, if the 5RX board follows the same layout
  habits: (a) the data line may carry traffic for more than one chip, and
  the chip-select line is what tells FD6818B frames apart from the rest;
  (b) the three lines are ordinary MCU GPIOs (bit-banged), so the bus
  only moves when the firmware talks — long quiet stretches are normal.
  The same project mapped the FD6818B's GPIO register (0x33) usage on the
  5RH: GPIO3/GPIO4 switch the TX band path (below/above 300 MHz),
  GPIO5/GPIO6 switch the RX band path. Expect the same scheme on the 5RX;
  the capture will show it.
- **Baofeng UV-5RH Pro** (a different model: AIR32 MCU and a real Beken
  BK4829, not an FD6818B): a custom-firmware project's hardware notes put
  the RF bus on MCU pins PA14/PC15 and call it a "two-wire" bus. Only two
  pins are named and no select line is listed, so the note is incomplete;
  it is recorded here only to show that Baofeng does not use one fixed
  MCU pin assignment across models. Do not use these pin names on the 5RX.
- **Quansheng UV-K1** (the BK4829 reference radio; PY32F071 MCU): no
  published schematic or MCU-pin table for the BK4829 bus was found. The
  K1's documentation is its open firmware (F4HWN and the kern/Farad
  projects), which confirms the same chip and bus style but does not give
  a probing guide. Nothing from the K1 is needed for the capture.
- **Baofeng DM-36 / DM-32UV** (FD6818B with an HR_C7000 baseband chip):
  RadioFoundry's hardware pages document the radio at register level but
  record no test points or probing notes for the bus.

**Inferred**

- Tristen's MCU is the undocumented KDHM8F3K8, so there are no MCU pin
  names to look up for his board, and none are needed: the capture
  connects at the FD6818B end of the three traces, where the pin numbers
  are known (section 1). If a trace is easier to reach near the MCU, that
  is a probing choice, not a different signal.

## 3. Electrical facts for the capture

**Proven (datasheet)**

- Supply: 3.0 V to 3.6 V (features page and pin 11 description: "Analog
  Power supply, 3.0 V to 3.6 V"; the datasheet's summary also lists a
  digital supply in the same range). The bus pins are in this domain.
- The interface is rated to 8 Mbps maximum clock.

**Reported (measured or described by community sources)**

- Idle states: **SCN idles high, SCK idles low** (elektroda's BK4829
  write-up; consistent with RadioFoundry's FD6818 timing notes).
- Data is set while the clock is low and the chip samples it on the
  **rising clock edge**; on reads, the chip drives the data line after
  the address byte and the MCU samples while the clock is high
  (RadioFoundry). A logic analyzer does not care about any of this — it
  records edges — but it is how you will recognize a healthy capture:
  bursts of 24 clock pulses framed by one SCN low pulse.
- Frame shape: SCN low → 8 address bits → 16 data bits, MSB first → SCN
  high. On a read, the data line changes driver halfway: MCU drives the
  address, then releases the line, and the chip drives the 16 data bits.
  On the analyzer this shows as one continuous data trace; the turnaround
  is invisible except that read data lines up with the second 16 clocks.
- Stock-firmware clock rate on an FD6818 board: about 500 kHz
  (1 µs low, 1 µs high, RadioFoundry measured).

**Expected, to be confirmed by the capture**

- Very early in boot, expect a **read of register 0x00** (the chip ID
  register) returning **0x4829**. Every open driver for this chip family
  checks the ID before trusting the bus, and the FD6818B's ID value is
  established (prior research file). Whether the stock KDHM8F3K8 firmware
  performs the same check, and in which address encoding, is exactly what
  the first seconds of the capture will show. If the first read frame's
  data word is 0x4829, the wires, the variant, and the encoding are all
  confirmed in one shot.
- After the ID read, expect a long burst of register writes (the init
  table), then a tune (registers 0x38/0x39), then mostly quiet with
  occasional reads (RSSI, squelch state) while the radio idles.

**Measure first (do these before the analyzer goes on)**

1. Radio on, meter between battery negative (or a shield can) and the
   FD6818B pin 11 (or either side of the decoupling capacitor next to
   it): expect about 3.3 V, must be inside 3.0–3.6 V. This is the number
   the analyzer's threshold and any future piggyback controller must
   match.
2. Continuity, radio off: battery negative to the shield can and to the
   board ground pour. Gives you a known-good ground point for the
   analyzer's ground lead — keep that lead short.
3. Never connect a 5 V-only logic analyzer or probe to these pins. Any
   common USB analyzer (Saleae and the 24 MHz clones) is fine at 3.3 V;
   set the digital threshold to about 1.6 V if the software offers it.

## 4. Finding pins 25, 26, 27 on the actual chip

**Inferred from the proven pinout, to be verified on the board**

- QFN numbering, top view: pin 1 is at the corner with the dot marker,
  and numbers run counterclockwise. For a 32-pin part that puts pins
  1–8 down one side, 9–16 along the next, 17–24 up the third side, and
  **25–32 along the side opposite the crystal side**, with pin 25 at the
  corner end of that side.
- On Tristen's board the crystal is the anchor: pins 4 and 5 (XO, XI)
  face the 26 MHz crystal. Count from there around the chip: the three
  bus pins 25, 26, 27 sit together, three in a row, on the far side —
  SCK (25), SCN (26), SDATA (27) in that order from the corner.
- Sanity checks before capturing, all with the radio off and a meter:
  - Pins 4 and 5 should each show a capacitor to ground and connect to
    the two crystal terminals (continuity to the crystal can pads).
  - Pin 11 (and pin 3) should connect to the decoupling capacitor and,
    with the radio on, sit at the rail measured in section 3.
  - Pins 25–27 should each run toward the MCU side of the board, not
    toward the antenna or the PA. Follow each trace visually under a
    magnifier; on this board family the three lines travel together.
- If the count and the checks disagree, stop and photograph the chip
  area again rather than guessing: a capture on the wrong three pins
  costs an evening and proves nothing.

## 5. Probing plan, ranked by risk to the board

The chip is a 4 mm QFN with 0.5 mm pitch pins on a populated board, and
no test points are documented for this board. Options, safest first:

1. **Vias or series components on the three traces (recommended first
   try).** Follow the traces from pins 25–27 toward the MCU. Any via the
   traces pass through is a free, full-size probe target, and designs in
   this chip family often fit small series resistors on the clock and
   data lines near one end — a resistor body is far easier to touch with
   a probe than a QFN pin. Probe with hand-held fine-tip probes or
   spring-loaded pogo pins held in a helping-hands jig, radio running,
   capture set to trigger on the SCN line's falling edge so the boot
   burst is caught from power-on. Zero solder, zero board modification;
   the only risk is a probe slipping and shorting two adjacent points,
   which careful spacing and one-hand-per-probe discipline avoids.
2. **At the MCU end of the traces.** The KDHM8F3K8 is a QFP-44 with
   0.8 mm pitch pins — much larger targets than the QFN. If the three
   traces can be followed to their MCU pins (continuity check, radio
   off, from the via found in step 1), probing or clipping there is
   mechanically easier. Same signals, same capture.
3. **Directly on the FD6818B pins.** Possible with a USB microscope,
   a steady rest for the hand, and the finest probe tips, but 0.5 mm
   pitch leaves no room for error and a slip can short the rail to a
   neighbor pin. Only if steps 1–2 find no reachable point.
4. **Soldered fly wires (best signal, highest risk, last resort).**
   Three short lengths of fine enamel or 30 AWG wire-wrap wire tacked
   onto the vias from step 1 (not onto the chip pins), plus a ground
   wire, give a hands-free connection that survives a long boot capture
   and later sessions. This is the only option that modifies the board;
   it is also the one that makes every later capture trivial. Decide
   after the first successful hand-held capture shows the bus is worth
   repeated access.

**Analyzer requirements (any unit meeting these is enough)**

- Channels: 4 minimum usable (SCN, SCK, SDATA, and a spare — the spare
  is worth putting on a chip GPIO or the PTT line later; ground is not a
  channel, it is the short ground lead).
- Sample rate: the bus runs at about 500 kHz stock and cannot exceed
  8 MHz. 25 MSa/s or better gives clean edges with margin; the common
  24 MHz USB analyzers are adequate, a 100 MHz unit is comfortable.
- Voltage: 3.3 V logic, threshold near 1.6 V (see section 3).
- Capture setup: start recording *before* powering the radio on, trigger
  on SCN falling, record at least the first 5 seconds of boot, then a
  separate capture while tuning across a band edge (e.g. 146 → 440 MHz)
  and one while pressing PTT into a dummy load, so the init table, the
  tune writes, and the TX band-switch GPIO changes are all on record.

## Sources

- Beken BK4829 datasheet DS-BK4829-E01 V1.0, features and pin
  description (pins 10–32) and typical application schematic (pins 1–8):
  https://www.alldatasheet.com/html-pdf/2171272/BEKEN/BK4829/3053/17/BK4829.html
  and https://www.alldatasheet.net/html-pdf/2171273/BEKEN/BK4829QN32A/3323/18/BK4829QN32A.html
- RadioFoundry, FD6818 bus timing (frame format, measured clock,
  read turnaround): https://radiofoundry.pages.dev/docs/spec/rf-fd6818
- amoxu, UV-5RH reverse engineering issue 18 (YP07/FD6818B board, MCU
  GPIO survey PA2/PA3/PC13, register 0x33 GPIO band switching):
  https://github.com/amoxu/Baofeng-UV-5RM-5RH-RE/issues/18
- UV-5RH Pro radio mod hardware notes (BK4829 on PA14/PC15, different
  model, incomplete): https://github.com/jakegarrett13-afk/UV-5RH-PRO-RADIO-MOD
- Elektroda, bit-banging the BK4829 3-wire interface (idle states,
  alternate address encoding, turnaround handling):
  https://www.elektroda.com/qa,bitbang-spi-bk4829-3wire-c-code.html
- RadioFoundry, DM-36 hardware (FD6818B in a second board family):
  https://radiofoundry.org/docs/spec/hardware-dm36
- Prior program research (chip identity, ID register value, register
  map): `uv-5rx-fd6818b-research.md` in this folder.
