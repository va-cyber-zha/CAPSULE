# Capsule – EE490A Progress Report #1 (draft, 6 Nov 2026)

File: `Capsule_EE490A_Progress_Report_1.docx` (26 pages, built on the course template; cover: Fall 2026, submitted 06/11/2026).
Sources: Design Review 1 deck (6 Nov), Meeting 04/05 records, comms architecture, breakout notes, ITU-R P.833-10, Łopatka 2016, Aslanov 2019.

## Choices made with Vazha (6 Nov)
- Classification runs on the master (base station = UI only).
- Framing: wildlife and park protection only (no airspace/security wording).
- Nothing measured yet: all results reported as simulation, calculation or design.
- Nothing bought yet; budget excluded from the report; BOM lists parts and suppliers without prices.
- Microphone: several MEMS mics to be tested (no part fixed). Power source: left open.
- Gantt chart skipped for now (placeholder in 9.1).
- Meetings 01–03, A-08/A-09, DR1 feedback, supervisor-meeting date and main-board status left as [to fill] placeholders.

## Corrections versus the DR1 deck
- Vegetation loss: P.833 parameter sets give 2.4 GHz about 18–41 dB worse than sub-GHz over 300 m (incl. 8.4 dB free-space difference); deck's 25–35 dB kept as "typical value".
- CIC: Sinc5 with R = 64 needs 31 bits (> 26-bit ADF limit) → Sinc5 R = 16 (21 bits) + reshape filter ÷4 for 48 kHz.
- LoRa alert 51.5 ms = 16-byte payload at SF7/125 kHz/CR4/5.
- Deck slide 5 says "base station classifies" and slide 33 is titled "SIMCom A7672E" on the LoRa board – both should be fixed in the deck.
