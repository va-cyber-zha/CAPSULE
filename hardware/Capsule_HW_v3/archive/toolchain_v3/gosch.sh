#!/bin/bash
# usage: gosch.sh <design module> <folder>
set -e; K=/home/claude/work/kit; R=/home/claude/work/out/Capsule_HW_v3
cd $K && DESIGN=$1 python3 build_sch.py $R/$2 && python3 -c "
import sys; sys.path.insert(0,'$K'); sys.path.insert(0,'$K/designs'); import mkproj,importlib; D=importlib.import_module('$1'); mkproj.proj('$2',D.PROJECT, getattr(D,'NETCLASSES',None))" && python3 $K/erc.py $R/$2/$(python3 -c "import sys; sys.path.insert(0,'$K'); sys.path.insert(0,'$K/designs'); import $1 as D; print(D.PROJECT)").kicad_sch
