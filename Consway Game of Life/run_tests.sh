#!/bin/bash
# run_tests.sh — build both binaries, run experiments, print speedup table.
# Tests: grid sizes 500 and 1000, 50 generations, MPI process counts 1/2/4.

set -euo pipefail

echo "============================================================"
echo "   Conway's Game of Life — Parallel Speedup Benchmark"
echo "============================================================"
echo ""

# ---------- Build ----------
echo "[build] Running make all..."
make all
echo "[build] Done."
echo ""

GENS=50

# ---------- Table header ----------
printf "%-12s %-8s %-14s %-14s %-10s %-10s\n" \
    "Grid" "Procs" "Serial (s)" "MPI (s)" "Speedup" "Correct?"
printf "%-12s %-8s %-14s %-14s %-10s %-10s\n" \
    "----------" "------" "----------" "--------" "-------" "--------"

# ---------- Experiments ----------
for N in 500 1000; do

    # Run serial once per grid size
    serial_out=$(./game_of_life_serial "$N" "$GENS" 2>&1)
    serial_time=$(echo "$serial_out" | grep "Serial Time"       \
                  | grep -oE '[0-9]+\.[0-9]+' | tail -1)
    serial_count=$(echo "$serial_out" | grep "Final live cell"  \
                   | awk '{print $NF}')

    for P in 1 2 4; do
        mpi_out=$(mpirun -n "$P" ./game_of_life_mpi "$N" "$GENS" 2>&1)
        mpi_time=$(echo "$mpi_out"  | grep "MPI Time"          \
                   | grep -oE '[0-9]+\.[0-9]+' | tail -1)
        mpi_count=$(echo "$mpi_out" | grep "Final live cell"   \
                    | awk '{print $NF}')

        # Speedup = serial / mpi  (use awk for floating-point, no bc needed)
        if [ -n "$serial_time" ] && [ -n "$mpi_time" ]; then
            speedup=$(awk "BEGIN { if ($mpi_time > 0) \
                printf \"%.2fx\", $serial_time/$mpi_time; \
                else print \"N/A\" }")
        else
            speedup="N/A"
        fi

        # Correctness: both versions must report the same live cell count
        if [ "$serial_count" = "$mpi_count" ] && [ -n "$serial_count" ]; then
            correct="PASS"
        else
            correct="FAIL"
        fi

        printf "%-12s %-8s %-14s %-14s %-10s %-10s\n" \
            "${N}x${N}" "$P" \
            "${serial_time:-ERR}" "${mpi_time:-ERR}" \
            "$speedup" "$correct"
    done

    echo ""   # blank line between grid sizes
done

echo "Correctness check: serial and MPI live cell counts must match for all P."
