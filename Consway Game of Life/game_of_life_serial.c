/*
 * game_of_life_serial.c
 * Sequential Conway's Game of Life — baseline for speedup comparison.
 *
 * Identical grid layout and initialization (srand(42)) as the MPI
 * version so that live-cell counts can be directly compared.
 *
 * Usage: ./game_of_life_serial [N] [generations]
 */

#define _POSIX_C_SOURCE 199309L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define _POSIX_C_SOURCE 199309L
#include <time.h>

#define DEFAULT_N    1000
#define DEFAULT_GENS 100

/* Count live neighbours of cell (r, c) in an NxN grid.
 * Out-of-bounds positions are treated as dead (fixed boundary).        */
static int count_neighbors(const int *grid, int r, int c, int N)
{
    int count = 0;
    for (int dr = -1; dr <= 1; dr++) {
        for (int dc = -1; dc <= 1; dc++) {
            if (dr == 0 && dc == 0) continue;
            int nr = r + dr, nc = c + dc;
            if (nr < 0 || nr >= N || nc < 0 || nc >= N) continue;
            count += grid[nr * N + nc];
        }
    }
    return count;
}

int main(int argc, char *argv[])
{
    int N           = (argc >= 2) ? atoi(argv[1]) : DEFAULT_N;
    int generations = (argc >= 3) ? atoi(argv[2]) : DEFAULT_GENS;

    int *curr = (int *)malloc((size_t)N * N * sizeof(int));
    int *next = (int *)malloc((size_t)N * N * sizeof(int));
    if (!curr || !next) {
        fprintf(stderr, "malloc failed\n");
        return 1;
    }

    /* Same seed as MPI version — ensures reproducible, comparable output. */
    srand(42);
    for (int i = 0; i < N * N; i++)
        curr[i] = rand() % 2;

    /* Start timer after initialization (mirrors MPI_Wtime placement).  */
    struct timespec ts_start, ts_end;
    clock_gettime(CLOCK_MONOTONIC, &ts_start);

    for (int gen = 0; gen < generations; gen++) {
        for (int r = 0; r < N; r++) {
            for (int c = 0; c < N; c++) {
                int nb   = count_neighbors(curr, r, c, N);
                int cell = curr[r * N + c];
                if (cell)
                    next[r * N + c] = (nb == 2 || nb == 3) ? 1 : 0;
                else
                    next[r * N + c] = (nb == 3) ? 1 : 0;
            }
        }
        /* Swap double buffers */
        int *tmp = curr; curr = next; next = tmp;
    }

    clock_gettime(CLOCK_MONOTONIC, &ts_end);
    double elapsed = (ts_end.tv_sec  - ts_start.tv_sec) +
                     (ts_end.tv_nsec - ts_start.tv_nsec) * 1e-9;

    int live = 0;
    for (int i = 0; i < N * N; i++) live += curr[i];

    printf("Serial Time (%dx%d grid, %d generations): %.3f seconds\n",
           N, N, generations, elapsed);
    printf("Final live cell count: %d\n", live);

    free(curr);
    free(next);
    return 0;
}
