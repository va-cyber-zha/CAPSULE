# EarDrop — Inspiration: Forest-Protection Acoustic Devices (Oct 2026 scan)

## Closest to EarDrop (multi-node localization)
- CARACAL (Oxford, Wijers et al. 2021): open-source logger, 4 mics per unit, ~£150/unit. Gunshot test: 7 stations 500 m apart → mean localization error 33.2 ± 15.3 m. Animal calls localized >1 km. Same spacing as EarDrop target (500–700 m), so use it as the benchmark to cite. https://bioacoustics.info/article/caracal-versatile-passive-acoustic-monitoring-tool-wildlife-research-and-conservation · https://www.pcbway.ru/project/shareproject/Caracal_Evo.html
- Uni Kiel thesis: device for detecting and locating dangerous forest sounds (chainsaws, machinery) using arrival-time differences across distributed posts, with backup power. https://macau.uni-kiel.de/receive/macau_mods_00008586
- Low-cost wildlife localization (Wildlife Research 2022): low-cost recorders have lower sensitivity but no loss of localization precision. https://complete.bioone.org/journals/wildlife-research/volume-49/issue-4/WR21089/Acoustic-localisation-of-wildlife-with-low-cost-equipment--lower/10.1071/WR21089.full

## Threat detection in the field
- Rainforest Connection Guardian: solar, in-canopy, real-time chainsaw/gunshot alerts to rangers. https://rfcx.org/guardian
- Huawei + RFCx Nature Guardian. https://panorama.solutions/en/solution/rainforest-connection-huawei-acoustics-biodiversity-monitoring-and-threat-detection
- Gunshot neural network on each recorder + central hub cross-check to reject false positives and locate (ASA). https://acoustics.org/neural-network-helps-detect-gunshots-from-illegal-rainforest-poaching/

## Low-power recorder reference designs
- AudioMoth (Open Acoustic Devices): low-cost, open, power-efficient. https://groupgets.com/products/audiomoth · paper https://ora.ox.ac.uk/objects/uuid:17e01cea-25ff-484d-b8ec-85a8ccc14cd3

## Maker / TinyML builds (on-device chainsaw classification)
- TinyML Forest Ranger: https://www.hackster.io/Salmanfarisvp/tinyml-forest-ranger-illegal-logging-detection-and-alert-c8c2fd
- Tree Saver: https://hackster.io/hoozi/tree-saver-a-real-time-logging-detection-b21991
- Acoustic Guardian: https://www.hackster.io/bhushan-gopala-reddy/acoustic-guardian-26dca2
- TerraSono: https://hackster.io/rishabh-jain5/terrasono-a-sustainable-acoustic-intelligence-system-f56d2f
- Byte Lab smart forest protection: https://www.byte-lab.com/projects/smart-forest-protection-system
- Forest Guardian: https://jpralves.net/post/2021/05/27/forest-guardian.html
- WILDLABS discussion: https://wildlabs.net/node/25061/

## Ideas for EarDrop
1. Benchmark against CARACAL's 33 m error at 500 m spacing.
2. Two-stage detection: a cheap energy/band trigger wakes the MCU, then a small classifier runs (chainsaw, gunshot, vehicle).
3. Cross-node confirmation: the master raises an alert only when at least 2 nodes agree within the TDoA window. This cuts false alarms and gives a fix at the same time.
4. Send events, not audio, over LoRa: timestamp, class, confidence, a short clip on request.
5. Canopy mounting and solar, as in the RFCx Guardian, for the enclosure and demo story.
