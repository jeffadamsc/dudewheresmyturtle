# Turtle tracker prototypes

## Current trial with Bluetooth LE Long Range

Start with the [off-the-shelf parts list](off-the-shelf.md) and [two-board DigiKey CSV](digikey-radio-trial.csv) for the **$21.28** radio trial. The tag is a XIAO nRF52840. The ESP32-S3 reader uses its 2.4 GHz antenna. Keep the SX1262 off for this trial.

When the boards arrive, weigh the tag, verify coded discovery and test the [wooded wetland search and download procedure](ble-in-wetlands.md). Open the [search timing demo](../output/ble-search.html) locally to see when the handheld could beep before a download succeeds.

## Earlier 915 MHz LoRa trial

This alternative uses the same reader and a different tag. The kit prices, order files and radio timings below apply only to LoRa.

**One tag, one reader, one US DigiKey order.** The first decision is whether a researcher can walk up to a wetland, hear a low-mounted tag, wake it and leave with a verified season of positions. Test that before spending money on custom electronics or waterproof tooling.

**No search appointments.** Use [Find on demand](finding-turtles.md) throughout the study and after GPS shuts down. The tag briefly checks for calls about every 15 seconds and also beacons independently every five minutes. Try three-second homing pings on request with signal strength controlling the phone or laptop volume. GPS runs for six weeks.

**Plan for permanent tag loss.** The [wireless retrieval requirements and estimates](retrieval.md) target another 90 days of access after a 120-day study. Stop GPS at the configured end or the battery reserve threshold, whichever comes first. The two kits below can simulate both triggers. No extra purchase is needed to test the logic.

### LoRa kit options

US catalog prices checked December 27, 2026. Both parts appeared in DigiKey's indexed stock listings. Availability and tariffs need a cart check.

| Qty | DigiKey part and order link | What it supplies | USD |
|---:|---|---|---:|
| 1 | [1597-114993653-ND](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/114993653/26834466) · Seeed Wio Tracker L1 Lite | Tag with nRF52840, L76K satellite receiver, SX1262 radio, GPS antenna, LoRa antenna and RF cable | $28.90 |
| 1 | [1597-102010611-ND](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/102010611/25835813) · Seeed XIAO ESP32S3 + Wio-SX1262 kit | Reader with ESP32-S3, SX1262 radio, flexible LoRa antenna and Wi-Fi antenna | $10.90 |
| | **Parts** | | **$39.80** |
| | [USPS Ground Advantage](https://www.digikey.com/en/help-support/delivery-information/delivery-time-and-cost) | Assuming one eligible domestic shipment | $4.99 |
| | **Estimated order** | **Before tax and any tariffs** | **$44.79** |

Upload [digikey-order.csv](digikey-order.csv) to [DigiKey My Lists](https://www.digikey.com/en/mylists) or use the two links. Check one of each, ships from DigiKey, both available to ship together, no backorder or separate Marketplace freight. The CSV contains no extras. Check pricing again before ordering.

**Reuse** two USB-C data cables, a laptop, a 5 V USB power bank that stays on at low load, a phone if desired, tape, a dry plastic food container and a sealed water-filled jug. The jug simulates a wet body under the tag. The container is a splash guard for dry-land tests. Keep the boards out of water. A scale reading to 0.1 g or better helps with the separate inert mock-up. No soldering or separate programmer is expected for the two stock kits.

**Only if needed, in the same order**

- For USB-A hosts add [EDATEC 4555-ED-CAB-USBC-ND](https://www.digikey.com/en/products/detail/edatec/ED-CAB-USBC/26866028) at $2 each. For USB-C hosts use [Amphenol 609-10165794-Z0100YBLF-ND](https://www.digikey.com/en/products/detail/amphenol-cs-fci/10165794-Z0100YBLF/22527932) at $4.67 each. Match each cable to the computer or power bank.
- If the reader will see repeated field use, **replace** the $10.90 reader with [1597-113110064-ND](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/113110064/26553901) at $17.90. [Seeed includes a printed case and 2 dBi SMA antenna](https://www.seeedstudio.com/XIAO-ESP32S3-for-Meshtastic-LoRa-with-3D-Printed-Enclosure-p-6314.html). The revised estimate is **$51.79** with the same shipping assumption. Use [the alternate two-kit order CSV](digikey-cased-reader.csv) in place of the standard file. Upload only one list. This case has no assumed waterproof rating. Both reader antennas are omnidirectional.

### Why these parts?

[Seeed’s L1 Lite packing list](https://www.seeedstudio.com/Wio-Tracker-L1-Lite-p-6455.html) and [ESP32 kit packing list](https://www.seeedstudio.com/Wio-SX1262-with-XIAO-ESP32S3-p-5982.html) cover all three required antennas. Both use SX1262 radios supporting the US 915 MHz band. A pair of ESP32 kits and a [separate L76K](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/109100021/22469664) would total $37.98 and may [require soldering headers](https://wiki.seeedstudio.com/xiao_esp32s3_%26_wio_SX1262_kit_for_meshtastic/). Spending $1.82 more gets an integrated tag with a low-power controller.

The [L1 Lite](https://wiki.seeedstudio.com/wio_tracker_l1_node/) and reader have no screen. Start with a USB serial display on the laptop. For a handheld trial, let the ESP32 serve a local page to an existing phone over Wi-Fi. Keep a laptop on the tag side or borrow a second power bank for a completely untethered walk. No cell service, dedicated base station or cloud account is needed.

## Build and test in this order

These are proposed engineering thresholds. Use synthetic data and non-sensitive test sites. Copy the trial templates into `field-data/` at the repository root before recording results. No animal deployment is part of this prototype.

### 1. Check the kit before writing firmware

Attach each antenna to its labeled connector **before powering up**. Assemble the reader using [Seeed’s board guide](https://wiki.seeedstudio.com/wio_sx1262_with_xiao_esp32s3_kit/). Confirm both enumerate over USB, record their revisions and keep the recovery guides for the [L1 Lite](https://wiki.seeedstudio.com/get_started_with_meshtastic_wio_tracker_l1/) and [XIAO](https://wiki.seeedstudio.com/xiao_esp32s3_%26_wio_SX1262_kit_for_meshtastic/). Use factory firmware to check basic communication and GPS outdoors. Use a private test channel, disable position broadcasts and use a supported US radio configuration. Review the [radio and antenna constraints](../README.md#find-wake-and-download-with-one-reader) before outdoor transmissions.

**Pass** when the tag obtains a valid position and both units exchange a test message in each direction. Check that the power bank keeps the tag running for an hour with long idle periods.

### 2. Prove the radio and download first

The preinstalled mesh software is useful for checkout. The on-demand protocol below requires custom firmware. Use direct point-to-point LoRa with matching channel, modulation and packet settings on both ends. [RadioLib’s SX126x interrupt example](https://github.com/jgromes/RadioLib/blob/master/examples/SX126x/SX126x_Receive_Interrupt/SX126x_Receive_Interrupt.ino) is a starting point. Use board-specific radio pins and oscillator settings.

1. Start with three-second beacons on the bench. The reader displays tag identifier, age, RSSI and SNR and beeps on fresh packets. Verify the reader can reply automatically after a beacon. Start with a 250 ms receive window and measure how far it can be shortened toward 60 ms. Set the normal autonomous beacon interval to five minutes.
2. Add [periodic channel checks and the Find command](finding-turtles.md#how-to-prototype-the-wake-call). Vary the call timing against a 15-second check interval and measure all extra listening. On an authenticated request send three-second pings for up to ten minutes. Return to standby automatically. Repeated requests must not extend a burst indefinitely. Independently verify that a reply after a five-minute beacon can still start a session if channel checks miss the call.
3. Transfer [season-test.bin](season-test.bin), a synthetic 480-record, 11,520-byte file. Use numbered blocks, integrity checks, acknowledgments and resume. Save the received bytes on the laptop. Run `cmp season-test.bin received.bin` from this folder. Each 24-byte record starts with its zero-based index as four little-endian bytes, followed by 20 bytes counting from that index modulo 256. This is test data, independent of the final record format.

**Pass** ten consecutive byte-identical transfers, including three intentional interruptions with successful resume. Confirm the source survives restart and the tag leaves high-rate mode after timeout. Measure transfer time and actual radio-on time.

### 3. Test at shell height before buying a directional antenna

Mount the dry tag just above a filled jug, roughly 5–10 cm above ground. Keep the battery bank and USB lead in a documented position away from the antenna. Carry the reader at chest height. Use [range-trials.csv](range-trials.csv) for one row per attempt.

- Screen at 25, 50 and 100 m with three trials at each distance. Compare an open path to wet grass or shoreline vegetation. Rotate the tag and repeat on another day. If a trial fails, check antenna orientation, supply resets and cable placement before changing radio settings.
- At 100 m run 20 trials per habitat using Find at random points in the check cycle. Count every missed discovery as a failure. Require an acknowledged wake within 60 seconds and byte-identical transfer within two minutes of first reception. **Target at least 19 of 20 complete sessions in each habitat.**
- At 150 and 200 m record beacon reception separately from successful wake and download. Try a more robust beacon profile than the bulk transfer profile. A signal-strength trend can help the operator approach a tag. The included antennas cannot establish bearing. If discovery is the weak point, borrow a directional receive antenna for a comparison before buying one. If discovery works but commands fail, check the reply window and return path first.
- Run a [blind comparison with a reference system](finding-turtles.md#field-comparison) and record [search trials](search-trials.csv). Include a walking pass, a one-way path and a separate passive listening trial.

### 4. Prove the schedule, GPS and wet/dry logic

- Use an accelerated clock for a 120-day deployment. Verify no GPS starts before the programmed date, configurable slots afterward, stop date enforcement, UTC timestamps, restart behavior and remote schedule changes. Allow four 50-second attempts daily for 42 days, at most 168 starts. No search dates are required. Record valid fixes, timeouts and wet skips separately. Preserve a hard daily GPS time limit. Confirm that losing clock state is flagged until UTC is restored.
- Test a simulated wet input first. Two successive dry samples 30 seconds apart should consume one available slot on emergence. Prevent repeated triggers from splashes. Keep the radio schedule independent. Run a second test with the sensor stuck wet.
- For a physical screening test, use the reader separately with its radio off. Tape a scrap foil pad to the dry underside of a plastic lid. Connect it with a short insulated lead to an available touch input such as [XIAO D0 / GPIO1](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) after checking the board revision. Use [ESP32-S3 capacitive sensing](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/touch.html). Compare 20 wet-to-dry cycles against observation, including water films and muddy surfaces. Aim for 19 transitions detected within 90 seconds and no false starts in an hour continuously wet. Keep this as a separate experiment. The tag will need its own validated sensing circuit.
- At a known point, log 30 independent GPS attempts in open sky and 30 under representative cover using [gps-trials.csv](gps-trials.csv). Separate confirmed cold starts from retained-state starts. Test 50- and 75-second limits by recording time to first usable fix through 75 seconds. Compare median error, 90th percentile error and success within each limit. As an initial screen, seek 27 of 30 open-sky fixes within 50 seconds and 10 m of the reference point. Agree on required accuracy and minimum success rate in cover with the field team.
- Collect real records for at least 48 hours, then download, restart and repeat. Check the CSV for missed events, duplicates, missing timestamps and stale coordinates. Never interpret a dry signal alone as evidence of nesting.

### 5. Prove that the log survives the end of GPS

Use the [retrieval design](retrieval.md) and [trial log](retrieval-trials.csv). Inject a simulated charge balance on USB power. Use the full 480-record fixture for each test.

- Run the programmed stop and an early low-charge stop independently. Include a stop during an acquisition and one while the wet sensor is stuck. Simulate a reset, invalid clock and voltage rebound. Require zero further GPS starts, no sensor polling, a persistent stop reason and an intact log.
- Repeat the 100 m Find tests after both types of cutoff. Separately disable quick checks to test the independent five-minute beacon. Allow two beacon intervals plus five seconds for discovery. Require at least 19 of 20 sessions per habitat to produce a verified log within two minutes after discovery. Test automatic partial downloads, interrupted transfers, reader restart and duplicate requests. A reader missing even one block must flag the gap. Compare the recovered file against the known fixture.
- Simulate 90 days after the study with ten session allowances including the last day. Include a trip with no signal, an activation with a lost response, an interrupted transfer and a return on another day. Check the radio keeps offering data afterward while power permits. Leave one reader passively collecting during a simulated brief appearance. Verify that a partial log is useful even if the tag never returns.
- On the intended hardware, measure the current of the sealed unit through the whole cycle at representative temperatures. Verify that low-charge radio pulses still work. Run a real-duration endurance and soak trial through the retrieval window. Accelerating the clock tests software behavior only.

### 6. Decide whether to fund the small board

**In parallel, make an inert size model.** Use scrap plastic or foam roughly 35 × 28 × 13 mm, add ballast and include a mount allowance. Check the profile with the field team at 11 g and 12 g. Ask which events, dates, accuracy, maximum depth and combined attachment weight apply. Do all these tests off-animal.

Only proceed to a compact layout if the transfer, scheduling and GPS trials justify it. The development kits use different processors, antennas and GPS hardware from the [proposed field design](../README.md). Repeat the range and GPS tests after miniaturization and sealing.

| Next decision | Evidence needed before deployment |
|---|---|
| Battery | Borrow a current profiler. Measure sleep, wet checks, GPS startup and timeout, beacon, independent wake checks, false detections, listen and download charge at the cell. A USB meter on these kits cannot validate field life. Rerun [the budget model](../budget.py) with measured values. |
| Season and retrieval | From 160 mAh usable, protect at least 52 mAh at day 120. Test the full 210 days including six study and ten later session allowances. The [model](retrieval.md) projects 145.98 mAh total. Measure the 15-second wake checks and 60 ms reply windows before relying on that margin. |
| Housing and antennas | Weigh the sealed assembly including battery, both antennas, seal and attachment. Target ≤11 g. Pressure-cycle inert enclosures at the agreed depth with margin, run a full-season soak and repeat the 100 m trials with the final housing. |
| Recovery | Preserve retrieval power and test a lost or damaged tag scenario. Confirm the team's research approvals and independent recovery plan before any animal trial. |

**Hold off on buying** the production GPS, custom PCB, LiPo cells, charger, permanent case, Yagi, barometer and separate display. None is required to answer the first radio question. Development time, fabrication, test instruments and future outdoor hardware are outside the $44.79 estimate.
