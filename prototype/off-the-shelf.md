# Off-the-shelf turtle tracker options

**First decision** · Can a tag built from a small Bluetooth board and an assembled GPS board stay under 11 g and deliver a verified log from 100 m? The radio test needs only two USB-powered boards. No tag in this comparison has passed a field test.

See [the forest and wetland studies and field test](ble-in-wetlands.md) for what to expect at shell height and how to measure the first beep separately from a complete download.

## One order for the radio trial

Use [digikey-radio-trial.csv](digikey-radio-trial.csv) instead of the earlier lists. Prices are US catalog estimates before shipping, tariffs and tax. Reuse USB-C data cables, a laptop and a USB power bank.

| Qty | Part | Purpose | USD |
|---:|---|---|---:|
| 1 | [Seeed XIAO nRF52840, 102010448](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/102010448/16652893) | Candidate tag controller with onboard Bluetooth antenna. Leave the pin headers off. | $10.38 |
| 1 | [Seeed XIAO ESP32S3 + Wio-SX1262, 102010611](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/102010611/25835813) | Reader. The [kit](https://www.seeedstudio.com/Wio-SX1262-with-XIAO-ESP32S3-p-5982.html) includes separate antennas. Connect the 2.4 GHz antenna to the ESP32-S3. Keep the 915 MHz radio off for this test. | $10.90 |
| | **Total** | | **$21.28** |

If you already have the cased ESP32-S3 reader, check that its 2.4 GHz antenna is present and connected. Its LoRa whip does not serve Bluetooth. A second reader is unnecessary.

## Before buying GPS

1. **Weigh the tag board.** Allow 4.0 g for the protected pack, 2.5 g for the waterproof case and seal, 0.8 g for attachment and 1.5 g for GPS with antenna. That leaves 2.2 g for the XIAO, power switch, wiring and solder. With a provisional 0.3 g wiring and switch allowance, aim for 1.9 g or less for the bare XIAO. Replace the allowances with measurements. Check dimensions and antenna clearance with a mock-up.
2. **Try long-range Bluetooth LE.** Both the [nRF52840](https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/keyfeatures_html5.html) and [ESP32-S3](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf#page=63) support the coded radio mode. Custom firmware must enable and verify it for discovery and transfer. Start with a short connectable advertisement roughly every ten seconds. On Find, the reader scans and connects at the next opportunity. After authentication, request three-second pings for up to ten minutes and download missing blocks. Sound only on fresh packets. Keep discovery active after GPS stops. No visit calendar is required.
3. **Use the [synthetic log](season-test.bin).** Try 25, 50 and 100 m with the tag 5–10 cm above ground on a water-filled container. Keep the boards dry. Compare open ground and wet shoreline vegetation at several tag angles. Try to wake within a minute and verify a complete copy within two minutes of first reception in 19 of 20 attempts per habitat at 100 m. Record first beep, guidance, wake and verified download separately, including failures. Interrupt a download and resume on another visit. Repeat with the final battery and sealed enclosure. No underwater range is assumed.
4. **Measure at the battery.** With the [existing six-week GPS assumptions](retrieval.md), 160 usable mAh minus 42 for GPS, 16 for sessions and 6 for calendar loss leaves 96 mAh over 5,040 hours. The complete standby load including discovery must average below 19 µA. Aim for 16 µA or less for margin. This replaces the previous LoRa standby calculation. A USB-powered range test cannot establish endurance.

## What to add only if the test passes

[Uputronics MAX-M10M Pico with chip antenna](https://store.uputronics.com/products/ublox-max-m10m-pico-breakout-with-chip-antenna) is an assembled 1.5 g board listed at £26.39. It is a separate supplier. Confirm US shipping. It has no independent backup supply, so measure cold starts under cover. It needs a switched, regulated supply and a few soldered connections. The [u-blox data sheet](https://content.u-blox.com/sites/default/files/documents/MAX-M10M-00B_DataSheet_UBX-22028884.pdf#page=13) specifies up to 100 mA at startup. Verify the supply and switch before connecting it. Do not power the GPS from a GPIO or directly from a single LiPo. No switch, battery or housing has been selected for this build.

## Other leads

- [TraceME TM-901](https://www.trace.me/tm-901-n1c2) has a 53 × 15 mm, 3 g board. The [standard configuration](https://lora-alliance.org/marketplace/kolff-computer-supplies-b-v/tm-901/) includes a separate AAA-size primary cell in the assembly. Ask for a price, total mass with a smaller pack, local storage of at least 168 observations and a documented direct download method using an independent reader. The short-range protocol is proprietary. No purchase recommended without those answers.
- [RAK3172](https://store.rakwireless.com/products/wisduo-lpwan-module-rak3172) with the same GPS is a 915 MHz fallback. The [module](https://docs.rakwireless.com/product-categories/wisduo/rak3172-module/datasheet/) needs power circuitry, an antenna and fine soldering. Recheck mass and radio layout before ordering. The reader already has a compatible family of LoRa radio for a custom protocol.
- [QRP Labs LightTracker](https://shop.qrp-labs.com/LightTracker_1_1_868) weighs 5.4 g, projecting 12.7 g with the current battery, case and attachment estimates even before any additional antenna or wiring. [Milsar NanoRadioTag-3](https://milsar.com/products/nano-radio-tag-3.html) offers stored radio downloads at 3.5 g, but the listed tag and base station each cost €1,150.
