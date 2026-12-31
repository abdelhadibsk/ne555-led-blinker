#!/bin/bash
# Relance toute la chaine : simulation, schema + ERC, carte + DRC, comparaison des netlists.
# S'arrete au premier echec.  Usage (Git Bash) : bash scripts/tout.sh
set -e -o pipefail
cd "$(dirname "$0")/.."; K="/c/Program Files/KiCad/11.0/bin/kicad-cli.exe"; mkdir -p verif
python scripts/check_pinout.py > verif/brochage_ne555.txt; echo "brochage NE555 OK"
python scripts/run_sim.py
python scripts/make_pro.py; python scripts/make_sch.py; "$K" sch upgrade --force kicad/blink.kicad_sch
"$K" sch erc --severity-all --units mm --exit-code-violations -o verif/erc.rpt kicad/blink.kicad_sch
"$K" sch export netlist --format kicadsexpr -o verif/blink_kicad.net kicad/blink.kicad_sch
python scripts/make_pcb.py; "$K" pcb upgrade --force kicad/blink.kicad_pcb
"$K" pcb drc --severity-all --all-track-errors --schematic-parity --refill-zones --save-board --exit-code-violations -o verif/drc.rpt kicad/blink.kicad_pcb
python scripts/check_netlist.py verif/blink_kicad.net sim/blink.net kicad/blink.kicad_pcb > verif/comparaison_netlist.txt; tail -1 verif/comparaison_netlist.txt
"$K" sch export pdf -o kicad/schema.pdf kicad/blink.kicad_sch > /dev/null
echo "TOUT EST OK"
