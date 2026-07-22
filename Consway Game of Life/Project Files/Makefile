CC     = gcc
MPICC  = mpicc
CFLAGS = -O2 -Wall -std=c99

.PHONY: all mpi serial clean

all: game_of_life_mpi game_of_life_serial

mpi: game_of_life_mpi

serial: game_of_life_serial

game_of_life_mpi: game_of_life_mpi.c
	$(MPICC) $(CFLAGS) -o $@ $<

game_of_life_serial: game_of_life_serial.c
	$(CC) $(CFLAGS) -o $@ $<

clean:
	rm -f game_of_life_mpi game_of_life_serial
