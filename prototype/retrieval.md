# Keep the log available after GPS stops

**Current Bluetooth trial.** Use the [combined standby target](off-the-shelf.md#before-buying-gps) and [Bluetooth discovery procedure](ble-in-wetlands.md#how-the-radio-would-work). The GPS cutoff and resumable download requirements below apply to both radios. The wake checks, five-minute beacons and corresponding battery projections are specific to the earlier LoRa plan.

**Proposed acceptance target** — 120 days in the field followed by at least 90 more days in which a researcher can find the tag by radio and retrieve a complete log without touching it. This is a design goal to validate on sealed hardware. Plan for the animal and tag never to be recaptured. The study succeeds when the team has a verified copy of the observations off the tag.

## Six weeks of GPS and unscheduled return trips

Use the [on-demand search plan](finding-turtles.md) throughout deployment and retrieval. Assume a custom 200 mAh tag with **160 mAh usable** if the full package meets 11 g. Keep GPS on a separate configured calendar. Days 31–72 are an example of 42 days. Allow up to four 50-second starts per day, including timeouts and starts on emergence. The budget assumes no help from wet skips.

| Through day 210 | Estimated charge |
|---|---:|
| GPS, 168 starts at 18 mA for 50 seconds | 42.00 mAh |
| Background at 8 µA | 40.32 mAh |
| Independent five-minute beacons and reply windows | 28.22 mAh |
| Wake checks every 15 seconds at an assumed 8 mA for 5 ms equivalent each | 13.44 mAh |
| Six study sessions plus ten additional retrieval sessions at 1 mAh each | 16.00 mAh |
| Additional calendar loss in the 90 days after day 120 | 6.00 mAh |
| **Total** | **145.98 mAh** |
| **Remaining margin** | **14.02 mAh** |

At day 120 the example leaves **65.15 mAh**. Protect at least **52 mAh** for 90 further days with ten sessions. Spending all 65.15 mAh at the same rates after allowing for those ten sessions projects about 121 extra days. Keep 90 as the test target. A pack that reaches day 120 with only the 52 mAh minimum projects about 92 extra days. The calculation applies to the future sealed tag. The USB kits can test the protocol, timing and range.

**A trip and a tag activation are different.** A search that never reaches the tag costs normal standby plus any extra listening to traffic. A call that wakes it can spend charge even if the operator hears no answer. Count each activation and renewal. A ten-minute burst at three-second intervals uses about 0.093 mAh for 200 radio events. A two-minute transfer at 20 mA average adds about 0.67 mAh. Allow 1 mAh total per session including overhead, then measure at the cell. Reserve the final one for data. Ten late sessions are a planning allowance, not a hard limit on trips.

| Change to the example | Estimated load by day 210 with all GPS starts | Implication |
|---|---:|---|
| Twenty late sessions | 155.98 mAh | Raise the day-120 reserve to at least 61.14 mAh. |
| Wake checks cost twice as much | 159.42 mAh | Almost no margin. Increase the check interval or reduce the load. |
| 250 ms reply window after each beacon | 171.52 mAh | Fails the full plan. A protective cutoff after day 60 would lose 12 days of observations. |
| Three-second beacon and reply window all day | 13.44 mAh per day for radio alone | Six weeks would use 564.48 mAh for radio events alone. |

### Earlier scenarios for comparison

The following table uses the original daily two-hour period with 30-second beacons and five-minute beacons otherwise until cutoff, followed by five-minute beacons only. It includes three late sessions and no independent wake checks. The 40 mAh setting and timing results here apply only to this older model.

| Study schedule | Usable charge at day 120 if only dates control GPS | Extra retrieval days after day 120 with dates alone | Last complete study day before switching with reserve enabled | Extra retrieval days after day 120 with reserve enabled |
|---|---:|---:|---:|---:|
| 200 mAh, 2 × 50 s daily, days 1–120 | 42.74 mAh | 101 | 120 | 101 |
| 200 mAh, 4 × 50 s daily, days 61–120 | 42.74 mAh | 101 | 120 | 101 |
| 200 mAh, 4 × 50 s daily, days 31–90 | 45.76 mAh | 109 | 90 | 109 |
| 200 mAh, 3 × 50 s daily, days 1–120 | 12.74 mAh | 25 | **87** | 96 |
| 200 mAh, 4 × 45 s daily, days 61–120 | 48.74 mAh | 116 | 120 | 116 |
| 290 mAh, 4 × 50 s daily, days 1–120 | 54.74 mAh | 122 | 120 | 122 |

Each row assumes all starts consume the stated duration, no wet skips, six in-study visits, three additional retrieval sessions and a five-minute beacon interval in retrieval mode. Days are rounded projections. If GPS ends on day 90, the reader can contact the tag throughout the following 30 study days **plus** the estimated 109 extra days. The [larger cell](https://files.tinycircuits.com/Datasheets/ASR00007_290mAh.pdf) puts the projected complete assembly at 11.9 g, so confirm the allowable mass first.

The reserve can preserve radio access at the expense of later observations. If the study needs the entire sampling window, select a schedule that fits from the outset. In this earlier 120-day sampling example, three full 50-second starts every day exceed the 200 mAh design’s budget for that combined goal. Brief starts or skipped wet slots can help, but the schedule should survive poor reception.

## Firmware requirements

1. **Set the dates and budget before deployment.** Store GPS start and exclusive stop timestamps in UTC. Accept an end date or a duration converted to an absolute stop. Store the study end separately, along with the retrieval target, remaining-charge threshold, beacon interval, session limits and an authenticated configuration version. Reject impossible date ranges. Allow authenticated changes during the study without sacrificing the retrieval reserve.
2. **Whichever comes first stops GPS.** Enter retrieval mode at the stop timestamp, on reaching the protected charge floor, or if a validated low-voltage guard signals loss of pulse headroom. Check before and during each GPS acquisition. Reject a start whose worst-case cost would cross the floor. Abort an in-progress GPS acquisition at the deadline. Persist the reason and time atomically. A reset, clock failure, wet/dry transition or voltage rebound must never restart GPS after cutoff. If time or the charge ledger is untrustworthy, preserve radio access and flag the uncertainty.
3. **Switch off nonessential loads.** Cut GNSS main, I/O and backup power, disable sensors and LEDs, and prevent backfeed. Retain the log in nonvolatile flash. Only the low-power clock, wake timer and essential power circuitry need to run between radio events. A stopped GPS has no fresh position. Label the last fix with its age.
4. **Stay findable.** Briefly check for the reader every 15 seconds. On activity, attempt a bounded receive and validate the command. Independently, every five minutes send a short authenticated beacon with a rotating identifier and open a brief reply window. Use the same discovery settings as during the study so the reader can scan without knowing which mode the tag is in. No wet sensor may suppress these opportunities. The reader queues its request and responds automatically. Offer a ping every three seconds for up to ten minutes on request if enough energy remains for transfer. Return to sleep on timeout or link loss. Limit retries and expensive commands. Give downloads priority over prolonged homing.
5. **Make transfer resumable and verifiable.** After authentication send the log's record count, sequence range, last timestamp, cutoff reason and charge estimate. Transfer unsaved records first, then fill gaps in numbered, integrity-checked chunks. Commit data to reader storage before acknowledging it. Resume after resets on either end. Keep the full source log after each transfer. Detect duplicate and missing records. Display “complete” only after verifying the entire expected sequence and end-to-end integrity. Keep sensitive locations encrypted in transit and access-controlled on the reader.
6. **Make the last usable charge count.** When power is marginal, refuse new high-rate homing, shorten transfers into restartable blocks and preserve the radio path as long as the cell can safely deliver pulses. Keep cell protection enabled. When the battery is exhausted wireless recovery ends.

### How the reserve works

At a five-minute interval, a 40 mA transmission for 30 ms and 8 mA listen for 60 ms use 0.000467 mAh per event. At 288 events/day that is 0.1344 mAh. An assumed 8 µA whole-tag background adds 0.192 mAh/day, giving 0.3264 mAh/day before wake checks. The planned check adds 8 mA × 5 ms / 15 s = 2.67 µA, or 0.064 mAh/day, bringing standby to **0.3904 mAh/day** or **16.27 µA average**. The 5 ms value is a charge allowance including wake, detection, sleep entry and the average cost of unsuccessful receives. Real traffic may exceed it. Measure with the controller and oscillator included. Keeping the original background allowance even with sensors off avoids relying on unmeasured sleep improvements. The [RAK3172 module specification](https://docs.rakwireless.com/product-categories/wisduo/rak3172-module/datasheet/) covers the module alone. These projections are for the future custom tag. The two USB kits establish the protocol and timing.

For the first 120 days, the existing 80% usable budget includes an allowance for temperature, capacity variation, self-discharge and cutoff. For later days only, the model adds an illustrative 1% of nameplate charge per 30 days, linearly. This is a sensitivity assumption. The [200 mAh pack specification](https://www.lipolbattery.com/LiPo-Battery-Datahseet/LiPo_Battery_LP502025_3.7V_200mAh.pdf) does not guarantee that loss rate in the field.

- **At day 120** protect the larger of the configured floor and the target cost. For 200 mAh, 90 × (0.3904 + 2/30) + 10 × 1 = **51.136 mAh**. Use 52 mAh as the initial floor.
- **Before day 120** add retrieval consumption for every study day left plus unspent study session allowances. For example, 30 days before study end protect 52 + 30 × 0.3904 = **63.71 mAh** plus those sessions. The calculator deducts all six study sessions up front. Count each only once.
- **After day 120** spend the protected charge on discovery and retrieval. There is no automatic shutdown at day 210. Keep offering the log while the battery can sustain a safe radio exchange.
- **Measure charge, then calibrate the voltage guard.** Track estimated usable mAh by integrating characterized current and time in each state, including failed searches, flash writes, retries and resets. Validate against a current profiler and actual pack discharges. The 52 mAh floor has no single corresponding battery voltage. [Load and temperature affect voltage readings](https://www.analog.com/en/resources/technical-articles/a-closer-look-at-state-of-charge-and-state-health-estimation-tech.html). Check rested readings and radio pulse sag at realistic temperatures. Set the independent safety guard only after those tests.

### Field procedure

**Download on every contact.** Use the handheld to collect deltas automatically from enrolled tags during visits, even when the researcher is looking for a different turtle. Sync early during land activity, make another pass before GPS ends and return whenever field conditions allow. Keep a per-tag checklist with last verified sequence, remaining gaps, last contact and whether a final manifest was received. Back up the reader after each outing. A second local copy should survive loss of the handheld.

Follow the [field procedure](finding-turtles.md) even if the first contact happens after GPS stops. Try Find at any time and listen for passive beacons at likely sites. Pause for at least two full five-minute intervals when testing the fallback. No response can mean out of range, submerged, a missed packet or an exhausted battery. A reader left in a secure, permitted location above water may catch short appearances.

## Reproduce the estimates

Run from the project root with Python 3.10 or newer. The field preset uses 30 days of delay and a stop after day 72. The calculator checks complete days. Deployed firmware should check individual attempts. The first four commands model the current plan and sensitivities. The later commands use the original examples.

~~~sh
python3 budget.py --field --compare
python3 budget.py --field --extra-visits 20
python3 budget.py --field --check-ms 10
python3 budget.py --field --rx-ms 250
python3 budget.py --recovery --delay 0 --slots 2 --seconds 50
python3 budget.py --recovery --delay 0 --slots 3 --seconds 50
python3 budget.py --recovery --delay 30 --end-day 90 --slots 4 --seconds 50
python3 budget.py --recovery --delay 0 --slots 2 --seconds 50 --recovery-interval 600
python3 budget.py --recovery --extra-days 120 --reserve-mah 40 --compare
python3 -m unittest -v test_budget
~~~

The “Date only” column gives remaining usable mAh at study end without protection. “GPS stop day” shows the last whole day the protected plan can afford before switching. “Protected” gives the resulting balance at study end. Extra days subtract the additional sessions first. “Infeasible” means even the best switch day cannot satisfy the requested reserve under the stated assumptions.
