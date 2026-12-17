# References

The PDFs belong to their publishers, so they are kept on our own computers and not in this repository.
Use the links, or copy the files into the folders below; Git ignores them.

## Papers (`papers/`)

| File | Source |
|---|---|
| `Hill_2019_AudioMoth_HardwareX.pdf` | Hill et al., "AudioMoth: A low-cost acoustic device for monitoring biodiversity and the environment", HardwareX 6 (2019) e00073, https://doi.org/10.1016/j.ohx.2019.e00073 |
| `Freeland-Haynes_2026_Acoustic_localization_framework.pdf` | "A fully automated framework for acoustic identification and localization of terrestrial wildlife at scale", Communications Biology (2026), https://doi.org/10.1038/s42003-026-09949-5 |
| `Lopatka_2016_Acoustic_event_detection_classification_localization.pdf` | Łopatka, Kotus, Czyżewski, Multimedia Tools and Applications 75 (2016), https://doi.org/10.1007/s11042-015-3105-4 |
| `Boulanger_2026_Multirate_SSM_PDM_arXiv_2608.28472v1.pdf` | Boulanger and Wood, "Multirate State Space Models for End-to-End Processing of Pulse Density Modulated Speech Signals", https://arxiv.org/abs/2608.28472 |
| `ITU-R_P.833-10_Attenuation_in_vegetation.pdf` | ITU-R Recommendation P.833-10 (09/2021), https://www.itu.int/rec/R-REC-P.833 |
| `Aslanov_Acoustic_Event_Detection_thesis.pdf` | Jamal Aslanov, "Acoustic Event Detection", bachelor thesis, Czech Technical University in Prague |

## Datasheets (`datasheets/`)

| File | Note |
|---|---|
| `Ai-Thinker_Ra-01SH-P_Specification_V1.0.0.pdf` | **Wrong variant.** This is the Ra-01SH-P. Our board uses the Ra-01SH, and pins 5 and 11 differ |
| `Quectel_FGH100M_Short-Range_Module_Specification_V1.2.pdf` | HaLow module on our board (two-page overview) |
| `Ai-Thinker_Ra-01SH_Specification_V1.1.pdf` | LoRa module on our board (correct variant). https://docs.ai-thinker.com/en/Ra-01SH/ |
| `Semtech_SX1261-2_Datasheet_Rev2.2.pdf` | LoRa radio chip inside the Ra-01SH: commands, registers, timing. https://www.semtech.com/products/wireless-rf/lora-core/sx1262 |
| `Quectel_FGH100M_Hardware_Design_V1.0.pdf` | HaLow module on our board: pins, SPI wiring, footprint. https://files.seeedstudio.com/products/109990565/quectel_fgh100m_hardware_design_v1-0.pdf |
| `MorseMicro_MM6108_Datasheet_v104.pdf` | HaLow radio chip inside the FGH100M. https://docs.morsemicro.com/datasheets/mm6108-data-sheet |
| `SIMCom_A7672X_Series_Hardware_Design_V1.04.pdf` | LTE module on our board (A7672E). Copy from a distributor: https://mt-system.ru/upload/iblock/262/bmwmccu37yoois96xx8nhft4nav6wso8.pdf |
| `u-blox_MAX-M10S_Datasheet_R08.pdf` | GNSS module, used as an external unit. https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf |
| `u-blox_MAX-M10S_Integration_Manual_R05.pdf` | GNSS wiring, configuration and time pulse. https://content.u-blox.com/sites/default/files/MAX-M10S_IntegrationManual_UBX-20053088.pdf |
| `Skyworks_SE2435L_202412L.pdf` | Earlier option, no longer used |
| `TaiXin_TXW8301_HaLow/` | Alternative HaLow module, drawn but never built. Unofficial English translations |

Still missing: STM32U385, TI TPS54302.

## Course files (`course/`)

EE490A syllabus and the blank progress report template.
