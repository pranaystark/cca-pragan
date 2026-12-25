#!/bin/sh
# Asks Claude to read one file, then shows which instruction files were loaded, and when.
#   sh open.sh packages/shop/src/cart.ts
cd "$(dirname "$0")" || exit 1
rm -f loaded.log
claude -p "Use the Read tool on $1 and say in one short sentence what it does." < /dev/null
sleep 1
echo "--- instruction files Claude loaded ---"
sort loaded.log
