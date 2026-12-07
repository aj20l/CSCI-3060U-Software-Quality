#!/bin/bash

set -e

SESSION_DIR=${1:?"Error: Please provide a directory containing session .txt files."}

FRONTEND_DIR="src/frontend"
BACKEND_DIR="src/backend"
DATA_DIR="src/data"
TEMP_ATF_DIR="temp_daily_atf"

# Prefer .exe on Windows, otherwise use Linux/Mac binary
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" || "$OSTYPE" == "win32" ]] && [ -f "$FRONTEND_DIR/distribution-system.exe" ]; then
    FRONTEND_BIN="./distribution-system.exe"
elif [ -f "$FRONTEND_DIR/distribution-system" ]; then
    FRONTEND_BIN="./distribution-system"
else
    FRONTEND_BIN="./distribution-system.exe"
fi

rm -rf "$TEMP_ATF_DIR"
mkdir -p "$TEMP_ATF_DIR"

echo "=== Running Front End Sessions from $SESSION_DIR ==="
count=0
for session_file in "$SESSION_DIR"/*.txt; do
    [ -e "$session_file" ] || continue
    count=$((count + 1))
    out_atf="$TEMP_ATF_DIR/session_${count}.atf"

    echo "Processing $session_file -> $out_atf"
    "$FRONTEND_DIR/$FRONTEND_BIN" \
        "$DATA_DIR/currentaccounts.txt" \
        "$DATA_DIR/availablegames.txt" \
        "$DATA_DIR/gamescollection.txt" \
        "$out_atf" < "$session_file" > /dev/null
done

if [ "$count" -eq 0 ]; then
    echo "Error: No .txt session files found in $SESSION_DIR"
    exit 1
fi

echo "=== Merging Daily Transaction Files ==="
MERGED_FILE="$DATA_DIR/transout.atf"
# Strip any "END" or blank lines from individual session files, then append one "END" at the bottom
grep -vhE '^(END|[[:space:]]*)$' "$TEMP_ATF_DIR"/session_*.atf > "$MERGED_FILE" || true
echo "END" >> "$MERGED_FILE"

echo "=== Running Back End ==="
(
    cd "$BACKEND_DIR"
    python3 backend.py
)

echo "=== Daily Run Complete ==="