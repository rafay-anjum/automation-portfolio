Conway's Game of Life — MPI Parallel Simulation
================================================
PDC Course Project

FILES
-----
  game_of_life_mpi.c    Parallel implementation (MPI row decomposition)
  game_of_life_serial.c Sequential baseline for speedup comparison
  Makefile              Build targets: all / mpi / serial / clean
  run_tests.sh          Automated benchmark + speedup table
  README.txt            This file


INSTALL MPI (once, on a fresh system)
--------------------------------------
  sudo apt update
  sudo apt install -y mpich libmpich-dev
  mpicc --version && mpirun --version   # verify


BUILD
-----
  make all        # builds both binaries
  make mpi        # builds MPI version only
  make serial     # builds serial version only
  make clean      # removes compiled binaries


RUN — Serial
------------
  ./game_of_life_serial [N] [generations]

  Examples:
    ./game_of_life_serial 1000 100
    ./game_of_life_serial 500  50


RUN — MPI (P parallel processes)
----------------------------------
  mpirun -n P ./game_of_life_mpi [N] [generations]

  Examples:
    mpirun -n 1  ./game_of_life_mpi 1000 100    # single process
    mpirun -n 2  ./game_of_life_mpi 1000 100
    mpirun -n 4  ./game_of_life_mpi 1000 100


AUTOMATED BENCHMARK (speedup table)
-------------------------------------
  chmod +x run_tests.sh
  ./run_tests.sh

  Tests grid sizes 500 and 1000, 50 generations, with P = 1, 2, 4.
  Prints serial time, MPI time, speedup, and a correctness flag.


CORRECTNESS
-----------
Both versions use srand(42) and identical Game of Life rules, so the
"Final live cell count" must be the same regardless of P.  The
run_tests.sh script checks this automatically (PASS / FAIL column).


CONSTRAINTS
-----------
  - N must be divisible by the number of MPI processes.
    The MPI binary will print an error and exit cleanly if violated.
  - Timing excludes grid initialisation and scatter/gather overhead;
    it covers only the generation loop (halo exchanges + updates).


ALGORITHM OVERVIEW
------------------
  1. Rank 0 initialises a flat N*N int array (0=dead, 1=alive).
  2. MPI_Scatter distributes N/P rows to each process.
  3. Each process allocates a local buffer with 2 ghost rows.
  4. Every generation:
       a. MPI_Sendrecv exchanges border rows with upper/lower neighbours.
       b. Conway rules are applied to local rows using a double buffer.
  5. MPI_Gather collects all strips back to rank 0 for the final count.
