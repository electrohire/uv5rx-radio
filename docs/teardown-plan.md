<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# Baofeng UV-5RX internal-firmware teardown plan

Date: 2026-12-16

Status: exploratory spike, throwaway until the actual board is identified. Nothing has been bought, opened, flashed, or transmitted under this plan. Update 2026-12-16 evening: Tristen already owns one, bought at Micro Center a few months earlier, and will supply its numbers 2026-12-17. Everything that does not need the physical unit was done in round 2, at the end of this file. The only blocker for identification is his radio's numbers.

## The question

Can the Micro Center Baofeng UV-5RX, SKU 957126, shown at $19.99, become a phone-free codec radio by replacing or extending its internal firmware, and can that firmware make it remarkable in energy per intelligible message rather than merely adding text messaging to a cheap handheld?

Recommended route (recommended): identify one exact unit first, prove code execution and recovery, then build in this order: internal data packets, tiny shared-state codec text, energy-aware transport and rendezvous, audio tap only if needed, and limited speech last. Do not start with speech recognition.

Timebox: 2 weekends for identification and code-execution proof, 4 more weekends for packets and tiny text, then a stop-or-continue ruling before audio work. Calendar time can stretch; bench effort is the box.

Kill criteria:

1. The MCU is mask ROM, one-time programmable, unidentifiable, or has no usable debug or bootloader route.
2. Readout or write protection prevents a lawful clean-firmware route. This project does not attack protection.
3. The RF chip is AT1846S class and no practical internal audio path exists, making internal data an audio-DSP project rather than a firmware project.
4. Calibration or factory service data cannot be preserved well enough for clean, lawful emissions.
5. Whole-radio sleep current is so high that rendezvous duty cycling cannot beat stock standby by at least 3 times.
6. Emissions cannot be kept inside authorized amateur segments, bandwidth, spurious limits, and identification rules.

## What is actually known about this radio

### Proven or high confidence

- FCC ID 2AJGM-5RX was granted 2024-02-01 as a Part 15B scanning receiver, notes "Amateur Radio", for 108-136, 136-174, 220-260, 350-390, and 400-520 MHz. It is not a transmitter certification and proves no transmit power or emission quality. Source: https://fccid.io/2AJGM-5RX
- The accessible FCC material found included the grant, attestations, label exhibit, a 182-page Part 15B test report, and test-setup photographs. No readable internal-photo, block-diagram, schematic, or operational-description exhibit was located in the accessible indexed exhibits. That is not proof none was filed; some exhibits may be confidential or poorly indexed. Search trail, 2026-12-16 to 2026-12-17 UTC: fccid.io for 2AJGM-5RX and 2BBGD-5RX, FCC exhibit links exposed there, FCC Insights, fccpdf.com, and targeted searches for UV-5RX, 5RX, M-5R, F8M, and M5E internal photos, operational descriptions, exhibit IDs, and the test-report number. FCC Insights listed 8 FCC documents and 1 grant document but exposed no usable internal-photo exhibit: https://www.fccinsights.com/po-fung-electronic-hk-internatonal-group-company-limited/2AJGM-5RX
  - Test report record: https://fccid.io/2AJGM5RX/Test-Report/Test-Report-7097103
  - Test setup photos, external views only: https://www.fccpdf.com/2AJGM/2AJGM-5RX/7097098.pdf
  - Later change-of-identification record, external photos indexed, not internal: https://fccid.io/2BBGD-5RX
- A secondary review of the filing says F8M, M-5R, and M5E were declared synonyms for 5RX. Treat that as medium-high confidence until the declaration itself is inspected. Source: https://libretechni.ca/post/408020/592131
- CHIRP registers Baofeng 5RX in the WP970I family, inheriting BF-A58S and WP970I structures, with shared UV-S9X3 identification magic. This is protocol evidence only.
  - Driver: https://git.hibbian.org/hibbian/chirp/tree/chirp/drivers/baofeng_wp970i.py?id=a07fb6c62db75414a4a3b04006f52e0efb0c450c
  - Development issue: https://chirpmyradio.com/issues/11046
- CHIRP configuration space is 0x2000 bytes, 8 KiB, normally plus an 8-byte identification response in the raw clone payload. Saved files may be larger because of metadata.
- Main map: 128 channels at 0x0000, DTMF and PTT-ID areas around 0x0B00 and 0x0CAA, settings at 0x0E20, VFO state at 0x0F00, 128 channel names at 0x1000, power-on message at 0x1EE0, 14-byte firmware-version message at 0x1EF0, VHF squelch thresholds at 0x1F60, and UHF squelch thresholds at 0x1F80.
- Opaque upper auxiliary bytes may contain factory or service data, but CHIRP does not prove which bytes are frequency, deviation, power, RSSI, or battery calibration. Preserve the whole image per unit.
- CHIRP tested bands are 108-136, 136-174, 200-260, 350-390, and 400-520 MHz. The FCC grant says 220-260, not 200-260. Driver acceptance does not prove lawful transmit use, RF performance, or the RF chip.

### Likely, not proven

- Airband, wide receive, and frequency copy are consistent with newer BK4819 or FD6818 class radios, but also do not identify the chip.
- The 128-channel WP970I-style configuration suggests this is not simply a 999-channel UV-5RM in another case.
- A discrete configuration EEPROM is plausible. MCU-internal flash or emulated EEPROM is also plausible.

### Unknown

Exact MCU, architecture, program flash, SRAM, RF transceiver, broadcast-FM part, EEPROM or SPI flash, LCD controller, audio amplifier, debug pads, bootloader, readout protection, regulator quiescent current, whole-radio sleep current, real transmit power by band, and whether microphone or receive audio reaches an MCU ADC.

No sibling chip below is this radio's chip until a photograph and electrical check prove it.

## Reference projects and RF data capability

### If BK4819 or FD6818 class

This is the good branch. BK4819 has a built-in FSK data modem. The V3 application note lists FSK 1.2K and 2.4K, FFSK1200/1800, FFSK1200/2400, preamble, sync word, optional CRC, and FIFOs. Community handheld practice is 1200-baud class, short fixed frames, often 72 bytes. Plan on 1200 baud gross first; treat 2400 as a bench question. The application-note extracts do not cleanly agree on maximum data length, so long frames must not be assumed.

Sources:
- https://github.com/ludwich66/Quansheng_UV-K5_Wiki/files/12504882/BK4819.V3.Application.Note.20210428_Chinese.pdf
- https://alfaexploit.com/files/BK4819.pdf
- https://github.com/DualTachyon/uv-k5-firmware
- https://github.com/egzumer/uv-k5-firmware-custom

FD6818 appears highly BK4819-register-similar in sibling work. FD6818B is BK4829 class and is not FD6818-register-compatible. Chip ID and registers must be validated on the actual unit before driver code is trusted.

### If AT1846S class

This is the hard branch. The datasheet lists CTCSS, DCS, DTMF, single and dual tones, VOX, squelch, RSSI, and analog voice pins. No packet modem, FIFO, sync engine, or CRC engine was found. Internal data would need MCU audio synthesis and sampling, filtering, deviation calibration, and probably board changes. DTMF is signaling, not a useful codec modem.

Sources:
- https://file.elecfans.com/web1/M00/E4/B5/pIYBAGBIcWGAfo0qAAf9v-_4Cfg792.pdf
- https://raw.githubusercontent.com/open-ham/OpenGD77/b843c1f050ebcfdb7aea7fad9182af13bc5ef3e6/docs/data_sheets/AT1846S/AT1846S-Datasheet-0.3.pdf

### Firmware references and licenses

- amoxu UV-5RM/5RH reverse engineering, BSD 3-Clause for project material, with collected factory binaries not assumed covered: http://github.com/amoxu/Baofeng-UV-5RM-5RH-RE
- sophiel-meow bf-5rh-firmware-open, GPL-3.0, experimental Rust firmware for a sibling AT32F421 board: https://github.com/sophiel-meow/bf-5rh-firmware-open
- DualTachyon and egzumer UV-K5 firmware, Apache-2.0: https://github.com/DualTachyon/uv-k5-firmware and https://github.com/egzumer/uv-k5-firmware-custom
- Vendor chip documents are not openly licensed. Use them as references, do not republish them as project text.

The documented UV-5RM sibling has a 120 MHz Cortex-M4 class MCU, 64 KiB flash, 16 KiB SRAM, and 2 MB external flash. That is a budgeting warning, not a UV-5RX specification.

## Making it truly novel

### What is not novel

| Prior art | Already covered |
|---|---|
| Meshtastic and LoRa | Infrastructure-free text mesh, rate and range tradeoffs. https://meshtastic.org/docs/overview/radio-settings/ |
| Codec2, FreeDV, RADE | Open speech at 450-3,200 bit/s, coded digital voice, neural radio autoencoding. https://en.wikipedia.org/wiki/Codec_2 and https://arxiv.org/html/2505.06671v1 |
| DMR and D-STAR | Handheld parametric digital voice around 2,400-2,450 bit/s plus FEC. https://www.n6jet.com/vocoder-families.html |
| UV-K5 messenger | Internal BK4819 FSK text, acknowledgements, relay in related work. https://www.rfsplatter.com/radios/uv-k5/guide/messaging |
| Packet and APRS | AX.25, digipeaters, duplicate suppression, store and forward. https://en.wikipedia.org/wiki/Automatic_Packet_Reporting_System |
| Pagers | POCSAG slotting and sleeping through most batches. https://patrick.lidstone.net/wiki/protocols/pocsag/ |
| Semantic communication | Shared knowledge, residuals, context-encoded speech research. https://ar5iv.labs.arxiv.org/html/2311.02884 and https://arxiv.org/html/2512.00451 |
| Energy adaptation | Joint rate, coding, power, and sleep adaptation. https://research.ijcaonline.org/volume85/number19/pxc3893492.pdf |
| Duty-cycled rendezvous | Scheduled receive windows and wake-up preambles. https://www.semtech.com/design-support/faq |
| Delay-tolerant voice | Asynchronous store-carry-forward voice messages. http://www.netlab.tkk.fi/u/jo/papers/2011-comsnets-dttalkie.pdf |
| Fountain and cooperative coding | Recover from any sufficient symbol set, exchange coded packets. https://en.wikipedia.org/wiki/Raptor_code and https://arxiv.org/pdf/1305.1415 |
| Weak-signal modes | Time, synchronization, and coding traded for sensitivity. https://open-exam-prep.com/study-guides/au-amateur-radio-advanced-theory/modulation-and-demodulation/digital-modulation-modes |

"Semantic predictive voice radio", "custom Baofeng firmware", "text over FSK", "mesh", and "duty cycling" are not defensible novelty claims by themselves.

### Candidate novel combination

Candidate only, pending patent, literature, and code search against a written codec specification:

A phone-free internal-firmware handheld where both radios maintain an evolving, explicitly synchronized shared state, including conversation history, speakers, dictionary, and predictor version; detect and repair divergence; transmit only semantic and prosodic residuals; price every bit in joules; and let one optimizer choose codec rate, FEC, transmit power, band, batching, rendezvous, relay, and fountain-symbol count for the measured link and remaining battery.

The defensible claim, if earned, would be narrower and stronger: a shared-state synchronization and repair protocol, measured under this radio's MCU, memory, audio, FSK, battery, and regulatory constraints, beating Codec2, UV-K5 messenger, and Meshtastic baselines in intelligibility per joule and delivery probability.

Design features that make it remarkable rather than decorative:

1. **Joules per meaning.** Firmware displays and logs joules per message, joules per correctly recovered word, and predicted days remaining. Every preamble, ACK, retry, LCD second, and receiver sniff is charged.
2. **Shared-state residuals.** Common phrases, names, places, and conversation context cost almost nothing. Divergence hashes and repair frames prevent silent semantic drift.
3. **Energy-aware transport.** Strong link: short burst, low power, light FEC. Weak link: lower rate, stronger FEC, fountain symbols, relay, or wait for a better rendezvous. Urgent traffic can spend energy; routine traffic batches.
4. **Predictive rendezvous.** Radios learn when peers usually appear, keep synchronized wake windows, and widen windows only as clock uncertainty grows.
5. **Delay-tolerant voice mail.** A message is complete when enough fountain symbols arrive from any peer or relay, not when one perfect packet survives.
6. **Cooperative reception.** Several radios that heard different symbols can pool them locally. This is useful at a campsite, vehicle convoy, or repeater-free event.
7. **Weak-signal slow mode.** Minutes-long, heavily coded semantic messages when voice FM is useless. This needs a modem path beyond assuming the BK4819 FSK engine can do it.
8. **Graceful degradation.** Full speech, terse speech, text, canned status, and emergency beacon are one codec ladder selected by link and battery, not separate applications.

## Power and battery

### Source figures, clearly bounded

UV-5R class manual figures, not this unit: 7.4 V, 1800 mAh label, standby at or below 75 mA, reception 380 mA, transmission at or below 1.4 A. BTECH warns an original BL-5 was 1500 mAh with an 1800 mAh label, so usable capacity must be measured.

- https://manuals.plus/m/56989032cf394b8985b1b09365e0adca8c7174606d944814986f43efe01fcefd
- https://baofengtech.com/product/uv-5r/

BK4819 chip only, typical at 3.3 V: 42 mA RX, 34 mA TX, 200 microamp power-down. TX excludes the external power amplifier. Source: https://alfaexploit.com/files/BK4819.pdf

Example AT32F421 MCU only: about 5.44-7.62 mA run at 48 MHz depending on peripherals, 200-450 microamp deepsleep, and about 3.6-5.1 microamp standby. The radio MCU is unknown. Source: https://willas.com.vn/site-data/wp-content/uploads/2026/08/DS_AT32F421_V2.03_EN.pdf

Unknowns that decide the result: regulator quiescent current, LCD and backlight, audio amplifier, pull-ups, flash or EEPROM sleep, RF switch leakage, battery gauge, clock sources, and whether firmware can power-gate each block.

### Transmit energy estimates

Assumptions beside the numbers: 7.4 V, high-power current 1.4 A, therefore 10.36 W; payload charged with 25 percent framing and acknowledgement overhead, then rate 1/2 FEC; plus 0.5 second preamble, turnaround, and tail. These are labeled estimates, not measurements. Receiver, encoding, LCD, and retries are extra.

| Traffic | Airtime at 1200 baud | TX energy |
|---|---:|---:|
| Analog, 10 seconds | 10.0 seconds | 104 joules |
| The Axiovex codec device record, 208 bit/s, 10 seconds | 4.8 seconds | 50 joules |
| The Axiovex codec host construction, 18.8 bit/s, 10 seconds | 0.9 seconds | 9 joules |
| Analog, 60 seconds | 60.0 seconds | 622 joules |
| The Axiovex codec device record, 208 bit/s, 60 seconds | 26.5 seconds | 275 joules |
| The Axiovex codec host construction, 18.8 bit/s, 60 seconds | 2.9 seconds | 30 joules |

The 208 bit/s figure is the recorded on-air device class. The 18.8 bit/s figure is a host construction, not on air and not internal-radio proof. At 2400 baud, if validated, the 60-second estimates fall to about 140 joules and 17 joules. If adaptive power can run a strong link at an illustrative 0.5 A, multiply high-power energy by about 0.36. That current is an assumption to measure, not a radio specification.

Lesson: at 208 bit/s, the Axiovex codec saves roughly 2 times transmit energy after heavy FEC. At 18.8 bit/s, batching matters more than codec bits because preamble and turnaround dominate short messages. The optimizer should therefore batch routine traffic and avoid per-chunk acknowledgements.

### Standby estimates

Assumptions: 1,200-1,440 mAh usable, receiver sniff state 75 mA, whole-radio sleep shown separately. A 2.5 percent duty cycle is 50 milliseconds every 2 seconds. Clock error, RF startup, false wakes, and message traffic are extra.

| Whole-radio sleep | 0.4 percent sniff | 1 percent sniff | 2.5 percent sniff | 5 percent sniff |
|---:|---:|---:|---:|---:|
| 1 mA | 39-46 days | 29-35 days | 18-21 days | 11-13 days |
| 3 mA | 15-18 days | 13-16 days | 10-13 days | 8-9 days |
| 5 mA | 9-11 days | 9-11 days | 7-9 days | 6-7 days |
| 10 mA | 5-6 days | 5-6 days | 4-5 days | 4-5 days |

Stock class standby at 75 mA is about 16-19 hours on the same usable capacity. Firmware can plausibly turn a day radio into a week radio, but only if board sleep current cooperates. A month claim requires near 1 mA whole-radio sleep and disciplined rendezvous.

Firmware power work:

- Gate RF chip, audio amplifier, LCD, backlight, flash, and unused clocks by state.
- Run the MCU at the lowest clock that meets each deadline; burst compute, then sleep.
- Use RSSI and error counts in ACKs to select the lowest reliable transmit power, with hysteresis.
- Replace long preambles with synchronized windows where clock quality allows.
- Sniff for energy or sync first, fully wake only on a plausible frame.
- Batch routine messages, compress ACKs, use fountain symbols instead of repeated whole packets.
- Keep the display off by default, use short haptic or audio cues only if hardware exists, and charge user interface energy in the log.
- Protect the battery: low-voltage cutoff, transmit inhibit at unsafe voltage, and no deep-discharge heroics.

### Measurements that replace estimates

Measure current and voltage together for off, sleep, rendezvous sniff, squelched RX, RX audio at fixed volume, LCD and backlight states, encoding, FSK TX at every power and band, analog TX, charging, and false wake. Record startup time and charge per state, not only average current.

A Nordic PPK2 is useful on a 3.3 V rail, but its 0.8-5.0 V and 1 A limits make it unsuitable for direct 7.4 V, up to 1.4 A battery measurement. Use a calibrated shunt and differential measurement, or a battery analyzer rated for the pack, for whole-radio work. Source: https://docs.nordicsemi.com/r/bundle/ug_ppk2/page/ug/ppk/ppk_user_guide_intro.html

## Memory and compute reality

Recorded codec scale: T-Deck application about 2.8 MB, on-air device rate about 208 bit/s, host construction about 18.8 bit/s and later host work about 15.5 bit/s, neither host figure on air. A 64 KiB flash and 16 KiB SRAM sibling cannot run that application, its recognizer, or its full synthesis stack.

Tiny internal target, to be resized after identification:

| Block | Flash target | SRAM target |
|---|---:|---:|
| Boot, drivers, LCD, keypad, RF | 24-36 KiB | 4-6 KiB |
| FSK, FEC, framing, ACK, fountain | 8-14 KiB | 3-5 KiB |
| Dictionary, predictor, shared-state repair | External flash preferred | 2-4 KiB |
| User interface and energy optimizer | 6-10 KiB | 1-2 KiB |
| Limited speech experiment | Only after measurement | Streaming only |

If there is no external flash, dictionary size becomes the project. If there is 2 MB external flash, a serious dictionary, phrase model, message store, and compact synthesis data become plausible.

## Audio path

Sibling evidence shows microphone level for VOX may reach an MCU ADC. That does not prove linear voice bandwidth, correct bias, or vocoder quality. No source retrieved documented receive audio reaching the MCU ADC in the Baofeng or Quansheng siblings.

Smallest internal change, only after board identification and oscilloscope measurement: high-impedance, AC-coupled, attenuated, clamped, mid-supply-biased tap with anti-alias filtering into a verified spare ADC pin. Microphone and receive taps are separate questions. Speaker output may use verified PWM, DAC, or tone hardware. If no pin is truly spare, a small internal ADC or codec on an existing bus is cleaner than stealing battery or VOX sensing.

For BK4819 class, no audio tap is needed for packets or text. For speech, the tap is necessary unless the actual board proves a linear MCU audio path. No energized test beyond this written plan.

## What it would take

### Firmware alone, if BK4819 class and code execution works

Minimal radio, FSK packets, tiny text, shared dictionary, divergence repair, FEC, fountain symbols, store and forward, rendezvous duty cycling, adaptive power if RF registers and PA control allow it, energy accounting, and canned or keypad-entered semantic messages.

### Needs the audio tap

Real microphone capture, receive-audio experiments, limited-vocabulary recognition, phoneme or formant analysis, local synthesized speech if speaker drive is proven, and any AT1846S audio modem.

### Needs an MCU swap or may be out of reach on stock silicon

General open-vocabulary speech recognition, large neural predictor, high-quality neural synthesis, large SRAM models, and simultaneous complex DSP plus user interface. An MCU swap is only a topic after pinout, voltage, package, clock, and board routing are known.

Hardest item, plainly: general speech recognition inside the stock radio. The second hardest is preserving RF calibration while replacing firmware. Packet radio is easy by comparison.

## Buy list

Prices were from sources reviewed 2026-12-16, not live checkout checks. Buy in stages.

| Item | Price shown | Why |
|---|---:|---|
| 3 Baofeng UV-5RX, Micro Center SKU 957126 | $19.99 each, $59.97 | Stock reference, teardown unit, sacrificial firmware unit |
| BTECH PC03 FTDI Kenwood K1 cable | $22.49 | CHIRP image and serial work, after confirming K1 jack. https://baofengtech.com/product/pc03/ |
| Raspberry Pi Debug Probe (recommended first probe) | $11.99 | SWD and UART without assuming STM32. https://www.microcenter.com/product/663804/raspberry-pi-debug-probe |
| CY7C68013A 8-channel logic analyzer, if none owned | $13.99 | UART, I2C, SPI observation. https://www.newegg.com/p/285-00BD-00028 |
| 10 W, 50 ohm SMA dummy load | 7 euros shown | Order only after connector gender, output, and duty are verified. https://centronrf.com/product/sma-10w-6ghz/ |
| STLINK-V3MINIE | $25.51 | Defer unless MCU is STM32. https://estore.st.com/en/stlink-v3minie-cpn.html |
| CH341A and SOIC8 clip kit | $25.89 | Defer until memory part, package, and voltage are known. https://www.newegg.com/p/36F-01EV-00002 |
| 10 W, 40 dB SMA attenuator | $20.25 shown, older price check | Optional for analyzer or SDR, after every connector is verified. https://vswizard.com/industry-construction/becen-40db-10w-sma-attenuator |

Priced initial US-dollar subtotal: $108.44 for 3 radios, cable, debug probe, and logic analyzer. Dummy load, adapters, tax, shipping, and deferred tools are not in that subtotal.

Recommended probe option (recommended): Raspberry Pi Debug Probe first, because the MCU is unknown. ST-Link only after an STM32 is proven. Skip J-Link EDU for now.

## Phase gates

### Phase 0, identification

Photograph labels, firmware screen, both PCB sides, chip markings, LCD, connectors, test pads, and battery. Save a CHIRP image per unit before opening. Measure connector type, supply rails, and stock currents.

Acceptance: MCU, RF chip, memory, LCD, debug or bootloader candidate, and audio routing are named from markings and measurements, or the unknowns are explicit enough to stop.

### Phase 1, code execution and recovery

Use documented SWD, JTAG, or stock bootloader routes only. Preserve configuration and calibration images. Prove a harmless test program, reset behavior, and recovery path before erasing anything important.

Acceptance: repeatable code execution on the sacrificial unit, recovery demonstrated or brick risk accepted in writing, no protection attack.

### Phase 2, minimal firmware

Boot, LCD, keypad, battery reading, RF receive, squelch, RSSI, and lawful low-power transmit into a dummy load.

Acceptance: frequency, deviation or FSK spectrum, spurious check, current by state, and calibration preservation recorded.

### Phase 3, packets

Short fixed frames, sync, CRC, sequence, ACK, retry, station identification, and energy log. Cabled or dummy-load bench first.

Acceptance: 1,000 frames each way with packet error rate, airtime, current, and joules per delivered byte reported.

### Phase 4, tiny codec text

Shared dictionary, predictor, divergence hash, repair, FEC, batching, fountain symbols, store and forward.

Acceptance: same message set compared with plain text, compressed text, and UV-K5 style frames for bytes, joules, latency, and recovery after induced loss and state divergence.

### Phase 5, energy firmware

Rendezvous, sniff, adaptive power, clock scaling, display and audio gating, battery model.

Acceptance: 72-hour measured duty-cycle run, false-wake count, delivery latency, and projected life from measured charge, not manual current.

### Phase 6, audio tap

Measure microphone and receive nodes, add the smallest protected tap, capture and play test audio.

Acceptance: bandwidth, noise, clipping, sample rate, CPU load, and current recorded. No speech claim yet.

### Phase 7, limited speech

Start with speaker-dependent commands or a small vocabulary, then phoneme or formant residuals only if memory and CPU allow.

Acceptance: blind intelligibility test, word error, joules per correctly recovered word, and comparison with Codec2 and text entry.

## Spectrum, safety, and legal limits

Recommended band (recommended): 223.52-223.64 MHz digital and packet segment, subject to local band plan and actual radio performance. Alternatives are 2 meter packet and experimental segments. Data is authorized on 144.1-148 MHz, 222-225 MHz, and 70 cm under the applicable standards. Avoid 420-430 MHz near Detroit because of land-mobile sharing. Do not use 219-220 MHz for this project; it is restricted fixed point-to-point forwarding with notification.

Sources:
- https://www.govinfo.gov/content/pkg/CFR-2025-title47-vol5/xhtml/CFR-2025-title47-vol5-sec97-307.html
- https://www.govinfo.gov/content/pkg/CFR-2025-title47-vol5/xhtml/CFR-2025-title47-vol5-sec97-309.html
- https://www.qsl.net/n5bsd/band_plan.htm
- https://www.ecfr.gov/api/renderer/v1/content/enhanced/2023-01-05/title-47?chapter=I&subchapter=D&part=97

Rules for the build:

- Licensed control operators, station identification, local coordination, minimum necessary power and bandwidth.
- Plaintext, publicly documented amateur mode. The codec's current AES-CCM encrypted envelope does not go on amateur bands.
- Firmware transmit locks to authorized amateur segments for the operator and region. No cellular, public-safety, GMRS, FRS, airband, or other out-of-band transmit work.
- Dummy-load or cabled attenuated bench first. No antenna transmit until frequency, spectrum, spurious, and power are checked.
- Battery work with eye protection, no puncture, no unprotected charging, and a current-limited supply for board work.
- The FCC scanning-receiver grant does not certify the transmitter. The licensee is responsible for the emission.

## Headline demo target

Target to test, not a promise:

**10 days of rendezvous standby, then a 60-second intelligible semantic message delivered for under 40 joules of transmit energy on a strong local link, with state divergence repaired automatically and every joule logged.**

Stretch target: 14 days standby and the same message under 25 joules, if whole-radio sleep is near 3 mA or lower and 2400 baud or adaptive low power validates.

That demo would be remarkable because the comparison is not another cheap handheld's feature list. It is days of availability and joules per correctly recovered meaning.

## As-built record required

For each unit: serial or local ID, label and firmware photographs, CHIRP image hash, PCB photographs, chip markings, board revision, wiring changes, component values, firmware commit and binary hash, calibration preservation method, current by state, RF measurements, test setup, frequencies, power, packet logs, battery capacity test, failures, and recovery state. No result is claimed from a sibling radio.

## Bottom line

The FCC and CHIRP evidence does not identify the chips. That is the first gate, not a detail. If the board is BK4819 or FD6818 class with a programmable MCU, internal codec text, energy-aware transport, and week-class standby are credible hobby targets. General internal speech recognition is not credible on stock silicon until the actual MCU and memory prove otherwise.

## Round 2, 2026-12-16 evening: everything that does not need the unit

Evidence and code live under the program hidden files, uv-5rx-teardown: identification-round2.md, protocol/, reference-firmware-map.md, power-measurement-protocol.md, core/, prior-art-round2.md, value-analysis.md with value_calculations.py.

### Identification, new

- No firmware file, updater, teardown, internal photo, replacement board, or chip identification was found for the current 5RX, M-5R, F8M, or M5E. The negative trail is recorded; unindexed material may still exist.
- Name reuse is now proven: a 2020 filing lists UV-5RX as identical to the UV-5R Pro family under FCC ID 2AJGM-UV5RPRO. Old UV-5RX material may be the classic radio. The printed FCC ID on Tristen's unit is the first gate.
- At least 2 current variants exist: the 2024 2-power 5RX CHIRP was built on, and a 2025 3-power M-5R, firmware ID 5RM8NRF FCC-V03, CHIRP issue 12211 still open. Menu power choices are a first-order fingerprint. Matching rule for any further units: same FCC ID, same power choices, same firmware string. Never model name alone.
- A real 2024 5RX protocol log exists: 9600 8N1, identification response, firmware string HN5RV011, dropped-byte behavior. That string lives in the configuration image and may be copied, so it proves neither classic MCU nor one-time-programmable silicon.
- RF outlook slightly improved, MCU unchanged: plain AT1846S has no AM airband and a separate 320-400 MHz variant. If 108-136 AM and 350-390 truly receive, BK4819 or FD6818 class fits better. Not proven.
- First cable step is read-only, untouched image preserved. A sibling CHIRP issue shows auxiliary-block corruption on upload.

Phase 0 gains: name-reuse check, power-choice fingerprint, matching rule above, read-only first capture.

### Protocol, ready to run

Extracted from CHIRP source: 9600 baud, UV-S9X3 magic handshake, 8 identification bytes, 0x40-byte block reads over the full 0x0000-0x2000 after auxiliary pre-reads, dropped-byte tail handling, firmware message at 0x1EF0. A standard-library Python read-only dump script exists with a send allowlist; no upload path exists in the code. 7 mock tests pass. The mock proves script sequencing and refusal logic, nothing about a real radio. Cable: purpose-built Kenwood K1 programming cable after confirming the jack, BTECH PC03 FTDI recommended, Prolific proven by the CHIRP reporter. No unmeasured TTL improvisation.

### Reference map and decision tree

BK4819 FSK registers, FIFO limits, and practice are mapped: 1200 baud, fixed 72-byte frames, 7-byte preamble, 4-byte sync is what open firmware actually does; receive FIFO is only 8 words, 107 milliseconds at 1200 bit/s, the real firmware deadline. Hardware CRC polynomial is undocumented, so software CRC regardless. 2400 baud is a bench question, not a plan.

The decision tree covers AT32F421 or SYN2A, DP32G030, PY32, GD32 and KD32 rebrands, STM32, EM78 one-time programmable, unknown or mask ROM; BK4819, FD6818, FD6818B, AT1846S, unmarked; and memory variants. Each row has the exact next step, tool, software, and kill check. Most likely bad outcome, named: protected flash, no stock bootloader, no recovery, which is a clean kill under criterion 2. This project does not attack protection.

### Hardware-agnostic core, built and tested

Portable C99, no malloc, no floating point, plaintext only: framing with station ID and CRC-16, Hamming(12,8) FEC, shared-state seam with divergence detection and repair, cumulative ACK plus selective retransmit bitmap, integer-millijoule energy optimizer, rendezvous drift math, store-and-forward queue, single XOR parity fragments labelled not a fountain. Real codec predictor internals were not invented; the seam is marked.

Actual test result: 77 checks, 0 failures, clean under address and undefined-behavior sanitizers. Host x86-64 -Os object 8,670 bytes; no ARM compiler present, so no Cortex-M4 size is claimed. Named SRAM structs 1,500 bytes plus buffers.

Compressed-text smoke result, honest: the tiny core wins only conversational messages with warm state, and loses every unrelated message, worse than plain text. Fixed overhead eats short messages. State repair costs 298 bytes on air, over 4 times a warm short message. Six messages is a smoke set, not a corpus. A shipped codec needs a plain or general fallback, deliberately absent here so dictionary numbers stay visible.

### Value gate, hard

Answer to the owner's question: no measurable value as-is on this device. Conditional value only if host-class rates run in the radio and pass a compressed-text gate. The certain value is sleep and rendezvous, not codec bits.

Arithmetic: plain speech text about 103 bit/s at 150 words per minute, zlib about 60, zlib plus shared dictionary about 46. The recorded device codec rate, 208 bit/s, is about 2 times plain text. Host 18.8 and 15.5 bit/s are not on air. Strong-link 60-second message, all overhead charged: analog 622 joules, zlib text 54, the Axiovex codec at 208 about 176, the Axiovex codec at 18.8 about 22 if real in the radio. Standby dwarfs codec savings: the whole zlib-to-18.8 saving on a medium message is about 1 minute of stock standby. Without general ASR on stock silicon, input is keypad or canned, so the codec competes with compressed text, not voice.

Meaningful regimes: weak or fringe links with savings spent on FEC, shared channel, mesh and store-and-forward, emergency only combined with sleep and templates, power-capped and high-volume routine traffic. Not meaningful: normal local voice, short free-form messages, anything at 208 bit/s, anything importing host rates.

Pass/fail gate against the best of zlib, zlib plus shared dictionary, and static dictionary, same memory and framing, at least 200 held-out messages and 20,000 words, all overhead, identification, ACK, FEC, retries, and state repair charged:

1. Total on-air cost at or below 60 percent of baseline for medium and long, 80 percent for short.
2. No category above 100 percent of baseline, hard names and numbers included.
3. Exact text recovery, or blind word-error for speech. Silent drift is an automatic fail.
4. Fits and runs in the identified radio's real flash and RAM, repair demonstrated.
5. Weak-link increment bench-shown at equal airtime, or the range claim is dropped.

Fail means ship compressed text plus templates and stop codec work on the device. Design choices that give it a chance: overhead discipline, synchronized short preambles, cumulative ACK, conversation cache and predictor, domain dictionaries and templates with cheap escapes, batching, adaptive spend between burst and FEC, sleep before bits.

### Prior art, round 2

Candidate stays candidate, and the broad conceptual version is weaker. No single source disclosed the full combination on a phone-free internal-firmware handheld, but every element and several sub-combinations are covered, so obvious-combination risk is high. Nearest neighbours: CoSMA DAI semantic mismatch and repair with energy accounting; CN121328567B shared knowledge graph with only increments transmitted; STCTS context text plus prosody at about 80 bit/s claimed. KChat is the closest hardware neighbour. Remaining space is a specific bounded, fail-closed protocol plus measured whole-radio joules under named stock-handheld constraints. Measurement alone would not earn legal novelty.

### Power measurement protocol

Written and ready: switchable Kelvin shunts, states off through low battery, dummy-load-only transmit, CSV constants table, capacity test. Kill thresholds quantified. At 1,200 mAh usable and 2.5 percent sniff, 10 days needs whole-radio sleep at or below about 3.2 mA, and about 2.2 mA with an 80 percent standby reserve. Sleep alone above the 7-day ceiling, rendezvous under 3 times stock standby, or capacity under 900 mAh kills the week-class target.
