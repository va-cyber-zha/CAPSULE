# Capsule

Capsule is a network of small battery-powered listening devices that detect and locate illegal logging and hunting in forests and national parks.
It is a senior design project (EE490A/B) at Ilia State University, Tbilisi.

![Main board v3](hardware/Capsule_HW_v3/docs/renders/main_v3_iso.png)

> **Status, 18 December 2026:** the slave board set is drawn. No boards have been ordered and nothing has been measured on a bench or in the field yet. Treat every range, energy and timing figure as an estimate.

## How it works

The prototype is 3 slave capsules on a triangle with 1 master inside it.

1. **Detect.** Each slave listens with one microphone and decides yes or no: was that sound interesting?
2. **Alert.** On a yes, it sends a short message to the master over LoRa, a slow long-range radio.
3. **Collect.** When at least 3 slaves agree, they send their 10 s recordings over Wi-Fi HaLow, a faster radio below 1 GHz.
4. **Locate.** The master compares when the sound reached each slave (TDoA, time difference of arrival). GNSS, satellite positioning, gives every capsule the same clock.
5. **Classify and report.** The master names the sound and sends the result over LTE, the mobile network. The base station only displays it.

## Where things are

| Folder | Contents |
|---|---|
| [`hardware/Capsule_HW_v3`](hardware/Capsule_HW_v3) | **Current design.** KiCad 10 projects: main board v3, LoRa v2, HaLow v2, LTE v2, and the panel |
| [`hardware/old`](hardware/old) | Replaced designs, kept for history. Do not build these |
| [`mechanical`](mechanical) | Enclosure concept from September 2026 (STEP, STL and the script that made it) |
| [`docs/Handover_2026-12-17.pdf`](docs/Handover_2026-12-17.pdf) | Best starting point: decisions in force, open questions, who does what |
| [`docs/communication`](docs/communication) | Links between slaves, master and base station |
| [`docs/audio_and_architecture`](docs/audio_and_architecture) | Sound detection, audio processing, system options |
| [`docs/research`](docs/research) | Our eight research papers |
| [`docs/meetings_and_reports`](docs/meetings_and_reports) | Agendas, progress reports, submitted files |
| [`docs/concept_phase`](docs/concept_phase) | Early concept, when the project was called EarDrop |
| [`docs/notes`](docs/notes) | Working notes. If two notes disagree, the newer one wins |
| [`references`](references) | List of datasheets and papers, with links. The PDFs are not in this repository |

## Opening the boards

1. Install KiCad 10.
2. Open `hardware/Capsule_HW_v3/<board>/<name>.kicad_pro`.
3. Keep the `Capsule_HW_v3` folder structure. All boards share the parts library in `Capsule_HW_v3/lib`.

**Safety: do not plug the old HaLow V0.0.3 board into main board v2 or v3.** Its supply and ground pins are swapped relative to the socket, which shorts the 3.3 V HaLow supply.

## Before ordering any board

- Copy the latest LoRa v2 track changes into the panel, then export the LoRa v2 and panel fabrication files again. The current ones were made before those changes.
- Check the custom rules (`.kicad_dru`) of main v3, LTE v2 and the panel. Their values have no `mm` unit, unlike LoRa v2 and HaLow v2. Run DRC again afterwards.
- Work through the open items in [`01_Review_report.md`](hardware/Capsule_HW_v3/docs/01_Review_report.md). The LTE supply margin comes first.

## Working together

- Pull before you start, and commit small changes with a message that says why.
- Only one person edits a given board at a time. Git cannot merge two people's changes to the same KiCad board.
- Close KiCad before you pull or switch branches.

## Team

Vazha Saginadze, Giorgi Archaia, Giorgi Danelia.
Supervisors: Shota Tsiskaridze, Giorgi Veshapidze.

## Licence

No licence has been chosen yet, so all rights are reserved by the authors.
