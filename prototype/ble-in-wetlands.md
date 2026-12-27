# Can a handheld find a turtle in wooded wetlands?

**Try the [two-board Bluetooth trial](off-the-shelf.md) before buying GPS hardware.** A 100 m download through wet undergrowth at shell height remains unproven. The first question is whether someone walking in from outside radio range can find the tag at all.

## What the measurements tell us

| Study | Result | Why it matters here |
|---|---|---|
| [Karvonen et al., University of Oulu, Table 2 and Figs. 8–10](https://oulurepo.oulu.fi/handle/10024/24509) | At 0 dBm on two nRF52840 development kits, the ordinary 1M and coded S=8 connections broke at 220 and 490 m in the clear, respectively. Through dense vegetation the corresponding distances were 90 and 123 m. | The receiver was 1 m up in the dense vegetation test. They connected close together and then walked apart. These are individual paths and existing connections. Discovery and a verified download on the XIAOs still need testing. |
| [Wang et al., near-ground 2.4 GHz study, §4.1](https://journals.sagepub.com/doi/10.1155/2012/969712) | In their grassland and sidewalk comparisons, lowering the transmitter from 1 m to 3 cm with a 1 m receiver added about 20–22 dB of loss. With the transmitter low, raising the receiver from 1 m to 2 m recovered about 4–6 dB. | Try lifting the handheld and moving sideways. These figures describe their sites. They cannot be applied as a fixed deduction from the Oulu distances. |
| [Ogata Marsh Pond field tests, §3.2.3, Figs. 19–20](https://www.mdpi.com/2504-446X/8/2/38) | Shoreline vegetation obstructed a 373 m direct path from a floating transmitter. Relaying around the plants restored contact. | The study used 2.4 GHz XBee radios. It illustrates why a gap in the shoreline can help. It gives no BLE range estimate. |
| [Mohammad et al., BLE water tank test, Fig. 6](https://dergipark.org.tr/en/download/article-file/3064384#page=5) | Their BLE setup lost the signal beyond about 6 cm of water. | Treat a submerged antenna as unavailable. That depth is specific to the test equipment and geometry. |

### How the radio would work

The [nRF52840](https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/keyfeatures_html5.html) and [ESP32-S3](https://documentation.espressif.com/esp32_s3_datasheet_en.pdf#page=63) support [Bluetooth LE Coded PHY](https://www.bluetooth.com/bluetooth-le-primer/). S=8 adds error correction and uses 125 kb/s on air. This costs airtime. Enable coded extended advertising, scanning, connection setup and transfer. Verify the modes on both boards. A connection that switches to coded only after ordinary discovery could miss a distant tag.

The proposed tag briefly advertises about every 10 seconds, allowing a connection request, and sleeps between events. The handheld listens continuously during a search. A fresh identification packet earns a beep even if the reply fails. On an authenticated connection, start copying missing data immediately and offer three-second homing updates for up to ten minutes. Keep discovery available with GPS off. Show time since the last packet. A trend in signal strength can help guide a search, but individual readings fluctuate with [antenna height and animal posture](https://theses.gla.ac.uk/85318/).

Open the [search timing demo](../output/ble-search.html) locally to compare four reception scenarios. In the proposed handheld, make beeps louder as the average of recent signal readings rises. Silence means no fresh packet. Keep the last contact time visible so the operator can tell when guidance went stale.

## A cheap field test

1. Hide a dry, protected tag on a water-filled mock shell 5–10 cm above ground. Try an open path, trees with clear ground, dense wet reeds or brush, and a wooded water's edge. Vary orientation and approach direction. Keep the antenna above water for the main trials.
2. Start disconnected. Walk in blind and record [first beep, repeatable guidance, first acknowledged reply and verified download](search-trials.csv) separately. Compare normal carry height with a raised reader at the same spot. Try a sideways step or a clear gap. If available, repeat with a spare transmitter from the existing system.
3. Separately, start a fresh scan at a measured 100 m. Aim for wake within 60 seconds of starting the scan and an exact copy of the [11,520-byte test log](season-test.bin) within two minutes of first reception in at least 19 of 20 attempts per habitat. Count silence as a failure. Use [range-trials.csv](range-trials.csv) and leave unavailable measurements blank. Compare 1M and coded settings at equal power. Try 50 m and 25 m to find where a failing link becomes useful.
4. Confirm that an interrupted copy resumes on another visit after GPS cutoff. Repeat with the sealed battery-powered mock-up. If BLE falls short, compare [915 MHz LoRa](https://pmc.ncbi.nlm.nih.gov/articles/PMC8540641/) on the same paths with a compatible radio and antenna at each end.

Check [GPS fixes under tree cover](https://www.mdpi.com/1424-2818/11/3/34) separately. A successful download can still contain few usable fixes. Keep failed attempts and record time to fix and position error in [gps-trials.csv](gps-trials.csv).

If reception is intermittent, try a lightweight pole to raise the reader before buying more hardware. A compatible directional 2.4 GHz antenna on the handheld is a later option to test. Neither change adds mass to the animal.
