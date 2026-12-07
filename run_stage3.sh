#!/bin/sh
set -eu
cd "$(dirname "$0")"

mkdir -p build
python3 -m src.assembler examples/copy.asm build/copy.bin
python3 -m src.interpreter build/copy.bin build/copy.csv 200 204
cat build/copy.csv
