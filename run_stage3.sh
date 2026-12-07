#!/bin/sh
set -eu
cd "$(dirname "$0")"

mkdir -p build
python3 assembler.py copy.asm build/copy.bin
python3 interpreter.py build/copy.bin build/copy.csv 2000 2002
cat build/copy.csv
