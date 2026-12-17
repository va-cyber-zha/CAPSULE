import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import mklib
from sexpr import parse, find, findall
from boards import BOARDS

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Capsule_Comms_Breakouts'))


def tables(d):
    with open(os.path.join(d, 'sym-lib-table'), 'w') as f:
        f.write('(sym_lib_table\n\t(version 7)\n\t(lib (name "Capsule_RF") (type "KiCad") (uri "${KIPRJMOD}/../lib/Capsule_RF.kicad_sym") (options "") (descr "Capsule comms parts"))\n)\n')
    with open(os.path.join(d, 'fp-lib-table'), 'w') as f:
        f.write('(fp_lib_table\n\t(version 7)\n\t(lib (name "Capsule_RF") (type "KiCad") (uri "${KIPRJMOD}/../lib/Capsule_RF.pretty") (options "") (descr "Capsule comms footprints"))\n)\n')


def kicad_nets(netfile):
    root = parse(open(netfile).read())
    nets = {}
    for n in findall(find(root, 'nets'), 'net'):
        name = find(n, 'name')[1].lstrip('/')
        nets[name] = {(find(x, 'ref')[1], find(x, 'pin')[1]) for x in findall(n, 'node')}
    return nets


def check(s, kn):
    """Every expected (ref,pin,net) must be in KiCad's net of that name; geometric groups must match KiCad groups."""
    errs = []
    for ref, pin, net in s.expect:
        if net not in kn:
            errs.append(f'net {net} missing in KiCad netlist ({ref}.{pin})')
        elif (ref, pin) not in kn[net]:
            where = [k for k, v in kn.items() if (ref, pin) in v]
            errs.append(f'{ref}.{pin} expected on {net}, KiCad has {where}')
    model = s.expected_nets()
    kgroups = {frozenset(v) for v in kn.values()}
    for name, pins in model.items():
        pins = {p for p in pins if not p[0].startswith('#')}
        if len(pins) < 2:
            continue
        if frozenset(pins) not in kgroups:
            kn_for = {k: v for k, v in kn.items() if v & pins}
            errs.append(f'group {name}: model {sorted(pins)} vs KiCad {[(k, sorted(v)) for k, v in kn_for.items()]}')
    return errs


def main(which=None):
    mklib.main()
    report = {}
    for name, fn in BOARDS.items():
        if which and name not in which:
            continue
        d = os.path.join(OUT, name)
        os.makedirs(d, exist_ok=True)
        s = fn()
        prj = s.project
        pro = os.path.join(d, prj + '.kicad_pro')
        if not os.path.exists(pro):
            json.dump({'meta': {'filename': prj + '.kicad_pro', 'version': 3}}, open(pro, 'w'), indent=2)
        tables(d)
        sch = os.path.join(d, prj + '.kicad_sch')
        s.write(sch)
        subprocess.run(['kicad-cli', 'sch', 'upgrade', sch], capture_output=True)
        net = os.path.join(d, prj + '.net')
        r = subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', net, sch], capture_output=True, text=True)
        if r.returncode:
            print(r.stdout, r.stderr); raise SystemExit(name)
        kn = kicad_nets(net)
        errs = check(s, kn)
        erc = os.path.join(d, prj + '-erc.rpt')
        subprocess.run(['kicad-cli', 'sch', 'erc', '--severity-all', '-o', erc, sch], capture_output=True, text=True)
        txt = open(erc).read()
        m = re.search(r'\*\* ERC messages: (\d+)\s+Errors (\d+)\s+Warnings (\d+)', txt)
        report[name] = dict(parts=len([p for p in s.parts if not getattr(p, 'power', False)]), nets=len(kn),
                            erc=m.groups() if m else txt[-300:], model_errs=errs[:15], n_model_errs=len(errs))
        print(name, report[name]['parts'], 'parts', report[name]['nets'], 'nets', 'ERC', report[name]['erc'], 'model errs', len(errs))
        for e in errs[:15]:
            print('   ', e)
    return report


if __name__ == '__main__':
    main(sys.argv[1:] or None)
