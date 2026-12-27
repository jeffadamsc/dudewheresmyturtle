# Finding a turtle without an appointment

**Current Bluetooth trial.** See [BLE search and transfer](ble-in-wetlands.md#how-the-radio-would-work) for ten-second advertisements and the [search timing demo](../output/ble-search.html) for example beeps. The wake calls and five-minute backup beacons below apply to the earlier LoRa design.

**You can return on any day while the tag still has power.** Program the six weeks of GPS observations separately. Keep both ways of finding the tag active after the GPS stop date and after an early low-charge cutoff. The proposed field test covers 120 days in the field plus 90 days for recovery. No visit dates need to be stored.

## Field procedure

1. **Select a turtle and press Find.** Start near a likely landing or a previous fix labeled with its age. The handheld alternates short calls for that tag with listening for a response. Walk overlapping passes with the antenna raised. Try a second position with fewer obstructions. The reader cannot give a bearing before it hears something.
2. **Listen for a response.** The tag briefly checks for radio activity about every 15 seconds. If it catches a call and verifies it is for this tag, the tag starts transmitting roughly every three seconds for up to ten minutes. Calls need to overlap a check, then a full command must get through. Fifteen seconds is a check interval, not a guaranteed response time. The reader stops calling once it hears an answer.
3. **Follow the beeps if needed.** The handheld plays one beep for each fresh, valid ping from the selected turtle. Stronger signals sound louder. The prototype uses a phone or laptop for sound. Display strength, trend and seconds since last reception. Missed packets mean silence. Average a few recent readings and cap volume. Keep tag transmit power steady. The standard antenna helps show a trend as you move. With a compatible directional antenna, sweep slowly, hold each heading for several beeps and check the strongest heading from a second position. Reflections can be misleading. Never display an estimated distance from strength alone.
4. **Collect data immediately.** The reader requests missing records automatically as soon as the link allows it. Use short blocks so guidance can continue between transfers. Save verified blocks on the reader and resume on a later pass or another day. Show a separate completion signal after checking the entire log. Once you have the verified final log, you can stop searching even if you never see the animal. A partial download remains useful.
5. **If there is no answer, try Listen.** Independently, the tag sends a short ID beacon about every five minutes and listens briefly for a reply. At a likely spot, spend at least two full intervals listening continuously. The reader can answer a beacon automatically, bypassing the quick wake check. Even if the tag cannot hear a reply, you may hear that one-way beacon. In that case guidance stays sparse. Move and repeat. At the end of the timed burst the tag returns to its low-power routine. It can be called again.

The five-minute beacon is a backup. From random arrival it takes about 2½ minutes on average to the next transmission if the tag stays in range, with no packet loss. A walking search can miss it entirely. A submerged tag may be inaudible on both paths. Save and back up data on every outing. If the turtle's appearances are short, test leaving the reader listening at a permitted, protected shoreline site.

## Can you hear the tag before you can download?

Sometimes. A short one-way packet can get through when a sustained two-way transfer cannot. The active call also depends on the reader reaching the tag. Neither approach guarantees a specific range. The three-second interval tells you how often to expect a signal. Range needs a field test.

A typical [wildlife telemetry receiver](https://spotwildlife.org/documents/spot/manual/) uses signal strength and often a directional antenna. [e-obs](https://e-obs.de/features/multi-path-data-download/) describes a pinger that can exceed its own download range. Our prototype would use 915 MHz LoRa packets with [signal strength and signal-to-noise measurements](https://github.com/jgromes/RadioLib/blob/master/examples/SX126x/SX126x_Receive_Interrupt/SX126x_Receive_Interrupt.ino). Try a more robust beacon setting than the bulk transfer. A digital receiver can go silent abruptly at the edge. [Measurements near water at 915 MHz](https://pmc.ncbi.nlm.nih.gov/articles/PMC8540641/) illustrate how ground height and wet vegetation affect propagation.

The [two LoRa kits](README.md#lora-kit-options) include omnidirectional antennas. Borrow a compatible 902–928 MHz directional antenna for a comparison. Check connectors and the [permitted radio configuration](../README.md#find-wake-and-download-with-one-reader) before use. Retain an approved transmit path. A VHF antenna or receiver from another system may be incompatible.

## How to prototype the wake call

- Use [SX1262 channel activity detection](https://www.semtech.com/design-support/faq/P120) and [RadioLib’s interrupt-driven scan](https://github.com/jgromes/RadioLib/blob/master/src/modules/SX126x/SX126x.h) for the quick checks. Verify the same operation on the [field processor](https://www.st.com/resource/en/reference_manual/DM00530369-.pdf). The timer wakes the radio. Detection only indicates possible activity. It cannot authenticate a reader or select a tag.
- On activity, listen briefly for a complete, authenticated, addressed request. Prototype a series of short calls interleaved with response gaps. If the scan catches a packet midway, allow time for the next complete call within a fixed timeout. Signal the reply slot in each call so a half-duplex reader is listening when the tag answers. Vary timing to avoid repeatedly sampling a gap. Test unrelated traffic, multiple tags, collisions, poor signal and random start times. Limit airtime, retries and time spent decoding other traffic. Measure the whole cycle, including oscillator startup, firmware and false detections.
- Keep the five-minute beacon independent of Find, GPS and wet sensing. Give priority to verified downloads. A repeated call must not indefinitely extend a ten-minute burst. Deduplicate requests, require an explicit renewal, and charge every activation against the energy budget. When the remaining charge is tight, shorten or refuse extended homing while preserving short replies, periodic discovery and transfer. Keep a final download allowance.
- Use a shielded or conducted setup until radio settings and antenna approvals are confirmed. No new parts are needed to try the protocol. The boards need custom firmware.

## Field comparison

Start with an off-animal reference transmitter from an existing telemetry system if available. Have someone else hide each tag in turn on a wet shell surrogate 5–10 cm above ground. Match paths, antenna heights, orientations and cover. Include open ground and shoreline vegetation. Log misses and successes in [search-trials.csv](search-trials.csv).

| Test | Measure |
|---|---|
| Walk in from outside contact | Compare first beep, three beeps within 15 seconds and time to a useful bearing. Mark 300, 200, 150, 100, 50 and 25 m as terrain permits. Try the stock and directional receiving antennas. |
| Press Find at random times | At 100 m aim for an answer within 60 seconds and a verified download within two minutes of first contact in at least 19 of 20 trials per habitat. Record wake, first beep and data range separately. Include an operator walking past, not just standing still. |
| Disable the wake checks, then block all reader transmissions | First prove that the fallback beacon and reply window can start a session. Then prove first contact is still audible on the one-way path with no false claim of a wake or download. Allow two beacon intervals plus five seconds for passive discovery. |
| Return after GPS ends | Simulate an early reserve cutoff and a date cutoff separately. Start with a no-contact outing. Call the tag on later days, break the link mid-transfer, reboot both ends and resume with no data loss. Exercise ten session allowances, including a final verified transfer on day 210. Check a different tag stays quiet. |
| Measure power at the battery | Compare quiet and busy channels. Include unanswered calls, repeated calls after a lost reply, activity from other tags and all retries. Rerun the [charge budget](retrieval.md) before accepting the design. |

These are proposed tests. No detection range, wake latency, waterproof rating or battery life has been measured for the finished tag.
