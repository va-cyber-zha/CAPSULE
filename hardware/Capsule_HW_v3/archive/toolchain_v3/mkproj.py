# create/refresh project scaffolding: shared lib, lib tables, .kicad_pro
import json,os,sys,shutil
sys.path.insert(0,'/home/claude/work/kit'); import symlib
R='/home/claude/work/out/Capsule_HW_v3'
open(R+'/lib/Capsule.kicad_sym','w').write(symlib.lib_file())
for f in ['Quectel_FGH100M_LGA-40_13x13mm','SIMCom_A7672E_LCC-LGA-124_24x24mm']:
    shutil.copy(f'/home/claude/work/src_comms/lib/Capsule_RF.pretty/{f}.kicad_mod',R+'/lib/Capsule.pretty/')
base=json.load(open('/home/claude/work/src_main/capsule_main_v2.kicad_pro'))
def proj(folder,name,classes=None,dclr=0.15):
    p=json.loads(json.dumps(base)); p['meta']['filename']=name+'.kicad_pro'
    sev=p['board']['design_settings']['rule_severities']
    for k in ('missing_courtyard','footprint_type_mismatch','footprint_filters_mismatch'): sev[k]='warning'
    r=p['board']['design_settings']['rules']; r['min_via_annular_width']=0.15; r['min_clearance']=0.127; r['min_track_width']=0.127; r['min_through_hole_diameter']=0.3; r['min_copper_edge_clearance']=0.3; r['min_hole_to_hole']=0.25
    for c in p['net_settings']['classes']:
        if c['name']=='Default': c['clearance']=dclr; c['track_width']=0.2
    if classes is not None:
        p['net_settings']['classes']=[c for c in p['net_settings']['classes'] if c['name']=='Default']+classes[0]; p['net_settings']['netclass_patterns']=classes[1]
    json.dump(p,open(f'{R}/{folder}/{name}.kicad_pro','w'),indent=2)
    open(f'{R}/{folder}/{name}.kicad_dru','w').write(DRU)
    open(f'{R}/{folder}/sym-lib-table','w').write('(sym_lib_table\n  (version 7)\n  (lib (name "Capsule")(type "KiCad")(uri "${KIPRJMOD}/../lib/Capsule.kicad_sym")(options "")(descr "Capsule HW v3 shared symbols"))\n)\n')
    open(f'{R}/{folder}/fp-lib-table','w').write('(fp_lib_table\n  (version 7)\n  (lib (name "Capsule")(type "KiCad")(uri "${KIPRJMOD}/../lib/Capsule.pretty")(options "")(descr "Capsule HW v3 shared footprints"))\n)\n')
DRU='''(version 1)
# JLCPCB 4-layer, JLC04161H-7628, 1.6 mm, 1 oz outer / 0.5 oz inner, ENIG. Standard capability, no surcharge: 0.127 mm track/space, 0.3 mm drill.
(rule "JLC min drill (no surcharge)" (constraint hole_size (min 0.3)))
(rule "JLC via annular ring"   (condition "A.Type == 'Via'") (constraint annular_width (min 0.15)))
(rule "JLC hole to hole"       (constraint hole_to_hole (min 0.25)))
(rule "JLC copper to edge"     (constraint edge_clearance (min 0.3)))
(rule "JLC inner clearance"    (layer inner) (constraint clearance (min 0.127)))
(rule "Silkscreen text"        (layer "?.Silkscreen") (constraint text_height (min 0.8)) (constraint text_thickness (min 0.15)))
'''
def nc(name,w,cl=0.2,via=(0.6,0.3)):
    d=json.loads(json.dumps([c for c in base['net_settings']['classes'] if c['name']=='Default'][0])); d.update(name=name,track_width=w,clearance=cl,via_diameter=via[0],via_drill=via[1]); return d
if __name__=="__main__":
    print([c['name'] for c in base['net_settings']['classes']], base['net_settings'].get('netclass_patterns'))
    print({k:v for k,v in base['board']['design_settings']['rule_severities'].items() if v=='ignore'})
