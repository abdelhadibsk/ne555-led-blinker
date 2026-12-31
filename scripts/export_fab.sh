#!/bin/bash
# Exporte Gerber, percage et BOM dans fabrication/, puis les relit pour controle.
set -e -o pipefail
cd "$(dirname "$0")/.."; K="/c/Program Files/KiCad/11.0/bin/kicad-cli.exe"; B=kicad/blink.kicad_pcb
rm -rf fabrication; mkdir -p fabrication/gerber
"$K" pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts --subtract-soldermask --check-zones -o fabrication/gerber/ $B > /dev/null
"$K" pcb export drill --format excellon --excellon-separate-th --excellon-units mm --generate-map --map-format pdf -o fabrication/gerber/ $B > /dev/null
"$K" sch export bom --fields 'Reference,QUANTITY,Value,Description,Manufacturer,MPN,Footprint,Datasheet' --labels 'Reference,Qte,Valeur,Description,Fabricant,Reference fabricant,Empreinte,Datasheet' \
  --group-by 'Value,MPN' --ref-range-delimiter '' -o fabrication/BOM.csv kicad/blink.kicad_sch > /dev/null
mv fabrication/gerber/*.pdf fabrication/
python scripts/check_fab.py
