"""The four Capsule communication breakout boards (one A3 sheet each, blocks in dashed frames).
Keep-out: the title block occupies x >= 285, y >= 243 on A3."""
import collections
from sch import Sch

R0402 = 'Resistor_SMD:R_0402_1005Metric'
C0402 = 'Capacitor_SMD:C_0402_1005Metric'
L0402 = 'Inductor_SMD:L_0402_1005Metric'
L0201 = 'Inductor_SMD:L_0201_0603Metric'
C0603 = 'Capacitor_SMD:C_0603_1608Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'
C1206 = 'Capacitor_SMD:C_1206_3216Metric'
L0805 = 'Inductor_SMD:L_0805_2012Metric'
LED0603 = 'LED_SMD:LED_0603_1608Metric'
UFL = 'Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical'
MH = 'MountingHole:MountingHole_2.2mm_M2'
TP = 'TestPoint:TestPoint_Pad_D1.0mm'


def HDR(n):
    return f'Connector_PinHeader_2.54mm:PinHeader_2x{n:02d}_P2.54mm_Vertical'


class Refs:
    def __init__(self):
        self.c = collections.Counter()

    def __call__(self, p):
        self.c[p] += 1
        return f'{p}{self.c[p]}'


def header(s, R, n, pinmap, x, y, title):
    j = s.add(f'Connector_Generic:Conn_02x{n:02d}_Odd_Even', R('J'), f'{title} 2x{n:02d} 2.54 mm to main board',
              x, y, 0, HDR(n))
    s.pins(j, pinmap, length=7.62)
    return j


def holes(s, R, x, y, n=2):
    for i in range(n):
        s.add('Mechanical:MountingHole', R('H'), 'M2', x + i * 10.16, y, 0, MH)


def ufl(s, R, net, x, y):
    j = s.add('Connector:Conn_Coaxial', R('J'), 'U.FL -> SMA bulkhead pigtail', x, y, 0, UFL)
    s.stub(j, '1', net)
    s.stub(j, '2', 'GND')
    return j


def tp(s, R, net, label, x, y):
    t = s.add('Connector:TestPoint', R('TP'), label, x, y, 0, TP)
    s.stub(t, '1', net)


# ================================================================= GNSS
def gnss():
    s = Sch('Capsule_GNSS', 'Capsule GNSS breakout (u-blox MAX-M10S)',
            comments=('2x05 2.54 mm header to the main board. Fitted on every capsule.',
                      'TIMEPULSE time-stamps audio; position fixes the capsule location.',
                      'Antenna: U.FL -> IPEX/SMA bulkhead pigtail (enclosure wall).'))
    R = Refs()
    s.rect(15, 15, 100, 125, 'J1  Host connector', 'Unique 2x05 pin-out: cannot go into another slot.')
    header(s, R, 5, {1: '+3V3', 2: 'GND', 3: 'V_BCKP', 4: 'GND', 5: 'GNSS_TXD', 6: 'GNSS_RXD',
                     7: 'GNSS_PPS', 8: 'GNSS_EXTINT', 9: 'GNSS_EN', 10: 'GNSS_RESET_N'}, 55.88, 50.8, 'GNSS')
    s.flag('+3V3', 25.4, 86.36); s.flag('V_BCKP', 50.8, 86.36); s.gndflag(81.28, 83.82)
    s.text('GNSS_TXD = module out (to MCU RX).', 20.32, 101.6)
    s.text('V_BCKP always on (28 uA): hot starts.', 20.32, 106.68)

    s.rect(105, 15, 200, 125, 'U1  Switched 3.3 V', 'Why: MCU powers the receiver only for fixes.')
    u1 = s.add('Power_Management:TPS22917DBV', R('U'), 'TPS22917DBV', 152.4, 45.72)
    s.pins(u1, {1: '+3V3', 2: 'GND', 3: 'GNSS_EN', 4: None, 5: None, 6: '+3V3_GNSS'})
    s.v2('Device:R', R('R'), '100k', 119.38, 80.01, 'GNSS_EN', 'GND', R0402)
    s.decap('+3V3', 132.08, 83.82, [('1uF', C0402)], refs=[R('C')])
    s.decap('+3V3_GNSS', 167.64, 83.82, [('1uF', C0402)], refs=[R('C')])
    s.text('ON pulled low: off until GNSS_EN high.', 109.22, 111.76)

    s.rect(205, 15, 405, 175, 'U2  GNSS receiver', 'VIO_SEL open = 3.3 V I/O. LNA_EN, SDA, SCL unused (UART).')
    u2 = s.add('RF_GPS:MAX-M10S', R('U'), 'MAX-M10S-00B', 297.18, 83.82)
    s.pins(u2, {2: 'GNSS_TXD', 3: 'GNSS_RXD', 4: 'GNSS_PPS', 5: 'GNSS_EXTINT', 6: 'V_BCKP', 7: '+3V3_GNSS',
                8: '+3V3_GNSS', 9: 'GNSS_RESET_N', 1: 'GND', 11: 'GNSS_RF', 13: None, 14: 'GNSS_VCC_RF',
                15: None, 16: None, 17: None, 18: 'GNSS_SAFEBOOT'})
    s.decap('+3V3_GNSS', 223.52, 132.08, ['10uF', ('100nF', C0402)], refs=[R('C'), R('C')], fp=C0603, pitch=10.16)
    s.decap('V_BCKP', 274.32, 132.08, [('100nF', C0402)], refs=[R('C')], pitch=10.16)
    tp(s, R, 'GNSS_SAFEBOOT', 'SAFEBOOT_N', 340.36, 129.54)
    tp(s, R, 'GNSS_PPS', 'PPS', 360.68, 129.54)
    s.text('1 PPS (30 ns RMS) -> MCU timer capture: latches the audio sample counter.', 210.82, 162.56)

    s.rect(15, 180, 280, 285, 'RF  Antenna feed (50 ohm)', 'Pi pads C6/C8 not fitted. C7 blocks DC from the bias option.')
    s.label('GNSS_RF', 38.1, 210.82, (-1, 0))
    end = s.chain((38.1, 210.82), [('g', 'Device:C', R('C'), 'DNP', C0402, True),
                                     ('s', 'Device:C', R('C'), '47pF', C0402, False),
                                     ('g', 'Device:C', R('C'), 'DNP', C0402, True), ('w', 5.08)])
    s.label('GNSS_ANT', end[0], end[1], (1, 0))
    ufl(s, R, 'GNSS_ANT', 119.38, 210.82)
    s.v2('Device:R', R('R'), '10R', 172.72, 205.74, 'GNSS_VCC_RF', 'GNSS_BIAS', R0402, dnp=True)
    s.v2('Device:L', R('L'), '27nH', 172.72, 241.3, 'GNSS_BIAS', 'GNSS_ANT', L0402, dnp=True)
    s.text('R2 + L1 (not fitted): bias for an active antenna only.', 185.42, 218.44)
    s.text('Check VCC_RF current limit (integration manual) first.', 185.42, 223.52)
    holes(s, R, 238.76, 266.7)
    return s


# ================================================================= LoRa
def lora():
    s = Sch('Capsule_LoRa', 'Capsule LoRa breakout (SX1262 + SKY66423, 868 MHz, +27 dBm)',
            comments=('2x08 2.54 mm header to the main board.',
                      'SX1262 -> Johanson IPD -> SKY66423 FEM -> harmonic filter -> U.FL.',
                      'FEM values: Skyworks SKY66423-11 EVB, 868 MHz BOM (Table 10).'))
    R = Refs()
    s.rect(15, 15, 95, 140, 'J1  Host connector', 'Unique 2x08. VBAT feeds the FEM only.')
    header(s, R, 8, {1: 'VBAT', 2: 'VBAT', 3: 'GND', 4: 'GND', 5: '+3V3', 6: 'GND', 7: 'LORA_SCK', 8: 'LORA_MOSI',
                     9: 'LORA_MISO', 10: 'LORA_NSS', 11: 'LORA_NRESET', 12: 'LORA_BUSY', 13: 'LORA_DIO1', 14: 'GND',
                     15: 'FEM_CSD', 16: 'FEM_CPS'}, 50.8, 50.8, 'LoRa')
    s.flag('+3V3', 22.86, 96.52); s.flag('VBAT', 45.72, 96.52); s.gndflag(76.2, 93.98)
    s.text('CSD/CPS: MCU GPIOs. CTX: SX1262 DIO2', 20.32, 116.84)
    s.text('(SetDio2AsRfSwitchCtrl).', 20.32, 121.92)

    s.rect(100, 15, 280, 140, 'U1  SX1262 transceiver', 'DC-DC mode. TCXO 1.8 V from DIO3 (SetDIO3AsTcxoCtrl).')
    u1 = s.add('Capsule_RF:SX1262', R('U'), 'SX1262IMLTRT', 147.32, 63.5)
    s.pins(u1, {10: '+3V3', 1: '+3V3', 11: '+3V3', 9: 'LORA_DCC', 7: 'LORA_VREG', 3: 'TCXO_XTA', 4: None, 6: 'TCXO_VCC',
                2: 'GND', 19: 'LORA_NSS', 18: 'LORA_SCK', 17: 'LORA_MOSI', 16: 'LORA_MISO', 15: 'LORA_NRESET',
                14: 'LORA_BUSY', 13: 'LORA_DIO1', 12: 'FEM_CTX', 23: 'LORA_RFO', 24: 'LORA_VRPA', 21: 'LORA_RFI_P',
                22: 'LORA_RFI_N'})
    s.h2('Device:L', R('L'), '15uH', 228.6, 30.48, 'LORA_DCC', 'LORA_VREG', L0805)
    s.decap('LORA_VREG', 213.36, 43.18, ['470nF'], refs=[R('C')], fp=C0402)
    s.h2('Device:L', R('L'), '47nH', 228.6, 63.5, 'LORA_VRPA', 'LORA_RFO', L0402)
    s.decap('LORA_VRPA', 213.36, 76.2, [('47pF', C0402), '1uF'], refs=[R('C'), R('C')], fp=C0402, pitch=10.16)
    s.decap('+3V3', 110.49, 99.06, ['10uF', ('100nF', C0402), ('100nF', C0402)], refs=[R('C'), R('C'), R('C')],
            fp=C0603, pitch=7.62)
    y1 = s.add('Capsule_RF:TCXO_4pin', R('Y'), '32 MHz TCXO 1.8 V (TG2016SMN)', 185.42, 104.14)
    s.pins(y1, {4: 'TCXO_VCC', 1: 'GND', 3: 'TCXO_OUT', 2: 'GND'})
    s.decap('TCXO_VCC', 110.49, 121.92, [('100nF', C0402)], refs=[R('C')])
    s.label('TCXO_OUT', 218.44, 114.3, (-1, 0))
    end = s.chain((218.44, 114.3), [('s', 'Device:R', R('R'), '220R', R0402, False),
                                      ('s', 'Device:C', R('C'), '10pF', C0402, False)])
    s.label('TCXO_XTA', end[0], end[1], (1, 0))
    s.text('Verify L2 47 nH, C2 47 pF, C3 1 uF (VR_PA) and R1 220R + C8 10 pF (XTA) vs Semtech ref.', 104.14, 132.08)

    s.rect(285, 15, 405, 140, 'FL1  Match + balun + filter', 'Johanson IPD. C9 blocks the VR_PA DC on RFO.')
    fl = s.add('Capsule_RF:0900FM15K0039', R('FL'), '0900FM15K0039001E', 337.82, 50.8)
    s.pins(fl, {1: 'LORA_RFO', 4: 'LORA_RFI_P', 3: 'LORA_RFI_N', 8: 'IPD_TX', 6: 'FEM_RX', 2: 'GND'})
    s.h2('Device:C', R('C'), '100pF', 342.9, 99.06, 'IPD_TX', 'FEM_TX', C0402)
    s.text('SW_RFO -> FEM TX, SW_RFI <- FEM RX.', 289.56, 119.38)

    s.rect(15, 145, 175, 238, 'U2  SKY66423-11 FEM', 'Sleep CSD=0. RX: CSD=1 CTX=0. TX: CTX=1, CPS=1 PA / 0 bypass.')
    u2 = s.add('Capsule_RF:SKY66423-11', R('U'), 'SKY66423-11', 81.28, 177.8)
    s.pins(u2, {1: 'FEM_TX', 3: None, 2: 'FEM_RX', 4: 'FEM_CSD', 5: 'FEM_CPS', 6: 'FEM_CTX', 10: 'GND',
                15: 'FEM_VCC0', 16: 'FEM_VCC1', 13: 'FEM_PAOUT', 11: 'FEM_TXIN', 9: 'FEM_ANT', 8: 'FEM_RXFLT',
                7: 'FEM_LNAIN', 14: None})
    for i, n in enumerate(('FEM_CSD', 'FEM_CPS', 'FEM_CTX')):
        s.v2('Device:R', R('R'), '100k', 25.4 + i * 10.16, 210.82, n, 'GND', R0402)
    s.h2('Device:R', R('R'), '0R', 127.0, 215.9, 'FEM_RXFLT', 'FEM_LNAIN', R0402)
    s.text('R6: RX_FLT-LNA_IN (pads for a SAW).', 104.14, 226.06)

    s.rect(180, 145, 405, 238, 'FEM supply + PA output match', 'EVB parts (EVB ref): R5 (FB1), C14/C15 (C2/C5), L3 (L2), L4 (L1), C12/C13 (C18/C3), C11 (C4).')
    s.h2('Device:FerriteBead', R('FB'), 'BLM21PG221 2A', 198.12, 160.02, 'VBAT', 'VBAT_FEM', L0805)
    s.decap('VBAT_FEM', 236.22, 160.02, ['22uF', '4.7uF', ('1nF', C0402), ('33pF', C0402)],
            refs=[R('C'), R('C'), R('C'), R('C')], fp=C0805, pitch=10.16)
    s.h2('Device:R', R('R'), '0R', 198.12, 185.42, 'VBAT_FEM', 'FEM_VCC0', R0402)
    s.decap('FEM_VCC0', 236.22, 185.42, [('10nF', C0402), ('82pF', C0402)], refs=[R('C'), R('C')], pitch=10.16)
    s.h2('Device:L', R('L'), '0.6nH', 297.18, 185.42, 'FEM_VCC0', 'FEM_VCC1', L0201)
    s.flag('FEM_VCC0', 335.28, 185.42); s.flag('FEM_VCC1', 365.76, 185.42)
    s.h2('Device:L', R('L'), '6.8nH', 198.12, 210.82, 'VBAT_FEM', 'FEM_PAOUT', L0402)
    s.label('FEM_PAOUT', 246.38, 210.82, (-1, 0))
    end = s.chain((246.38, 210.82), [('s', 'Device:L', R('L'), '2.7nH', L0402, False),
                                       ('g', 'Device:C', R('C'), '10pF', C0402, False),
                                       ('g', 'Device:C', R('C'), 'DNP', C0402, True),
                                       ('s', 'Device:L', R('L'), '7.5nH', L0402, False),
                                       ('g', 'Device:C', R('C'), '2.4pF', C0402, False), ('w', 2.54)])
    s.label('FEM_TXIN', end[0], end[1], (1, 0))

    s.rect(15, 243, 280, 285, 'Harmonic filter + antenna', 'L7||C20 trap (EVB L5||C14), C21 shunt, L8 series. C19/C22 not fitted.')
    s.label('FEM_ANT', 35.56, 255.27, (-1, 0))
    end = s.chain((35.56, 255.27), [('g', 'Device:C', R('C'), 'DNP', C0402, True),
                                      ('p', ('Device:L', R('L'), '5.6nH', L0402, False), ('Device:C', R('C'), '1.5pF', C0402, False)),
                                      ('g', 'Device:C', R('C'), '2.2pF', C0402, False),
                                      ('s', 'Device:L', R('L'), '5.6nH', L0402, False),
                                      ('g', 'Device:C', R('C'), 'DNP', C0402, True), ('w', 5.08)])
    s.label('LORA_ANT', end[0], end[1], (1, 0))
    ufl(s, R, 'LORA_ANT', 152.4, 255.27)
    s.text('Set SX1262 RFO so the FEM input is ~0 dBm (29 dB gain -> +27 dBm).', 190.5, 252.73)
    s.text('Band P 869.40-869.65 MHz: 500 mW e.r.p., 10 % duty.', 190.5, 257.81)
    holes(s, R, 254.0, 274.32)
    return s


# ================================================================= HaLow
def halow():
    s = Sch('Capsule_HaLow', 'Capsule Wi-Fi HaLow breakout (Quectel FGH100M, SPI)',
            comments=('2x09 2.54 mm header to the main board. Powered only while HALOW_EN = 1.',
                      'Use FGH100MABMD (21 dBm, up to 8 MHz, 32.5 Mbit/s). AAMD (CE): 1 MHz only.',
                      'Module has its own PA (VDD_FEM): no external FEM.'))
    R = Refs()
    s.rect(15, 15, 95, 140, 'J1  Host connector', 'Unique 2x09. GND between the SPI lines.')
    header(s, R, 9, {1: 'VBAT', 2: 'VBAT', 3: 'GND', 4: 'GND', 5: 'HALOW_EN', 6: 'GND', 7: 'HALOW_SCK', 8: 'GND',
                     9: 'HALOW_MOSI', 10: 'HALOW_MISO', 11: 'HALOW_CS', 12: 'HALOW_INT', 13: 'HALOW_RESET_N',
                     14: 'HALOW_WAKE', 15: 'HALOW_BUSY', 16: 'GND', 17: 'GND', 18: 'GND'}, 50.8, 53.34, 'HaLow')
    s.flag('VBAT', 27.94, 99.06); s.gndflag(76.2, 96.52)
    s.text('Host keeps SPI/control lines low or Hi-Z', 20.32, 116.84)
    s.text('while HALOW_EN = 0 (module I/O unpowered).', 20.32, 121.92)

    s.rect(100, 15, 230, 140, 'U1  3.3 V buck-boost', 'Why: VBAT 2.5-3.65 V; module needs 3.0-3.6 V, 1.5 A capable.')
    u1 = s.add('Regulator_Switching:TPS63001', R('U'), 'TPS63001DRC', 165.1, 53.34)
    s.pins(u1, {5: 'VBAT', 8: 'HALOW_VINA', 6: 'HALOW_EN', 7: 'GND', 4: 'HALOW_L1', 2: 'HALOW_L2', 1: '+3V3_HALOW',
                10: '+3V3_HALOW', 3: 'GND', 9: 'GND'})
    s.h2('Device:L', R('L'), '2.2uH', 210.82, 88.9, 'HALOW_L1', 'HALOW_L2', 'Inductor_SMD:L_Taiyo-Yuden_NR-30xx')
    s.h2('Device:R', R('R'), '100R', 124.46, 88.9, 'VBAT', 'HALOW_VINA', R0402)
    s.decap('HALOW_VINA', 124.46, 101.6, [('100nF', C0402)], refs=[R('C')])
    s.flag('HALOW_VINA', 147.32, 101.6)
    s.v2('Device:R', R('R'), '100k', 170.18, 101.6, 'HALOW_EN', 'GND', R0402)
    s.decap('VBAT', 116.84, 119.38, ['10uF', '10uF'], refs=[R('C'), R('C')], fp=C0805, pitch=7.62)
    s.decap('+3V3_HALOW', 160.02, 119.38, ['10uF', '10uF', ('47uF', C1206)], refs=[R('C'), R('C'), R('C')], fp=C0805, pitch=7.62)

    s.rect(15, 145, 230, 238, 'SPI series + pull resistors', 'Pull-ups 10k to VDDIO (Quectel: 10-100k on CMD, D0-D3).')
    for i, (a, b) in enumerate((('HALOW_SCK', 'HALOW_SPI_CLK'), ('HALOW_MOSI', 'HALOW_SPI_MOSI'), ('HALOW_MISO', 'HALOW_SPI_MISO'))):
        s.h2('Device:R', R('R'), '22R', 50.8, 160.02 + i * 10.16, a, b, R0402)
    for i, n in enumerate(('HALOW_SPI_MOSI', 'HALOW_SPI_MISO', 'HALOW_INT', 'HALOW_D2', 'HALOW_CS')):
        s.v2('Device:R', R('R'), '10k', 104.14 + i * 10.16, 172.72, '+3V3_HALOW', n, R0402)
    for i, n in enumerate(('HALOW_RESET_N', 'HALOW_WAKE', 'HALOW_TDO', 'HALOW_TRST')):
        s.v2('Device:R', R('R'), '10k', 167.64 + i * 10.16, 172.72, n, 'GND', R0402)
    s.text('22R at the source side damps SPI edges (up to 40 MHz).', 20.32, 210.82)
    s.text('RESET_N pulled low: held in reset until the MCU drives it high.', 20.32, 215.9)

    s.rect(235, 15, 405, 238, 'U2  FGH100M (SPI mode)', 'SPI on SDIO pins: CLK, CMD=MOSI, D0=MISO, D3=CS, D1=INT. Confirm with Quectel.')
    u2 = s.add('Capsule_RF:FGH100M', R('U'), 'FGH100MABMD', 320.04, 88.9)
    m = {17: '+3V3_HALOW', 4: '+3V3_HALOW', 22: '+3V3_HALOW', 8: 'HALOW_RESET_N', 6: 'HALOW_WAKE', 10: 'HALOW_BUSY',
         32: 'HALOW_TDO', 35: 'HALOW_TRST', 1: 'GND', 24: 'HALOW_SPI_CLK', 23: 'HALOW_SPI_MOSI', 25: 'HALOW_SPI_MISO',
         20: 'HALOW_CS', 26: 'HALOW_INT', 19: 'HALOW_D2', 40: 'HALOW_RF'}
    m.update({n: None for n in (11, 12, 13, 14, 15, 16, 30, 29, 28, 27, 9, 37, 33, 34, 36)})
    s.pins(u2, m)
    s.decap('+3V3_HALOW', 254.0, 165.1, [('1uF', C0402), ('100nF', C0402), ('1uF', C0402), ('100nF', C0402), ('100nF', C0402)],
            refs=[R('C') for _ in range(5)], pitch=10.16)
    s.text('1u+100n at VBAT, 1u+100n at VDD_FEM, 100n at VDDIO. 47 uF bulk at U1.', 240.03, 185.42)

    s.rect(15, 243, 280, 285, 'RF  Antenna feed (50 ohm)', 'Quectel ref: 0R + pi pads + TVS (TVS and pi not fitted).')
    s.label('HALOW_RF', 38.1, 255.27, (-1, 0))
    end = s.chain((38.1, 255.27), [('g', 'Device:C', R('C'), 'DNP', C0402, True),
                                     ('s', 'Device:R', R('R'), '0R', R0402, False),
                                     ('g', 'Device:C', R('C'), 'DNP', C0402, True),
                                     ('g', 'Device:D_TVS', R('D'), 'TVS <0.05pF', 'Diode_SMD:D_0402_1005Metric', True, 270),
                                     ('w', 5.08)])
    s.label('HALOW_ANT', end[0], end[1], (1, 0))
    ufl(s, R, 'HALOW_ANT', 139.7, 255.27)
    s.text('Antenna 850-950 MHz, 50 ohm, VSWR <= 2, ~1 dBi.', 160.02, 252.73)
    s.text('Keep 3 mm between the module and other parts.', 160.02, 257.81)
    holes(s, R, 241.3, 270.51)
    return s


# ================================================================= LTE
def lte():
    s = Sch('Capsule_LTE', 'Capsule LTE breakout (SIMCom A7672E, LTE Cat 1 + GSM)',
            comments=('2x10 2.54 mm header to the main board. Fitted on masters only.',
                      'TPS61022 3.82 V boost; EN low = output disconnected (modem off).',
                      'Module I/O is 1.8 V: TXS0104E translators to the 3.3 V host.'))
    R = Refs()
    s.rect(15, 15, 90, 125, 'J1  Host connector', 'Unique 2x10. 3 x VBAT for 2 A GSM bursts.')
    header(s, R, 10, {1: 'VBAT', 2: 'VBAT', 3: 'VBAT', 4: 'GND', 5: 'GND', 6: 'GND', 7: '+3V3', 8: 'GND', 9: 'LTE_EN',
                      10: 'LTE_PWRKEY', 11: 'LTE_TXD', 12: 'LTE_RXD', 13: 'LTE_RTS', 14: 'LTE_CTS', 15: 'LTE_DTR',
                      16: 'LTE_RI', 17: 'LTE_STATUS', 18: 'LTE_RESET', 19: 'GND', 20: 'GND'}, 45.72, 48.26, 'LTE')
    s.flag('VBAT', 22.86, 91.44); s.flag('+3V3', 43.18, 91.44); s.gndflag(71.12, 88.9)
    s.text('LTE_TXD = modem out (to MCU RX).', 20.32, 104.14)
    s.text('PWRKEY/RESET: MCU high = pressed.', 20.32, 109.22)

    s.rect(95, 15, 215, 125, 'U1  3.82 V boost', 'Vout = 0.6 V x (1 + 536k/100k) = 3.82 V. MODE low = auto PFM.')
    u1 = s.add('Converter_DCDC:TPS61022', R('U'), 'TPS61022RWU', 152.4, 45.72)
    s.pins(u1, {7: 'VBAT', 5: 'LTE_EN', 6: 'GND', 2: 'LTE_SW', 3: 'VBAT_LTE', 4: 'LTE_FB', 1: 'GND'})
    s.h2('Device:L', R('L'), '1uH XAL4020', 116.84, 76.2, 'VBAT', 'LTE_SW', 'Inductor_SMD:L_Coilcraft_XAL4020-XXX')
    s.v2('Device:R', R('R'), '536k 1%', 185.42, 73.66, 'VBAT_LTE', 'LTE_FB', R0402)
    s.v2('Device:R', R('R'), '100k 1%', 203.2, 73.66, 'LTE_FB', 'GND', R0402)
    s.v2('Device:R', R('R'), '100k', 149.86, 76.2, 'LTE_EN', 'GND', R0402)
    s.decap('VBAT', 106.68, 93.98, ['22uF', '22uF', ('100nF', C0402)], refs=[R('C'), R('C'), R('C')], fp=C0805, pitch=7.62)
    caps = s.decap('VBAT_LTE', 144.78, 93.98, [('220uF polymer', 'Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D'),
                                               '22uF', '22uF', '22uF'], refs=[R('C') for _ in range(4)], fp=C0805, pitch=10.16)
    s.junction(185.42, 93.98)
    s.wire((185.42, 93.98), (195.58, 93.98))
    s.shunt('Device:D_TVS', R('D'), 'TVS 5V0', 195.58, 93.98, 'Diode_SMD:D_SOD-523', r=270)
    s.text('Why: modem needs 3.4-4.2 V; cells sag to ~3 V. >= 300 uF bulk.', 99.06, 116.84)

    s.rect(220, 15, 405, 175, 'U2  A7672E modem', 'Unused pads (audio, LCD, camera, USIM2, GNSS) open. AT+CVAUXS=0.')
    u2 = s.add('Capsule_RF:A7672E', R('U'), 'A7672E-LASE', 307.34, 81.28)
    s.pins(u2, {55: 'VBAT_LTE', 56: 'VBAT_LTE', 57: 'VBAT_LTE', 15: 'LTE_1V8', 24: 'LTE_VBUS', 1: 'LTE_PWRKEY_N',
                16: 'LTE_RESET_N', 66: 'LTE_STATUS_1V8', 52: 'LTE_NETLIGHT', 6: 'LTE_USB_BOOT', 27: 'LTE_USB_DP',
                28: 'LTE_USB_DM', 51: None, 2: 'GND', 9: 'LTE_TXD_1V8', 10: 'LTE_RXD_1V8', 8: 'LTE_RTS_1V8',
                7: 'LTE_CTS_1V8', 3: 'LTE_DTR_1V8', 4: 'LTE_RI_1V8', 23: 'LTE_LOG_TX', 22: 'LTE_LOG_RX',
                30: 'SIM_VDD', 33: 'SIM_RST_M', 32: 'SIM_CLK_M', 31: 'SIM_DATA_M', 34: None, 60: 'LTE_RF', 90: None, 93: None})
    s.decap('VBAT_LTE', 233.68, 144.78, [('1uF', C0402), ('100nF', C0402), ('33pF', C0402), ('10pF', C0402)],
            refs=[R('C') for _ in range(4)], pitch=10.16)
    tp(s, R, 'LTE_LOG_TX', 'LOG_TX', 307.34, 142.24)
    tp(s, R, 'LTE_LOG_RX', 'LOG_RX', 325.12, 142.24)
    tp(s, R, 'VBAT_LTE', 'VBAT_LTE', 342.9, 142.24)
    s.text('Decoupling per SIMCom: 10p/33p/100n/1u at the VBAT pads.', 226.06, 165.1)

    s.rect(15, 130, 90, 238, 'Q1/Q2  Key drivers', 'Open collector; module has pull-ups.')
    for i, (inp, out) in enumerate((('LTE_PWRKEY', 'LTE_PWRKEY_N'), ('LTE_RESET', 'LTE_RESET_N'))):
        y = 160.02 + i * 45.72
        q = s.add('Transistor_BJT:MMBT3904', R('Q'), 'MMBT3904', 66.04, y)
        s.stub(q, '3', out); s.stub(q, '2', 'GND'); s.stub(q, '1', f'{inp}_B')
        s.h2('Device:R', R('R'), '4.7k', 33.02, y + 15.24, inp, f'{inp}_B', R0402)
        s.v2('Device:R', R('R'), '47k', 76.2, y + 22.86, f'{inp}_B', 'GND', R0402)

    s.rect(95, 130, 215, 238, 'U3/U4  1.8 V <-> 3.3 V', 'TXS0104E, OE = VDD_1V8: Hi-Z while the modem is off.')
    u3 = s.add('Logic_LevelTranslator:TXS0104EPW', R('U'), 'TXS0104EPW', 124.46, 170.18)
    s.pins(u3, {1: 'LTE_1V8', 14: '+3V3', 8: 'LTE_1V8', 7: 'GND', 2: 'LTE_TXD_1V8', 3: 'LTE_RXD_1V8', 4: 'LTE_RTS_1V8',
                5: 'LTE_CTS_1V8', 13: 'LTE_TXD', 12: 'LTE_RXD', 11: 'LTE_RTS', 10: 'LTE_CTS', 6: None, 9: None})
    u4 = s.add('Logic_LevelTranslator:TXS0104EPW', R('U'), 'TXS0104EPW', 182.88, 170.18)
    s.pins(u4, {1: 'LTE_1V8', 14: '+3V3', 8: 'LTE_1V8', 7: 'GND', 2: 'LTE_DTR_1V8', 3: 'LTE_RI_1V8', 4: 'LTE_STATUS_1V8',
                5: 'LTE_SPARE_1V8', 13: 'LTE_DTR', 12: 'LTE_RI', 11: 'LTE_STATUS', 10: None, 6: None, 9: None})
    s.v2('Device:R', R('R'), '10k', 205.74, 205.74, 'LTE_SPARE_1V8', 'GND', R0402)
    s.decap('LTE_1V8', 104.14, 215.9, [('100nF', C0402), ('100nF', C0402)], refs=[R('C'), R('C')], pitch=10.16)
    s.decap('+3V3', 154.94, 215.9, [('100nF', C0402), ('100nF', C0402)], refs=[R('C'), R('C')], pitch=10.16)

    s.rect(220, 180, 405, 238, 'SIM  Nano-SIM + ESD', '22R series, SRV05-4 at the holder.')
    sim = s.add('Connector:SIM_Card_Shielded', R('J'), 'Nano-SIM SIM8060', 386.08, 203.2, 0,
                'Connector_Card:nanoSIM_GCT_SIM8060-6-0-14-00')
    s.pins(sim, {1: 'SIM_VDD', 2: 'SIM_RST', 3: 'SIM_CLK', 5: 'GND', 6: None, 7: 'SIM_DATA', 'SH': 'GND'})
    for i, (a, b) in enumerate((('SIM_RST_M', 'SIM_RST'), ('SIM_CLK_M', 'SIM_CLK'), ('SIM_DATA_M', 'SIM_DATA'))):
        s.h2('Device:R', R('R'), '22R', 248.92, 193.04 + i * 10.16, a, b, R0402)
    esd = s.add('Power_Protection:SRV05-4', R('U'), 'SRV05-4', 317.5, 208.28)
    s.pins(esd, {1: 'SIM_RST', 3: 'SIM_CLK', 4: 'SIM_DATA', 6: None, 5: 'SIM_VDD', 2: 'GND'})
    s.decap('SIM_VDD', 236.22, 228.6, [('100nF', C0402), ('33pF', C0402)], refs=[R('C'), R('C')], pitch=10.16)

    s.rect(15, 243, 280, 285, 'USB/boot, NET LED, antenna', 'J4: bridge 5-6 at power-on = USB download.')
    usb = s.add('Connector_Generic:Conn_02x03_Odd_Even', R('J'), 'USB/boot 2x03 1.27mm', 43.18, 262.89, 0,
                'Connector_PinHeader_1.27mm:PinHeader_2x03_P1.27mm_Vertical')
    s.pins(usb, {1: 'LTE_VBUS', 2: 'GND', 3: 'LTE_USB_DP', 4: 'LTE_USB_DM', 5: 'LTE_USB_BOOT', 6: 'GND'})
    q = s.add('Transistor_BJT:MMBT3904', R('Q'), 'MMBT3904', 116.84, 264.16)
    s.stub(q, '1', 'LTE_NET_B'); s.stub(q, '2', 'GND'); s.stub(q, '3', 'LTE_LED_K')
    s.h2('Device:R', R('R'), '4.7k', 91.44, 274.32, 'LTE_NETLIGHT', 'LTE_NET_B', R0402)
    led = s.add('Device:LED', R('D'), 'NET green', 142.24, 254.0, 0, LED0603)
    s.stub(led, '1', 'LTE_LED_K'); s.stub(led, '2', 'LTE_LED_A')
    s.v2('Device:R', R('R'), '1k', 160.02, 266.7, '+3V3', 'LTE_LED_A', R0402)
    s.label('LTE_RF', 182.88, 255.27, (-1, 0))
    end = s.chain((182.88, 255.27), [('g', 'Device:C', R('C'), 'DNP', C0402, True),
                                       ('s', 'Device:R', R('R'), '0R', R0402, False),
                                       ('g', 'Device:C', R('C'), 'DNP', C0402, True), ('w', 2.54)])
    s.label('LTE_ANT', end[0], end[1], (1, 0))
    ufl(s, R, 'LTE_ANT', 251.46, 255.27)
    holes(s, R, 238.76, 276.86)
    return s


BOARDS = {'GNSS': gnss, 'LoRa': lora, 'HaLow': halow, 'LTE': lte}
