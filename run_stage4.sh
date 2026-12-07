#!/bin/sh
set -eu
cd "$(dirname "$0")"

mkdir -p build
python3 -m src.assembler alu.asm build/alu.bin
python3 -m src.interpreter build/alu.bin build/alu.csv 1002 1002
cat build/alu.csv
