#!/bin/bash

set -e

DATA_DIR="src/data"
SESSIONS_BASE="sessions"
ARCHIVE_DIR="weekly_outputs"

# Reset archive folder
rm -rf "$ARCHIVE_DIR"
mkdir -p "$ARCHIVE_DIR"

# Organizes the session text folders into day1 to day5 folders
for day in 1 2 3 4 5; do
    mkdir -p "$SESSIONS_BASE/day$day"
    if [ -f "$SESSIONS_BASE/session${day}.txt" ]; then
        cp "$SESSIONS_BASE/session${day}.txt" "$SESSIONS_BASE/day$day/"
    fi
done

# Run the Daily script 5 times
for day in 1 2 3 4 5; do
    echo "=========================================="
    echo "STARTING DAY $day"
    echo "=========================================="

    ./daily.sh "$SESSIONS_BASE/day$day"

    # Save copies of the updated files after this day's run (required for Phase 6 submission)
    DAY_OUT="$ARCHIVE_DIR/day_$day"
    mkdir -p "$DAY_OUT"
    cp "$DATA_DIR/currentaccounts.txt" "$DAY_OUT/"
    cp "$DATA_DIR/availablegames.txt" "$DAY_OUT/"
    cp "$DATA_DIR/gamescollection.txt" "$DAY_OUT/"
    cp "$DATA_DIR/transout.atf" "$DAY_OUT/merged_transout_day_${day}.atf"
done

echo "=========================================="
echo "WEEKLY SIMULATION COMPLETE"
echo "All daily snapshots saved in $ARCHIVE_DIR/"
echo "=========================================="