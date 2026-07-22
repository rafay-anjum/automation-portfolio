# Conway's Game of Life — Parallel MPI Simulation

University project for the Parallel & Distributed Computing course.

---

## What It Does

A parallel implementation of Conway's Game of Life using MPI row decomposition, alongside a serial baseline. The parallel version distributes an N×N grid across P processes, exchanges border rows each generation via halo exchange, and collects results on rank 0. An automated benchmark script measures speedup and verifies correctness.

---

## Build & Run

**Install MPI (once):**
```bash
sudo apt install -y mpich libmpich-dev
```

**Build:**
```bash
make all
```

**Run serial:**
```bash
./game_of_life_serial 1000 100
```

**Run parallel (P processes):**
```bash
mpirun -n 4 ./game_of_life_mpi 1000 100
```

**Automated benchmark (speedup table + correctness check):**
```bash
chmod +x run_tests.sh && ./run_tests.sh
```

---

## Algorithm

1. Rank 0 initialises an N×N grid (`srand(42)` for reproducibility)
2. `MPI_Scatter` distributes N/P rows to each process
3. Each process allocates a local buffer with 2 ghost rows
4. Every generation: `MPI_Sendrecv` exchanges border rows with neighbours → Conway rules applied via double buffering
5. `MPI_Gather` collects all strips back to rank 0

`MPI_PROC_NULL` handles grid-edge boundary conditions without special-case code. Timing covers only the generation loop (excludes scatter/gather overhead).

---

## Files

| File | Description |
|---|---|
| `game_of_life_mpi.c` | Parallel MPI implementation |
| `game_of_life_serial.c` | Serial baseline |
| `Makefile` | Build targets: `all`, `mpi`, `serial`, `clean` |
| `run_tests.sh` | Automated benchmark + speedup + correctness |
