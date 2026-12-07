#!/bin/sh
set -eu
cd "$(dirname "$0")"

python3 -m unittest discover -s tests -v
python3 -m unittest -v test_assembler test_interpreter

mkdir -p build
python3 assembler.py spec.asm build/spec.bin --test
./run_stage3.sh
./run_stage4.sh
./run_stage5.sh
