#!/usr/bin/env bash
# Builds the world into ./"Manhattan 1-1". Needs Linux or WSL, g++, zlib, xz, python3 + numpy.
set -euo pipefail
cd "$(dirname "$0")"
OUT="${1:-$PWD/Manhattan 1-1}"
mkdir -p build
[ -f build/f_bid.npy ] || cat data/city.tar.xz.part* | tar xJ -C build
g++ -O3 -march=x86-64-v2 -ffast-math -std=c++17 src/gen.cpp -o build/gen -lz -lpthread
(cd build && python3 ../src/mkworld.py "$OUT")
(cd build && ./gen . "$OUT/dimensions/minecraft/overworld/region" "$(nproc)")
echo "Done. Copy \"$OUT\" to .minecraft/saves and open it in Minecraft Java 26.3."
