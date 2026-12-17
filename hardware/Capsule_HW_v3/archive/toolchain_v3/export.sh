#!/bin/bash
# usage: export.sh <folder> <stem> [nosch]   -> fabrication outputs under <folder>/fab
R=/home/claude/work/out/Capsule_HW_v3; D=$R/$1; S=$2; O=$D/fab; rm -rf $O; mkdir -p $O/gerber
cd $D
kicad-cli pcb export gerbers -o $O/gerber/ --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask --no-x2 $S.kicad_pcb 2>&1 | tail -1
kicad-cli pcb export drill --format excellon --drill-origin absolute --excellon-separate-th --excellon-units mm --generate-map --map-format pdf -o $O/gerber/ $S.kicad_pcb 2>&1 | tail -1
(cd $O/gerber && zip -q -r ../${S}_gerbers_JLCPCB.zip . -x "*.pdf")
kicad-cli pcb export pos --format csv --units mm --side both --exclude-dnp -o $O/${S}_placement.csv $S.kicad_pcb 2>&1 | tail -1
kicad-cli pcb export pdf -o $O/${S}_pcb_layers.pdf --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.SilkS,B.SilkS,F.Fab,Edge.Cuts --mode-multipage --include-border-title $S.kicad_pcb 2>&1 | tail -1
if [ -z "$3" ]; then
  kicad-cli sch export pdf -o $O/${S}_schematic.pdf $S.kicad_sch 2>&1 | tail -1
  kicad-cli sch export bom --fields 'Reference,Value,Footprint,MPN,Manufacturer,LCSC,Rating,${QUANTITY},${DNP}' --labels 'Designator,Value,Footprint,MPN,Manufacturer,LCSC Part #,Rating,Qty,DNP' --group-by 'Value,Footprint,MPN,LCSC,${DNP}' --ref-range-delimiter '' -o $O/${S}_BOM.csv $S.kicad_sch 2>&1 | tail -1
fi
ls $O $O/gerber | head -40
