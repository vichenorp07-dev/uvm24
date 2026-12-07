#!/bin/sh
set -eu
cd "$(dirname "$0")"

mkdir -p build
for n in 1 2 3; do
    name="vector$n"
    python3 assembler.py "$name.asm" "build/$name.bin"
    python3 interpreter.py "build/$name.bin" "build/$name.csv" 1000 1008
    cat "build/$name.csv"
done
