/*
 * game_of_life_mpi.c
 * Parallel Conway's Game of Life using MPI row-decomposition.
 *
 * Each MPI process owns (N / num_procs) rows of the NxN grid.
 * Border rows are exchanged with neighbours each generation via
 * ghost rows (halo exchange).  MPI_Scatter distributes the initial
 * grid; MPI_Gather collects the final state on rank 0.
 *
 * Usage: mpirun -n P ./game_of_life_mpi [N] [generations]
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <mpi.h>

#define DEFAULT_N    1000
#define DEFAULT_GENS 100

/* ------------------------------------------------------------------ */
/* Count live neighbours of cell (row, col) inside the local buffer.
 * The buffer layout is:
 *   row 0            : top ghost row (from upper neighbour / all-dead)
 *   rows 1..local_rows: actual data owned by this process
 *   row local_rows+1 : bottom ghost row (from lower neighbour / all-dead)
 *
 * Row bounds never go out of range because ghost rows cover the edges.
 * Only column bounds need checking (fixed, non-periodic boundary).     */
static int count_neighbors(const int *grid, int row, int col, int N)
{
    int count = 0;
    for (int dr = -1; dr <= 1; dr++) {
        for (int dc = -1; dc <= 1; dc++) {
            if (dr == 0 && dc == 0) continue;   /* skip self */
            int nc = col + dc;
            if (nc < 0 || nc >= N) continue;     /* fixed column boundary */
            count += grid[(row + dr) * N + nc];
        }
    }
    return count;
}

/* ------------------------------------------------------------------ */
int main(int argc, char *argv[])
{
    /* ----- MPI bootstrap ----- */
    MPI_Init(&argc, &argv);

    int rank, num_procs;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);   /* this process's ID        */
    MPI_Comm_size(MPI_COMM_WORLD, &num_procs); /* total number of processes */

    /* ----- Parse arguments ----- */
    int N           = (argc >= 2) ? atoi(argv[1]) : DEFAULT_N;
    int generations = (argc >= 3) ? atoi(argv[2]) : DEFAULT_GENS;

    /* Require N to be evenly divisible so every process gets the same
     * number of rows (simplifies MPI_Scatter / MPI_Gather).            */
    if (N % num_procs != 0) {
        if (rank == 0)
            fprintf(stderr,
                "Error: N (%d) must be divisible by the number of "
                "processes (%d).\n", N, num_procs);
        MPI_Finalize();
        return 1;
    }

    int local_rows = N / num_procs;   /* rows owned by this process     */
    int buf_rows   = local_rows + 2;  /* add top + bottom ghost rows    */

    /* ----- Root initialises the full NxN grid ----- */
    int *full_grid = NULL;
    if (rank == 0) {
        full_grid = (int *)malloc((size_t)N * N * sizeof(int));
        if (!full_grid) {
            fprintf(stderr, "malloc failed for full_grid\n");
            MPI_Abort(MPI_COMM_WORLD, 1);
        }
        /* Fixed seed so serial and MPI results are directly comparable. */
        srand(42);
        for (int i = 0; i < N * N; i++)
            full_grid[i] = rand() % 2;
    }

    /* ----- Allocate double-buffered local storage (ghost rows included) -----
     * calloc zeroes the memory, so ghost rows start as all-dead, which is
     * the correct boundary condition for processes at the grid edge.    */
    int *curr = (int *)calloc((size_t)buf_rows * N, sizeof(int));
    int *next = (int *)calloc((size_t)buf_rows * N, sizeof(int));
    if (!curr || !next) {
        fprintf(stderr, "calloc failed on rank %d\n", rank);
        MPI_Abort(MPI_COMM_WORLD, 1);
    }

    /* ----- MPI_Scatter: distribute rows from root to all processes -----
     * Root sends chunks of local_rows*N integers.
     * Each process stores its chunk at curr+N (row index 1), leaving
     * row 0 free as the top ghost row.                                  */
    MPI_Scatter(
        full_grid,  local_rows * N, MPI_INT,   /* send: root's buffer    */
        curr + N,   local_rows * N, MPI_INT,   /* recv: skip ghost row 0 */
        0, MPI_COMM_WORLD);

    /* Root no longer needs the full grid during simulation. */
    if (rank == 0) { free(full_grid); full_grid = NULL; }

    /* ----- Identify neighbouring processes -----
     * MPI_PROC_NULL makes sends/receives to/from non-existent neighbours
     * behave as no-ops, so boundary ghost rows stay all-zero (dead).    */
    int upper = (rank > 0)             ? rank - 1 : MPI_PROC_NULL;
    int lower = (rank < num_procs - 1) ? rank + 1 : MPI_PROC_NULL;

    /* Synchronise before starting the clock (scatter must be complete). */
    MPI_Barrier(MPI_COMM_WORLD);
    double start_time = MPI_Wtime();

    /* ============================= Main loop ============================= */
    for (int gen = 0; gen < generations; gen++) {

        /* ---- Halo exchange: share border rows with neighbours ----
         *
         * Tag convention:
         *   tag 0 = "I am sending my TOP data row upward"
         *   tag 1 = "I am sending my BOTTOM data row downward"
         *
         * Each MPI_Sendrecv posts a send AND a receive atomically,
         * so there is no deadlock risk.
         *
         * Step A: exchange with upper neighbour.
         *   - Send curr row 1 (our top data row) → upper's bottom ghost.
         *   - Recv from upper (upper's bottom data row) → our top ghost.  */
        MPI_Sendrecv(
            curr + 1 * N,  N, MPI_INT, upper, 0,   /* send upward,   tag 0 */
            curr + 0 * N,  N, MPI_INT, upper, 1,   /* recv from up,  tag 1 */
            MPI_COMM_WORLD, MPI_STATUS_IGNORE);

        /* Step B: exchange with lower neighbour.
         *   - Send curr row local_rows (our bottom data row) → lower's top ghost.
         *   - Recv from lower (lower's top data row) → our bottom ghost.  */
        MPI_Sendrecv(
            curr + local_rows * N,       N, MPI_INT, lower, 1,  /* send down,  tag 1 */
            curr + (local_rows + 1) * N, N, MPI_INT, lower, 0,  /* recv from down, tag 0 */
            MPI_COMM_WORLD, MPI_STATUS_IGNORE);

        /* ---- Apply Game of Life rules to local cells ----
         * Read from curr (includes fresh ghost rows), write to next.
         * Double-buffering avoids read-after-write races.                 */
        for (int r = 1; r <= local_rows; r++) {
            for (int c = 0; c < N; c++) {
                int nb   = count_neighbors(curr, r, c, N);
                int cell = curr[r * N + c];
                if (cell)
                    /* Live cell: survives with 2 or 3 neighbours         */
                    next[r * N + c] = (nb == 2 || nb == 3) ? 1 : 0;
                else
                    /* Dead cell: becomes alive with exactly 3 neighbours */
                    next[r * N + c] = (nb == 3) ? 1 : 0;
            }
        }

        /* Swap buffers: next becomes curr for the following generation.  */
        int *tmp = curr; curr = next; next = tmp;
    }
    /* ===================================================================== */

    double end_time = MPI_Wtime();

    /* ----- MPI_Gather: collect all strips back to root ----- */
    int *result_grid = NULL;
    if (rank == 0) {
        result_grid = (int *)malloc((size_t)N * N * sizeof(int));
        if (!result_grid) {
            fprintf(stderr, "malloc failed for result_grid\n");
            MPI_Abort(MPI_COMM_WORLD, 1);
        }
    }

    /* Each process contributes local_rows*N elements starting at curr+N
     * (skipping its own top ghost row).  Root assembles them in rank order. */
    MPI_Gather(
        curr + N,    local_rows * N, MPI_INT,   /* send: skip ghost row   */
        result_grid, local_rows * N, MPI_INT,   /* recv: root only        */
        0, MPI_COMM_WORLD);

    /* ----- Root prints results ----- */
    if (rank == 0) {
        int live = 0;
        for (int i = 0; i < N * N; i++) live += result_grid[i];
        free(result_grid);

        printf("MPI Time (%d processes, %dx%d grid, %d generations): %.3f seconds\n",
               num_procs, N, N, generations, end_time - start_time);
        printf("Final live cell count: %d\n", live);
    }

    /* ----- Clean up ----- */
    free(curr);
    free(next);
    MPI_Finalize();
    return 0;
}
