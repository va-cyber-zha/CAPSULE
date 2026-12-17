"""Builds the project library Capsule_RF (symbols + footprints) for the four comms breakouts."""
import math, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from sexpr import Sym as S, dump, parse, find, findall

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Capsule_Comms_Breakouts', 'lib'))
EE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'ee'))

G = 2.54


def eff(hide=False, size=1.27, justify=None):
    e = [S('effects'), [S('font'), [S('size'), size, size]]]
    if justify:
        e.append([S('justify'), S(justify)])
    if hide:
        e.append([S('hide'), S('yes')])
    return e


def prop(name, val, x=0.0, y=0.0, hide=False, justify=None):
    return [S('property'), name, val, [S('at'), x, y, 0], eff(hide, justify=justify)]


def make_symbol(name, left, right, ref='U', fp='', value=None, desc='', ds='', bottom=None):
    """left/right: list of (number, pinname, type) or None for a gap.
    Pins with the same name listed as a tuple of numbers are stacked."""
    rows = max(len(left), len(right))
    def tw(lst):
        return max([len(p[1]) for p in lst if p] + [1])
    half = G * math.ceil((tw(left) + tw(right)) * 0.42 + 1.5) / 2
    half = G * math.ceil(half / G)
    top = G * math.ceil((rows - 1) / 2)
    bot = top - (rows - 1) * G
    pins = []
    def add(lst, side):
        for i, p in enumerate(lst):
            if not p:
                continue
            nums, pname, ptype = p
            if isinstance(nums, (str, int)):
                nums = [nums]
            y = top - i * G
            x = -half - G if side == 'L' else half + G
            ang = 0 if side == 'L' else 180
            for k, n in enumerate(nums):
                t = ptype if k == 0 else 'passive'
                pin = [S('pin'), S(t), S('line'), [S('at'), x, y, ang], [S('length'), G],
                       [S('name'), pname, eff()], [S('number'), str(n), eff()]]
                pins.append(pin)
    add(left, 'L')
    add(right, 'R')
    body = [S('rectangle'), [S('start'), -half, top + G], [S('end'), half, bot - G],
            [S('stroke'), [S('width'), 0.254], [S('type'), S('default')]], [S('fill'), [S('type'), S('background')]]]
    sym = [S('symbol'), name, [S('exclude_from_sim'), S('no')], [S('in_bom'), S('yes')], [S('on_board'), S('yes')],
           prop('Reference', ref, -half, top + G + 1.27, justify='left'),
           prop('Value', value or name, -half, bot - G - 1.27, justify='left'),
           prop('Footprint', fp, 0, 0, hide=True),
           prop('Datasheet', ds, 0, 0, hide=True),
           prop('Description', desc, 0, 0, hide=True),
           [S('symbol'), f'{name}_0_1', body],
           [S('symbol'), f'{name}_1_1'] + pins,
           [S('embedded_fonts'), S('no')]]
    return sym


GND = 'power_in'


def symbols():
    out = []
    out.append(make_symbol('SX1262', [
        (10, 'VBAT', 'power_in'), (1, 'VDD_IN', 'power_in'), (11, 'VBAT_IO', 'power_in'), None,
        (9, 'DCC_SW', 'passive'), (7, 'VREG', 'power_out'), None,
        (3, 'XTA', 'input'), (4, 'XTB', 'passive'), (6, 'DIO3', 'power_out'), None,
        ((2, 5, 8, 20, 25), 'GND', GND)],
        [(19, 'NSS', 'input'), (18, 'SCK', 'input'), (17, 'MOSI', 'input'), (16, 'MISO', 'output'),
         (15, 'NRESET', 'input'), (14, 'BUSY', 'output'), (13, 'DIO1', 'bidirectional'), (12, 'DIO2', 'bidirectional'), None,
         (23, 'RFO', 'passive'), (24, 'VR_PA', 'power_out'), (21, 'RFI_P', 'passive'), (22, 'RFI_N', 'passive')],
        fp='Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm_EP2.6x2.6mm', desc='Semtech SX1262 sub-GHz LoRa transceiver',
        ds='https://www.semtech.com/products/wireless-rf/lora-connect/sx1262'))
    out.append(make_symbol('SKY66423-11', [
        (1, 'TX', 'passive'), (3, 'TX_ALT', 'passive'), (2, 'RX', 'passive'), None,
        (4, 'CSD', 'input'), (5, 'CPS', 'input'), (6, 'CTX', 'input'), None,
        ((10, 12, 17), 'GND', GND)],
        [(15, 'VCC0', 'power_in'), (16, 'VCC1', 'power_in'), (13, 'PA_OUT', 'passive'), (11, 'TX_IN', 'passive'), None,
         (9, 'ANT', 'passive'), (8, 'RX_FLT', 'passive'), (7, 'LNA_IN', 'passive'), (14, 'NC', 'no_connect')],
        fp='Package_DFN_QFN:QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm', desc='Skyworks 860-930 MHz FEM, +27 dBm PA, LNA',
        ds='https://www.skyworksinc.com/Products/Front-end-Modules/SKY66423-11'))
    out.append(make_symbol('0900FM15K0039', [
        (1, 'RFO', 'passive'), (4, 'RFI_P', 'passive'), (3, 'RFI_N', 'passive')],
        [(8, 'SW_RFO', 'passive'), (6, 'SW_RFI', 'passive'), ((2, 5, 7, 9, 10), 'GND', 'passive')],
        ref='FL', fp='Capsule_RF:Johanson_IPD_0805_10pad', desc='Johanson 862-928 MHz impedance-matched filter/balun for SX126x',
        ds='https://www.johansontechnology.com/docs/4916/IPD-0900FM15K0039001E_7S2pKx8.pdf'))
    out.append(make_symbol('TCXO_4pin', [(4, 'VCC', 'power_in'), (1, 'NC/GND', 'passive')],
                           [(3, 'OUT', 'output'), (2, 'GND', 'power_in')],
                           ref='Y', fp='Oscillator:Oscillator_SMD_SiT_PQFN-4Pin_2.0x1.6mm',
                           desc='32 MHz TCXO, clipped sine, 2016, e.g. Epson TG2016SMN'))
    gpios = [(11, 'GPIO1'), (12, 'GPIO2'), (13, 'GPIO3'), (14, 'GPIO4'), (15, 'GPIO5'), (16, 'GPIO6'),
             (30, 'GPIO7'), (29, 'GPIO8'), (28, 'GPIO9'), (27, 'GPIO10'), (9, 'RESERVED'), (37, 'RESERVED')]
    out.append(make_symbol('FGH100M', [
        (17, 'VBAT', 'power_in'), (4, 'VDD_FEM', 'power_in'), (22, 'VDDIO', 'power_in'), None,
        (8, 'RESET_N', 'input'), (6, 'WAKEUP_IN', 'input'), (10, 'GPIO0/BUSY', 'output'), None,
        (32, 'JTAG_TDO', 'output'), (35, 'JTAG_TRST', 'input'), (33, 'JTAG_TMS', 'input'), (34, 'JTAG_TDI', 'input'),
        (36, 'JTAG_TCK', 'input'), None, ((1, 2, 3, 5, 7, 18, 21, 31, 38, 39), 'GND', GND)],
        [(24, 'SDIO_CLK/SPI_SCK', 'input'), (23, 'SDIO_CMD/SPI_MOSI', 'bidirectional'),
         (25, 'SDIO_D0/SPI_MISO', 'bidirectional'), (20, 'SDIO_D3/SPI_CS', 'bidirectional'),
         (26, 'SDIO_D1/SPI_INT', 'bidirectional'), (19, 'SDIO_D2', 'bidirectional'), None,
         (40, 'ANT_WIFI', 'passive'), None] + [(n, nm, 'bidirectional' if 'GPIO' in nm else 'no_connect') for n, nm in gpios],
        fp='Capsule_RF:Quectel_FGH100M_LGA-40_13x13mm', desc='Quectel FGH100M Wi-Fi HaLow (802.11ah) module, MM6108',
        ds='https://fccid.io/XMR2023FGH100M/User-Manual/User-Manual-6979051.pdf'))
    a_gnd = (2, 17, 18, 29, 39, 45, 46, 54, 58, 59, 61, 62, 63, 64, 65) + tuple(range(69, 90)) + (91, 92, 94)
    out.append(make_symbol('A7672E', [
        (55, 'VBAT', 'power_in'), (56, 'VBAT', 'power_in'), (57, 'VBAT', 'power_in'), (15, 'VDD_1V8', 'power_out'),
        (24, 'VBUS', 'input'), None,
        (1, 'PWRKEY', 'input'), (16, 'RESET', 'input'), (66, 'STATUS', 'output'), (52, 'NETLIGHT', 'output'),
        (6, 'USB_BOOT', 'input'), None, (27, 'USB_DP', 'bidirectional'), (28, 'USB_DM', 'bidirectional'), None,
        (51, 'VBAT_ADC', 'input'), None, (a_gnd, 'GND', GND)],
        [(9, 'TXD', 'output'), (10, 'RXD', 'input'), (8, 'RTS', 'output'), (7, 'CTS', 'input'), (3, 'DTR', 'input'),
         (4, 'RI', 'output'), None, (23, 'UART_LOG_TX', 'output'), (22, 'UART_LOG_RX', 'input'), None,
         (30, 'USIM1_VDD', 'power_out'), (33, 'USIM1_RST', 'output'), (32, 'USIM1_CLK', 'output'),
         (31, 'USIM1_DATA', 'bidirectional'), (34, 'USIM1_DET', 'input'), None,
         (60, 'RF_ANT', 'passive'), (90, 'GNSS_ANT', 'passive'), (93, 'BT_ANT', 'passive')],
        fp='Capsule_RF:SIMCom_A7672E_LCC-LGA-124_24x24mm', desc='SIMCom A7672E LTE Cat 1 + GSM module (unused pads omitted)',
        ds='SIMCom A7672X/A7670X Hardware Design V1.03'))
    lib = [S('kicad_symbol_lib'), [S('version'), 20241209], [S('generator'), 'capsule_gen'],
           [S('generator_version'), '1.0']] + out
    return lib


# ---------------------------------------------------------------- footprints
def pad(num, x, y, w, h, shape='rect', layers=('F.Cu', 'F.Paste', 'F.Mask'), rr=None):
    p = [S('pad'), str(num), S('smd'), S(shape), [S('at'), x, y], [S('size'), w, h],
         [S('layers')] + list(layers)]
    if shape == 'roundrect':
        p.append([S('roundrect_rratio'), rr or 0.25])
    return p


def line(x1, y1, x2, y2, layer, w=0.12):
    return [S('fp_line'), [S('start'), x1, y1], [S('end'), x2, y2],
            [S('stroke'), [S('width'), w], [S('type'), S('solid')]], [S('layer'), layer]]


def rect(x1, y1, x2, y2, layer, w=0.12):
    return [line(x1, y1, x2, y1, layer, w), line(x2, y1, x2, y2, layer, w),
            line(x2, y2, x1, y2, layer, w), line(x1, y2, x1, y1, layer, w)]


def fptext(kind, txt, x, y, layer, hide=False):
    p = [S('property'), kind, txt, [S('at'), x, y, 0], [S('layer'), layer],
         [S('effects'), [S('font'), [S('size'), 1, 1], [S('thickness'), 0.15]]]]
    if hide:
        p.insert(5, [S('hide'), S('yes')])
    return p


def footprint(name, descr, pads, body, crt, attr='smd', extra=()):
    hx, hy = body
    cx, cy = crt
    fp = [S('footprint'), name, [S('version'), 20241229], [S('generator'), 'capsule_gen'],
          [S('layer'), 'F.Cu'], [S('descr'), descr],
          fptext('Reference', 'REF**', 0, -cy - 1.0, 'F.SilkS'),
          fptext('Value', name, 0, cy + 1.0, 'F.Fab'),
          [S('attr'), S(attr)]]
    fp += rect(-hx, -hy, hx, hy, 'F.Fab', 0.1)
    fp += rect(-cx, -cy, cx, cy, 'F.CrtYd', 0.05)
    fp += list(extra)
    fp += pads
    fp.append([S('embedded_fonts'), S('no')])
    return fp


def fp_fgh100m():
    pads = []
    for n in range(1, 41):
        if n <= 11:
            x, y = -5.5, -5.5 + (n - 1) * 1.1
        elif n <= 21:
            x, y = -5.5 + (n - 11) * 1.1, 5.5
        elif n <= 31:
            x, y = 5.5, 5.5 - (n - 21) * 1.1
        else:
            x, y = 5.5 - (n - 31) * 1.1, -5.5
        pads.append(pad(n, round(x, 3), round(y, 3), 0.7, 0.7))
    silk = [line(-6.6, -5.2, -6.6, -6.6, 'F.SilkS'), line(-6.6, -6.6, -5.2, -6.6, 'F.SilkS'),
            line(6.6, -6.6, 6.6, -6.2, 'F.SilkS'), line(-6.6, 6.6, -6.2, 6.6, 'F.SilkS'),
            line(6.6, 6.6, 6.2, 6.6, 'F.SilkS'), line(6.6, 6.6, 6.6, 6.2, 'F.SilkS'),
            line(-6.6, 6.6, -6.6, 6.2, 'F.SilkS'), line(6.2, -6.6, 6.6, -6.6, 'F.SilkS'),
            [S('fp_circle'), [S('center'), -7.2, -6.0], [S('end'), -7.0, -6.0],
             [S('stroke'), [S('width'), 0.2], [S('type'), S('solid')]], [S('fill'), S('yes')], [S('layer'), 'F.SilkS']]]
    return footprint('Quectel_FGH100M_LGA-40_13x13mm',
                     'Quectel FGH100M LGA-40, 13x13 mm, 0.7x0.7 mm pads, 1.1 mm pitch (FGH100M Hardware Design Fig.16). Keep 3 mm to other parts.',
                     pads, (6.5, 6.5), (7.0, 7.0), extra=silk)


def fp_ipd():
    pads = []
    pos = {1: (0.75, -0.65), 2: (0.25, -0.65), 3: (-0.25, -0.65), 4: (-0.75, -0.65), 5: (-1.025, 0),
           6: (-0.75, 0.65), 7: (-0.25, 0.65), 8: (0.25, 0.65), 9: (0.75, 0.65), 10: (1.025, 0)}
    for n, (x, y) in pos.items():
        if n in (5, 10):
            pads.append(pad(n, x, y, 0.45, 0.35))
        else:
            pads.append(pad(n, x, y, 0.30, 0.50))
    silk = [line(-1.45, -1.05, 1.45, -1.05, 'F.SilkS'), line(-1.45, 1.05, 1.45, 1.05, 'F.SilkS'),
            [S('fp_circle'), [S('center'), 1.45, -1.3], [S('end'), 1.6, -1.3],
             [S('stroke'), [S('width'), 0.15], [S('type'), S('solid')]], [S('fill'), S('yes')], [S('layer'), 'F.SilkS']]]
    return footprint('Johanson_IPD_0805_10pad',
                     'Johanson 0900FM15K0039 0805 IPD, 10 terminals, pitch 0.5 mm. Land sizes estimated from the datasheet outline; confirm with the Johanson layout file.',
                     pads, (1.0, 0.625), (1.5, 1.2), extra=silk)


def fp_a7672e():
    src = open(os.path.join(EE, 'capsule_rf.pretty', 'LGA-124_L24.0-W24.0-P1.0-A7670C-LASS.kicad_mod')).read()
    pads = []
    for m in re.finditer(r'\(pad "?([^" ]+)"? (\w+) (\w+) \(at ([-\d.]+) ([-\d.]+)(?: [-\d.]+)?\) \(size ([-\d.]+) ([-\d.]+)\)', src):
        n, _, shape, x, y, w, h = m.groups()
        x, y, w, h = float(x), float(y), float(w), float(h)
        # SIMCom Fig.4: outer LCC lands 0.6 x 2.0 mm centred at +-11.5 mm
        pads.append(pad(n, x, y, w, h, 'rect'))
    silk = [line(-13.2, -9.0, -13.2, -13.2, 'F.SilkS'), line(-13.2, -13.2, -9.0, -13.2, 'F.SilkS'),
            line(13.2, 13.2, 9.0, 13.2, 'F.SilkS'), line(13.2, 13.2, 13.2, 9.0, 'F.SilkS'),
            [S('fp_circle'), [S('center'), -13.7, -8.0], [S('end'), -13.5, -8.0],
             [S('stroke'), [S('width'), 0.2], [S('type'), S('solid')]], [S('fill'), S('yes')], [S('layer'), 'F.SilkS']]]
    return footprint('SIMCom_A7672E_LCC-LGA-124_24x24mm',
                     'SIMCom A7672E 24x24 mm, 80 LCC + 44 LGA pads. Pad set as in LCSC/EasyEDA C6116733 (outer lands centred at +-12.0 mm). Check against SIMCom Hardware Design Fig.4 before ordering; keep the SIMCom forbidden areas clear.',
                     pads, (12.0, 12.0), (13.5, 13.5), extra=silk)


def main():
    os.makedirs(os.path.join(ROOT, 'Capsule_RF.pretty'), exist_ok=True)
    with open(os.path.join(ROOT, 'Capsule_RF.kicad_sym'), 'w') as f:
        f.write(dump(symbols()) + '\n')
    for fp in (fp_fgh100m(), fp_ipd(), fp_a7672e()):
        with open(os.path.join(ROOT, 'Capsule_RF.pretty', fp[1] + '.kicad_mod'), 'w') as f:
            f.write(dump(fp) + '\n')
    print('lib written to', ROOT)


if __name__ == '__main__':
    main()
