#!/bin/sh
set -eu
cd "$(dirname "$0")"

mkdir -p build
python3 assembler.py alu.asm build/alu.bin
python3 interpreter.py build/alu.bin build/alu.csv 1002 1002
cat build/alu.csv
