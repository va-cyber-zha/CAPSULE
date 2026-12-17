"""Board outlines, fixed placement and RF chains for the four breakouts; everything else auto-placed."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import pcb

# Header J1 sits on the BOTTOM side (pins point down into the main-board socket); pin 1 position given.
CFG = {
    'GNSS': dict(W=36.0, H=24.0, silk='CAPSULE GNSS  MAX-M10S', silk_xy=(18.0, 22.4),
                 fixed={'J1': (6.0, 6.92, 0, 'B'), 'U2': (19.0, 11.0, 0, 'F'), 'J2': (33.6, 14.3, 0, 'F'),
                        'U1': (11.0, 3.2, 0, 'F'), 'H1': (33.0, 3.0, 0, 'F'), 'H2': (33.0, 21.0, 0, 'F')},
                 chains=[('U2', '11', 'J2', '1', [('C6', 'sh+', 0.25), ('C7', 'ser', 0.5), ('C8', 'sh+', 0.75)])],
                 prefer={'R2': ['U2'], 'L1': ['J2'], 'TP1': ['U2'], 'TP2': ['U2']},
                 rf=['GNSS_RF', 'GNSS_ANT'], pwr=['+3V3', '+3V3_GNSS']),
    'LoRa': dict(W=44.0, H=30.0, silk='CAPSULE LoRa  SX1262+SKY66423', silk_xy=(23.0, 28.4),
                 fixed={'J1': (6.0, 6.11, 0, 'B'), 'U1': (14.5, 15.0, 270, 'F'), 'FL1': (19.6, 15.0, 90, 'F'),
                        'C9': (22.6, 15.6, 0, 'F'), 'U2': (26.5, 15.25, 0, 'F'), 'Y1': (14.6, 9.2, 0, 'F'),
                        'J2': (41.6, 16.0, 0, 'F'), 'H1': (41.0, 3.0, 0, 'F'), 'H2': (41.0, 27.0, 0, 'F')},
                 chains=[('U2', '9', 'J2', '1', [('C19', 'sh+', 0.13), ('L7', 'ser', 0.3), ('C20', 'par', 0.3),
                                                ('C21', 'sh+', 0.46), ('L8', 'ser', 0.62), ('C22', 'sh+', 0.78)])],
                 prefer={k: ['U2'] for k in ('L3', 'L4', 'L5', 'L6', 'C14', 'C15', 'C16', 'C17', 'C18', 'R5', 'R6', 'C12', 'C13')},
                 rf=['LORA_RFO', 'LORA_RFI_P', 'LORA_RFI_N', 'IPD_TX', 'FEM_TX', 'FEM_RX', 'FEM_ANT', 'LORA_ANT',
                     'FEM_PAOUT', 'FEM_TXIN', 'FEM_RXFLT', 'FEM_LNAIN'],
                 pwr=['VBAT', 'VBAT_FEM', 'FEM_VCC0', 'FEM_VCC1', '+3V3']),
    'HaLow': dict(W=44.0, H=38.0, silk='CAPSULE HaLow  FGH100M', silk_xy=(24.0, 36.4),
                  fixed={'J1': (6.0, 5.84, 0, 'B'), 'U2': (25.0, 14.0, 270, 'F', 2.8), 'J2': (41.6, 8.6, 0, 'F'),
                         'U1': (22.0, 31.0, 0, 'F'), 'L1': (28.0, 31.0, 0, 'F'), 'H1': (41.0, 35.0, 0, 'F'),
                         'H2': (3.0, 35.0, 0, 'F')},
                  chains=[('U2', '40', 'J2', '1', [('C12', 'sh+', 0.25), ('R15', 'ser', 0.45), ('C13', 'sh+', 0.62),
                                                  ('D1', 'sh-', 0.78)])],
                  prefer={**{f'C{i}': ['U2'] for i in range(7, 12)}, **{f'R{i}': ['U2'] for i in range(6, 15)},
                          'C1': ['U1'], 'C2': ['U1'], 'C3': ['U1'], 'C4': ['U1'], 'C5': ['U1'], 'C6': ['U1'], 'R1': ['U1'], 'R2': ['U1']},
                  rf=['HALOW_RF', 'HALOW_ANT'], pwr=['VBAT', '+3V3_HALOW', 'HALOW_L1', 'HALOW_L2']),
    'LTE': dict(W=52.0, H=50.0, silk='CAPSULE LTE  A7672E', silk_xy=(30.0, 1.6),
                fixed={'J1': (6.0, 13.57, 0, 'B'), 'U2': (27.0, 19.0, 180, 'F'), 'J4': (30.0, 47.0, 270, 'F'),
                       'J2': (27.0, 19.0, 0, 'B'), 'U1': (15.0, 40.0, 0, 'F'), 'L1': (15.0, 45.5, 0, 'F'),
                       'C4': (21.5, 45.0, 90, 'F'), 'J3': (46.5, 39.5, 0, 'F'), 'H1': (49.0, 3.0, 0, 'F'),
                       'H2': (3.0, 47.0, 0, 'F')},
                chains=[('U2', '60', 'J4', '1', [('C18', 'sh+', 0.2), ('R14', 'ser', 0.45), ('C19', 'sh+', 0.7)])],
                prefer={'U3': ['U2'], 'U4': ['U2'], 'U5': ['J2'], 'R9': ['J2'], 'R10': ['J2'], 'R11': ['J2'],
                        'C16': ['J2'], 'C17': ['J2'], 'C8': ['U2'], 'C9': ['U2'], 'C10': ['U2'], 'C11': ['U2'],
                        'D1': ['U1'], 'C5': ['U1'], 'C6': ['U1'], 'C7': ['U1'], 'C1': ['U1'], 'C2': ['U1'], 'C3': ['U1']},
                side={'U5': 'B', 'R9': 'B', 'R10': 'B', 'R11': 'B', 'C16': 'B', 'C17': 'B'},
                rf=['LTE_RF', 'LTE_ANT'], pwr=['VBAT', 'VBAT_LTE', 'LTE_SW']),
}


def main(which=None):
    out = {}
    for name, cfg in CFG.items():
        if which and name not in which:
            continue
        pcb._chain_refs.clear()
        path, failed = pcb.build(name, cfg)
        pcb.patch_project(name, cfg['rf'], cfg['pwr'])
        summ, _ = pcb.drc(name)
        out[name] = dict(failed=failed, **summ)
        print(name, json.dumps(out[name]))
    return out


if __name__ == '__main__':
    main(sys.argv[1:] or None)
