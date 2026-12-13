#!/usr/bin/env bash
set -e

cd "$(dirname "$0")/.."

python -m pip install build

rm -rf dist build

python -m build --wheel

echo "Build completed!"
ls -lh dist/