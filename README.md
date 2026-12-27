# A lightweight GPS logger for Blanding’s turtles

A low-cost design for storing GPS observations on a waterproof tag and recovering them by radio from shore. One handheld would locate tags and retrieve their logs without a base station or cellular service.

For questions or collaboration, email Jeff Adams at [jeff.adams.c@gmail.com](mailto:jeff.adams.c@gmail.com).

**Project status** · Feasibility study and prototype plan · US field use assumed · December 2026

## Start with the off-the-shelf Bluetooth trial

**Waiting for parts.** The [DigiKey parts list](prototype/off-the-shelf.md) pairs a Seeed XIAO nRF52840 tag with a XIAO ESP32-S3 + Wio-SX1262 reader. The [two-board order CSV](prototype/digikey-radio-trial.csv) totals **$21.28** before shipping, tax and tariffs at the listed prices. Reuse USB-C cables and a power bank. Hold off on GPS and housing purchases until the radio test passes. Firmware and hardware tests are still pending.

1. Weigh the bare tag board without headers. The provisional allowance is 1.9 g within an **11 g** tag including GPS, antennas, battery, waterproof case and mount.
2. Use the reader's 2.4 GHz antenna. Enable Bluetooth LE Coded PHY for discovery and transfer. The tag would advertise about every ten seconds, even after GPS shuts down. The handheld can beep on the first fresh packet. Once connected, start downloading and request three-second homing updates. Open the [search timing demo](output/ble-search.html) locally to compare missed pings, one-way reception and a working connection.
3. Follow the [wooded wetland test plan and research](prototype/ble-in-wetlands.md). Start disconnected, with a mock tag at shell height. Record first beep, two-way contact and a verified copy of the [synthetic log](prototype/season-test.bin) separately. The target at **100 m** is 19 successful runs out of 20 per habitat, with wake within a minute and a verified copy within two minutes of first reception.

**Recovery comes first.** Schedule GPS for six weeks. Stop it at the configured end time or the battery reserve threshold, whichever comes first. Keep the log available for unscheduled visits throughout 120 field days plus 90 more days for recovery. Save verified blocks on each contact so a later visit can fill gaps even if nobody ever recovers the tag.

**Power target.** With the [current assumptions](prototype/off-the-shelf.md#before-buying-gps), the whole tag must average below 19 µA in standby including Bluetooth discovery. Measure this at the battery. Range, endurance and sealed mass remain unverified.

**Protect wildlife locations.** Keep the published CSV files as blank templates. Put working copies and downloads in the ignored `field-data/` directory. Keep real locations, deployment identifiers, keys and private correspondence out of commits and issues.

## Earlier LoRa design and battery estimates

If Bluetooth falls short, the [915 MHz prototype](prototype/README.md#earlier-915-mhz-lora-trial) reuses the reader with a LoRa-capable tag. Its [wake calls](prototype/finding-turtles.md) and [retrieval budget](prototype/retrieval.md) use different radio timings. The Python field preset models those timings for six weeks of GPS and 90 extra recovery days. It requires Python 3.10 or later and the standard library.

~~~sh
python3 budget.py --field --compare
python3 -m unittest -v test_budget
~~~

The [interactive 120-day calculator](output/turtle-season.html) opens locally in a browser. It covers the original study period only. The remaining sections document the original engineering estimates, study requirements and options for a custom 915 MHz tag.

## Which schedule fits?

Try up to four 50-second attempts daily for 42 days with the 200 mAh cell. Protect at least 52 mAh of usable charge at day 120 for on-demand access through day 210. Run `python3 budget.py --field --compare` to test other loads.

### Earlier schedules without independent wake checks

These examples count every attempted start, including timeouts. They assume zero help from a water sensor and set aside 20% of the rated cell capacity for uncertainty. The radio remains available for the entire deployment. The table shows the original study load before any early cutoff. The spare charge must also fund retrieval. For a 90-day extension, protect at least 40 mAh of usable charge on the 200 mAh cell and 41.08 mAh on the 290 mAh cell under these older assumptions with just three late sessions.

| Study design | Battery | GPS time allowed | Estimated use | Usable charge | Spare |
|---|---:|---|---:|---:|---:|
| 90 days, four attempts daily | 200 mAh | 45 s mean | 125.4 mAh | 160 mAh | 34.6 mAh |
| **120 days, two attempts daily** | **200 mAh** | **50 s cap** | **117.3 mAh** | **160 mAh** | **42.7 mAh** |
| 120 days, three attempts daily | 200 mAh | 50 s cap | 147.3 mAh | 160 mAh | 12.7 mAh |
| 120 days, four attempts daily | 200 mAh | 45 s mean | 165.3 mAh | 160 mAh | **5.3 mAh short** |
| 120 days, four daily only during a 60-day season | 200 mAh | 75 s cap | 147.3 mAh | 160 mAh | 12.7 mAh |
| 120 days, four daily only during a 60-day season | 200 mAh | 45 s mean | 111.3 mAh | 160 mAh | 48.7 mAh |
| **120 days, four attempts daily** | **290 mAh** | **50 s cap** | **177.3 mAh** | **232 mAh** | **54.7 mAh** |
| 120 days, four attempts daily | 290 mAh | 60 s cap | 201.3 mAh | 232 mAh | 30.7 mAh |

Rows with a cap assume every attempt runs to the cap. Rows using a mean depend on real acquisition times. In these earlier scenarios a 100-second daily allowance for 120 days or four 50-second attempts for 60 days projects about 101 additional retrieval days. Three 50-second attempts every day leave only about 25 extra days if GPS runs for all 120 days. The protected plan would cut off GPS after about 87 days under that load. If four full attempts every day matter, weigh the 290 mAh option first. No schedule guarantees a particular number of valid positions.

## What to measure

**Confirm the event before programming the season.** [Maine’s species assessment](https://www.maine.gov/ifw/docs/blandings-turtle-speciesassessment.pdf#page=5) describes mating in water. [New York DEC](https://extapps.dec.ny.gov/docs/wildlife_pdf/sgcnblandturtle.pdf#page=11) reports overland nesting trips and a historical nesting span of May 28 to July 9. Treat that range as context. The field team should choose local dates, buffers, time of day and acceptable position error.

* For **overland travel and nesting**, record the first sustained dry transition, then sample during the trip. A dry tag might be on a basking turtle. A coordinate alone cannot establish nesting or identify a nest.
* For **aquatic mating**, dry-only GPS sampling would systematically miss the event. Record wet intervals and surfacing opportunities and revisit the study method with the field team. This design cannot locate a submerged turtle by GPS or promise underwater radio contact.
* In a [Blanding’s turtle study by Christensen and Chow-Fraser](https://www.herpconbio.org/Volume_9/Issue_1/Christensen_Chow-Fraser_2014.pdf#page=4), only 373 of 1,693 scheduled fixes succeeded across two field seasons. The historical 22% success rate illustrates the risk of missed observations. Actual performance will depend on the new equipment and habitat. [Tests with wood turtles](https://www.mdpi.com/1424-2818/11/3/34) also show how canopy and hiding affect results.
* **Timing matters as much as capacity.** With four instantaneous readings spaced six hours apart and a single randomly timed 30-minute trip, only 1 in 12 trips would even overlap a reading. A date gate saves energy outside the season. A wet-to-dry trigger helps capture a brief trip inside it.

## What the vendor equipment does

Keep **11 g including the case and mount** as the engineering target until the field team confirms the complete permitted load, including any other tags.

[e-obs describes two jobs](https://e-obs.de/features/multi-path-data-download/). The UHF base station can itself be handheld and supports two-way programming and download. The separate scanner helps find the pinger at longer range. A custom radio can attempt both jobs with two packet settings. It will not interoperate with the vendor’s tags.

A cellular tracker can report without a researcher in radio range if it has network coverage. With a local reader the team needs to visit the habitat, but can retrieve data offline.

## Electronics for the 915 MHz alternative

| Part | Why it earns space | Price basis, USD |
|---|---|---:|
| [RAK3172 / RAK3172-T](https://store.rakwireless.com/products/wisduo-lpwan-module-rak3172), US 9xx MHz variant | STM32WLE5 microcontroller, RTC, flash and LoRa radio in one module. Run custom point-to-point firmware. | $5.99–6.99 |
| [u-blox MAX-M10S-00B](https://www.digikey.com/en/products/detail/u-blox/MAX-M10S-00B/15712909) | GPS, Galileo and BeiDou with onboard position calculation. 10.1 × 9.7 × 2.5 mm typical, 0.5 g. | $11.42 |
| [Johanson 1575AT43A0040001E](https://www.johansontechnology.com/docs/4411/Antenna-1575AT43A0040001E.pdf) | Passive GNSS chip antenna under the sky-facing lid. | [About $1](https://www.digikey.com/en/products/detail/johanson-technology-inc/1575AT43A0040001E/1560832) |
| [Johanson 0915AT43A0026001E](https://www.johansontechnology.com/docs/1141/0915AT43A0026001E_3RQ5K0x.pdf) | Separate 902–928 MHz chip antenna for both beacons and downloads. A test candidate pending layout and range measurements. | [About $1](https://www.digikey.com/en/products/detail/johanson-technology-inc/0915AT43A0026001E/2137136) |
| Protected 1-cell Li-polymer pack | [LP502025, 200 mAh](https://www.lipolbattery.com/LiPo-Battery-Datahseet/LiPo_Battery_LP502025_3.7V_200mAh.pdf) or [TinyCircuits 290 mAh](https://tinycircuits.com/products/lithium-ion-polymer-battery-3-7v-290mah) | Allow $5–10. The 290 mAh listing is $5.95. Verify availability and minimum order for 200 mAh. |
| Regulator, GNSS switch, RF matching, passives and wet sensor | [TI TPS7A02](https://www.ti.com/product/TPS7A02) 3.0 V regulator, [TPS22916](https://www.ti.com/product/TPS22916) load switch, capacitive electrodes under the lid | Allow $6–12 |
| Small custom PCB with assembly | No development-board LEDs, headers, battery charger or USB interface on the tag | Allow $15–40 at small batch scale |
| Shell, seal and mounting materials | Low-profile nonmetallic case, no exposed connector | Allow $10–25 |

**Planning cost per repeat tag is about $55–110 including both antennas, case, seal and mount.** The last three lines and the 200 mAh pack use planning allowances. A fabricator would need to quote the design. If layout or weight forces a smaller GNSS receiver, [MIA-M10Q](https://content.u-blox.com/sites/default/files/documents/MIA-M10Q_DataSheet_UBX-22015849.pdf) is a 4.5 mm square alternative. [DigiKey](https://www.digikey.com/en/products/detail/u-blox/MIA-M10Q-00B/16034297) showed no stock for the $10.31 version during this check.

**Handheld budget is about $100–150.** Use a [Heltec WiFi LoRa 32 V3](https://heltec.org/project/wifi-lora-32-v3) in the US band ($18.90–20.90, ESP32-S3, SX1262 and OLED) and evaluate a [902–928 MHz, 6 dBi three-element Yagi](https://irlock.com/products/antenna-900mhz-6dbi-yagi) ($48) for receiving. Allow $30–75 for compatible feed line, connectors or antenna switching, power, controls, buzzer and weatherproof enclosure. Use an approved transmit antenna configuration. Confirm the RF path before connecting the board.

For scale, ten custom tags and one reader would use roughly **$650–1,250** of hardware at these allowances. The prototype estimate excludes engineering time, board revisions, equipment, certification, failed builds, long-term tests, taxes, shipping and support.

### Why put the ESP32 in the reader?

The [ESP32-C3](https://documentation.espressif.com/ESP32-C3_Datasheet_en.pdf) can sleep at a specified 5 µA and supports Bluetooth LE long range. For a 915 MHz link it needs a second radio. The [RAK module](https://docs.rakwireless.com/product-categories/wisduo/rak3172-module/datasheet/) can run the program directly and is rated at 1.69 µA asleep under its test conditions. An [nRF52840 with Bluetooth LE Coded PHY](https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/keyfeatures_html5.html) is worth a side-by-side test if the 915 MHz antenna will not fit. At 100 m the free-space loss at 2.4 GHz is about 8.4 dB higher than at 915 MHz. Antenna efficiency and ground effects may change the winner.

**Plan for a single custom circuit board.** Place the always-powered controller on the regulated rail. Switch off GNSS main, I/O and backup power between attempts following the module’s sequencing guidance. Prevent current leaking back through UART and pull-ups. Allow for up to 100 mA GNSS startup current and avoid simultaneous radio transmissions. Verify regulator dropout, battery protection and pulse voltage near end of life. Use a protected pack within its ratings and a compatible charger before sealing. Avoid rigid potting against the pouch. Test the seal independently with inert mock-ups first.

## What the firmware would do

1. **Arm by date.** Set UTC, deployment end, GPS start and stop dates, sampling slots, maximum seconds per attempt, daily seconds budget and radio schedule. Save a versioned configuration and resynchronize the clock after a good fix or authenticated download. Test resets, date rollover and clock drift.
2. **Check for water.** Trial a brief capacitive reading through a nonconductive lid every 30 seconds. Two or three consecutive dry readings after a stable wet period create a possible emergence. Calibrate in local freshwater with rain, wet plants, mud, a film of water, partial submersion and changing temperatures. Use hysteresis and a cooldown. A [TI through-wall sensing example](https://www.ti.com/lit/ug/tidu736a/tidu736a.pdf) illustrates the physics and residual-film problem. [Commercial river turtle loggers](https://www.telemetrysolutions.com/gps-river-turtle/) use a water switch to skip fixes.
3. **Spend the next available slot on emergence.** In event mode, take an immediate reading after the transition and consider a second after 15–30 minutes if still dry. Both count toward the day’s allowance. Preserve independent fixed-time mode if the study needs unbiased sampling. Keep a configurable control sample even if the sensor reads wet, within the same budget, to detect false suppression. Retain periodic radio availability even if the sensor fails wet.
4. **Get a position or log the reason.** End on a valid fix meeting the team’s quality threshold, re-immersion or the time limit. Count partial attempts against the daily seconds allowance. Never start an unbounded retry loop. Store UTC, signed coordinates, estimated error, fix validity, satellites, wet state, elapsed time, battery, trigger and sequence number. Keep skips and timeouts distinguishable from valid coordinates. Log transitions rather than every raw water reading.
5. **Protect the remaining data.** When energy is low, cut GPS attempts first and preserve a retrieval reserve. Store records in append-only flash pages with integrity checks. Keep the original log after a download. Use a tested authenticated encryption library for data and commands with per-device keys and replay protection. Keep real locations and permanent identifiers out of open beacons.
6. **Switch to retrieval only** at the configured end of GPS or on reaching the protected charge threshold, whichever comes first. Stop GPS, sensors and nonessential loads. Preserve the clock and flash log. Continue independent 15-second wake checks and five-minute beacons. Support authenticated homing and resumable download. Keep this mode across resets. Continue beyond the planned retrieval date while safe radio operation is possible.

**A barometer inside a rigid sealed case measures trapped air.** A depth sensor like [TE’s water-resistant MS5837-02BA](https://www.te.com/en/product-CAT-BLPS0059.html) needs an appropriate pressure path, sealing and atmospheric reference. Just 1 cm of freshwater is about 0.98 hPa. Near the surface, shallows, changing weather and a wet turtle on land are difficult to distinguish. Start with the simpler lid sensor and record its raw values in tests before using it to veto GPS.

**A brief GPS failure is a poor water sensor.** The [MAX-M10S data sheet, tables 2, 15 and 17](https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf) gives 27 seconds typical cold start for the default constellations under test conditions. A five-second timeout would discard many perfectly dry starts. Several hours between attempts also makes a one-second hot start a poor planning assumption. Continuous hardware backup at the specified 28 µA at 3.3 V would by itself draw 80.6 mAh over 120 days through a linear supply. Test full power-off first.

## Find, wake and download with one reader

For the Bluetooth trial, see [how the radio would work](prototype/ble-in-wetlands.md#how-the-radio-would-work). The details here cover the LoRa alternative.

The radio exchanges are local, point-to-point LoRa. No gateway or internet is required. A receiver needs power to hear an unsolicited command. At the RAK data sheet's 5.22 mA receive current a 200 mAh cell would last **about 38 hours** of listening before allowing for anything else.

| Step | Tag | Researcher |
|---|---|---|
| Passive discovery | Send a coded beacon with a rotating identifier about every five minutes. Add timing jitter. Listen briefly for a reply. | Listen for any enrolled tag. Show age, signal strength (RSSI) and signal-to-noise ratio (SNR). Reply automatically after a beacon. |
| Find on demand | Independently check for radio activity about every 15 seconds. On activity, listen briefly for a complete authenticated command. | Call the selected tag repeatedly with gaps for replies. Test random arrival times. |
| Homing | On request, ping about every three seconds for up to ten minutes. Return to standby on timeout. | Play a louder beep for stronger fresh packets. Sweep a directional receive antenna if available and compare from a second position. |
| Retrieval | Offer status and new fixes first. Resume missing blocks after interruptions. | Save by tag and sequence number, verify completeness and export CSV or GeoJSON over USB. |

**No visit schedule is needed.** The [search protocol and field tests](prototype/finding-turtles.md) cover both paths. A 15-second channel check can miss a call. A one-way five-minute beacon can be heard even if the reader cannot reach the tag. In this case, expect a 150-second average wait to the next beacon on random arrival without losses. RSSI is a relative cue. It cannot provide a reliable distance or exact bearing.

**Test a more robust beacon than the data stream.** As a lab starting point use LoRa spreading factor 8 with 500 kHz bandwidth for a small beacon and reply, then factor 7 for bulk transfer, with fallback to slower transfer. [ST’s radio reference](https://www.st.com/resource/en/reference_manual/DM00530369-.pdf) explains the sensitivity versus rate tradeoff. A single short one-way packet can succeed where a two-way transfer stalls. A one-step change in spreading factor offers only a modest advantage. Field-test the actual separation between discovery and download ranges.

At 915 MHz and 100 m the ideal free-space loss is 71.7 dB. For illustration, +10 dBm out, −10 dBi effective tag gain, +6 dBi receive gain and 2 dB feed loss give −67.7 dBm at the reader before ground and vegetation losses. This is one direction only. A [915 MHz field study near water and vegetation](https://pmc.ncbi.nlm.nih.gov/articles/PMC8540641/) measured higher loss than free space even with antennas at 0.5 and 1 m. A turtle may be lower still. Validate both directions with the actual antennas, shell and battery.

**US radio check before transmitting outdoors.** Confirm the exact module grant, antenna types and gains, host installation, frequency, output and firmware mode for both devices. [47 CFR 15.247](https://www.law.cornell.edu/cfr/text/47/15.247) has different requirements for hopping and digital modulation, including a measured 6 dB bandwidth of at least 500 kHz for the latter route. A nominal bandwidth setting alone does not establish compliance. Check [antenna rules](https://www.law.cornell.edu/cfr/text/47/15.203) and [modular approval conditions](https://www.law.cornell.edu/cfr/text/47/15.212). Do not count on the [personal-use exception](https://www.law.cornell.edu/cfr/text/47/15.23) for a research fleet. Use a shielded or conducted setup for initial RF work.

### Data volume and other open designs

At 24 bytes per record, 168 scheduled samples would take 4,032 bytes before extra events. Use the larger 120-day test file of 11,520 bytes for stress tests. At an assumed **2 kbit/s of useful payload**, that takes about 46 seconds plus session setup. A two-week increment takes about 5.4 seconds. Reserve at least 32 KiB for GPS records and sparse events, verify the firmware memory map and account separately for high-frequency diagnostic logs. The RAK module has 256 KiB total flash, shared with the program.

* [SnapperGPS](https://github.com/SnapperGPS/snappergps-pcb-2-2) is attractive if retrieval is assured. The published v2.2 board with batteries and antenna weighs about 10.1 g before a waterproof case and radio. It captures short raw snapshots for later processing. The [documented USB message](https://github.com/SnapperGPS/snappergps-firmware) carries 6,144 bytes per snapshot. At 480 samples, sending that format uncompressed at 2 kbit/s takes over three hours. Adding radio and a location solver changes the project substantially.
* [TickTag](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0267730) shows how a small passive GPS antenna and power switch can work in a sub-gram GPS logger. It is useful for layout research. A second radio and a waterproof shell change the antenna environment.
* [TerrapinTracker](https://github.com/nedhorning/TerrapinTracker) is a closely related open GNSS/LoRa project. Its gateway-based workflow is useful for experiments. The proposed device stores first and uploads directly to the researcher.
* [Semtech LR1110](https://www.semtech.com/products/wireless-rf/lora-edge/lr1110) combines LoRa with low-power GNSS scanning. Revisit this if full GNSS starts cost too much and later position solving is acceptable. Verify solver access, costs, data handling and offline workflow before choosing it.

## Can the case and antennas fit?

The table gives a **mass allocation for a mock-up**. Only the battery and GPS weights come from supplier specifications. The other lines are design targets to weigh before committing to a layout.

| Item as deployed | 200 mAh version | 290 mAh version |
|---|---:|---:|
| Protected pack with leads, nominal | 4.0 g | 5.3 g |
| MAX-M10S | 0.5 g | 0.5 g |
| Radio/controller module allowance | 1.4 g | 1.4 g |
| Thin PCB including copper | 0.9 g | 0.9 g |
| Both chip antennas, matching, other components and solder | 0.5 g | 0.5 g |
| Nonmetallic case, lid and seal | 2.5 g | 2.5 g |
| Attachment materials | 0.8 g | 0.8 g |
| **Projected subtotal** | **10.6 g** | **11.9 g** |
| **Difference from 11 g** | **0.4 g left** | **0.9 g over** |

The larger cell may also require a bigger case. The [290 mAh data sheet](https://files.tinycircuits.com/Datasheets/ASR00007_290mAh.pdf) lists 280 mAh minimum. Verify the weight including leads on a scale. A [150 mAh pack](https://tinycircuits.com/collections/batteries/products/lithium-ion-polymer-battery-3-7v-150mah) lists 3.77 g, saving only 0.23 g versus the quoted 200 mAh pack.

**Case reality check.** Try a rounded, bonded two-piece shell without through-holes. For a rough calculation, a 35 × 28 × 13 mm rectangular shell at [0.99 g/cm³ printed nylon density](https://formlabs.com/uk/materials/tds/nylon-12-powder/) weighs 2.03 g with 0.6 mm walls, 2.66 g at 0.8 mm and 3.27 g at 1 mm, before seams, coating or mounting. This uses outer volume minus inner volume. At 0.6 mm only 0.47 g of the 2.5 g allowance remains for the seal and reinforcement. Moving to 0.8 mm with the same seal adds 0.63 g, exhausting the 11 g margin. These are illustrative dimensions and material properties. The thickness, material, fit and watertightness all require testing. [Pressure testing of printed enclosures](https://formlabs.com/blog/watertight-3d-printing/) illustrates why the joint and manufacturing process matter. A sealed box this size displaces up to 12.7 cm³, so check buoyancy, drag and snagging as well as mass.

**Antenna reality check.** The candidate 915 MHz chip is cheap, but the PCB acts as part of the antenna. One Johanson reference layout uses a 40 × 20 mm ground plane plus clearance, already longer than the proposed case. Compare a retuned compact layout and a protected flex antenna along the inside of the lid. [TI’s DN038](https://www.ti.com/lit/an/swra416/swra416.pdf) is another reference for compact PCB antennas. A free-space quarter-wave at 915 MHz is about 82 mm, useful as a bench reference. Avoid a protruding wire on the animal. Tune both antennas with the lid, battery, mounting material and wet shell surrogate present. If range fails, allow a different footprint or more volume before increasing transmit current.

## Reproducible charge budget

[budget.py](budget.py) runs with Python 3.10+ and no third-party packages. Use `--field` for the six-week plan. Without this flag the defaults describe the earlier 60-day delayed start scenario. Change the inputs after measuring the entire assembly at the battery.

~~~sh
python3 budget.py --field --compare
python3 budget.py --recovery --delay 0 --slots 2 --seconds 50
python3 budget.py --recovery --delay 30 --end-day 90 --slots 4 --seconds 50
python3 budget.py --compare
python3 budget.py --days 90 --delay 0
python3 budget.py --delay 0 --slots 3 --seconds 50
python3 budget.py --delay 0 --cell 290 --seconds 60
python3 budget.py --delay 0 --skip 50 --seconds 60
python3 budget.py --help
~~~

The first three commands include post-study retrieval. The charge breakdown below and the original 120-day calculator cover the study phase only. See [the retrieval assumptions and examples](prototype/retrieval.md) for the later radio schedule, reserve policy and field tests.

| 120-day load | Assumption at the battery | Charge |
|---|---|---:|
| Background | 8 µA average for sleep, RTC, periodic sensor checks, protection and leakage | 23.04 mAh |
| Discovery | 504 events/day, each with 40 mA for 30 ms and 8 mA for 60 ms | 28.224 mAh |
| Six downloads and homing sessions | 1 mAh extra per visit | 6.0 mAh |
| GPS | 18 mA for 45 seconds × 4 attempts × 60 active days | 54.0 mAh |
| **Total** | **111.264 mAh over 2,880 hours** | **38.6 µA average** |

The 200 mAh cell provides a planning ceiling of 55.6 µA averaged over 120 days after reserving 20% for capacity variation, temperature, self-discharge, voltage cutoff and uncertainty. Confirm usable capacity with a real discharge test. The table counts background even during activity, a small conservative overcount.

The displayed mAh values are rounded. Total charge equals the background current in µA × 24 × deployment days / 1,000, plus the sum of each activity’s mA × seconds / 3,600. Count starts as active days × daily slots × fraction actually started. A slot that starts and times out still counts.

* **GPS** uses 0.005 mAh per second at 18 mA. The MAX-M10S default 3 V acquisition figures are 11.5 mA at VCC plus 2.3 mA at V_IO. Allow 4.2 mA more for the controller and overhead. With 480 starts, the 200 mAh plan breaks even at a 42.8-second mean including failures. The 290 mAh plan allows 72.8 seconds. Skipping half the starts before power-up halves the GPS portion only.
* **Discovery** uses 240 fast and 264 slow events per day. Transmit and receive times are engineering allowances including wake overhead. Verify the complete command fits the receive window. At five-minute intervals all day, discovery falls to 16.1 mAh. At 30 seconds all day it rises to 161.3 mAh before any GPS. The radio data sheet lists 87 mA at +20 dBm and 868 MHz. Use that figure for a stress test until a US-band prototype is measured.
* **One visit** could include 200 rapid beacons over ten minutes (0.093 mAh) and two minutes at 20 mA average for transfer (0.67 mAh), leaving about 0.24 mAh for other overhead. Bound retries and end sessions automatically.
* **Stress test** the full-season 290 mAh case with 60-second attempts, 15 µA background and 87 mA transmit. The model rises from 201.3 to 245.1 mAh and exceeds the 232 mAh target. Measure leakage and packet energy before accepting any lifetime claim.

## Experiments for the 915 MHz alternative

1. **Bench pair.** Start with the [two-kit LoRa plan](prototype/README.md#earlier-915-mhz-lora-trial). If it passes, a [RAK3272S breakout](https://store.rakwireless.com/products/wisduo-breakout-board-rak3272s) and a [SparkFun MAX-M10S breakout](https://www.sparkfun.com/sparkfun-gnss-receiver-breakout-max-m10s-qwiic.html) are options to evaluate the target chips. Reuse the ESP32 reader. Measure production current on the intended circuit with any GNSS backup source physically isolated.
2. **Housing and fit.** Weigh real parts, dummy PCB, antennas, case, seal and adhesive together. Before electronics go in, test multiple inert units at the team’s maximum depth with agreed margin, temperature cycling, impact and abrasion. Inspect a moisture indicator and dry-surface mass before and after. Repeat after aging and run a full-season soak in parallel to check for slow leaks.
3. **GPS and water sensor.** At known points and shell height, collect at least 30 independent cold starts per condition in open sky, grass, under cover and after emerging. Record time to first usable position, 50/90th percentile error, timeout fraction and actual charge. Compare fixed and event-driven modes against observed wet/dry transitions. Confirm acceptable accuracy and missed-trip rate with the field team.
4. **RF acceptance.** Put the sealed mock-up on a water-filled surrogate at actual shell height. Try open ground, wet vegetation and shoreline in several orientations at 25, 50, 100, 150 and 200 m. Measure time to first beacon, successful wake commands, complete verified downloads, resume after a broken link and time per session. A suggested first threshold is at least 19 of 20 complete sessions per representative 100 m condition within two minutes of first contact. Report discovery beyond 100 m separately. Repeat with multiple simulated tags.
5. **Energy and recovery.** Integrate current at cold and near-empty battery voltage through all states, including wet failures and radio retries. Check all timeout paths and reserve enough power for a final visit. Preserve an independent recovery procedure during the pilot. The field team should confirm [New York research authorization](https://dec.ny.gov/regulatory/permits-licenses/fish-wildlife-plant/special-licenses/scientific-collection), approved attachment, combined load, retrieval and removal before any animal trial.

The first decisions for the field team are the event and required accuracy, how many usable positions are needed per trip, likely number of return trips and acceptable time to first contact, maximum immersion depth and whether 11 g or a larger all-in mass is permissible for each animal. These determine which case, battery and schedule to test first.

## License

This project is available under the [MIT License](LICENSE). Linked third-party materials retain their own licenses.
