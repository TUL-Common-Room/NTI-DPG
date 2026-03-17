import numpy as np
import time
import threading
from mpi4py import MPI

# Inicializace MPI
comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

# Nastavení parametrů
N = 16  # Velikost matice (pro přehlednost v terminálu nechte malé, pak zvyšte na 600+)
if N % size != 0:
    if rank == 0:
        print(f"Chyba: N ({N}) musí být dělitelné počtem procesů ({size})!")
    exit()

def matrix_multiply_single(A, B):
    """Klasické násobení v jednom vlákně."""
    result = np.zeros((N, N), dtype=int)
    for i in range(N):
        for j in range(N):
            for k in range(N):
                result[i][j] += A[i][k] * B[k][j]
    return result

def thread_worker(start_row, end_row, A, B, result):
    """Pomocná funkce pro vlákna - vypočítá blok řádků."""
    for i in range(start_row, end_row):
        for j in range(N):
            for k in range(N):
                result[i][j] += A[i][k] * B[k][j]

def matrix_multiply_threads(A, B, num_threads=4):
    """Násobení využívající více vláken."""
    result = np.zeros((N, N), dtype=int)
    threads = []
    rows_per_thread = N // num_threads
    
    for t in range(num_threads):
        start = t * rows_per_thread
        end = start + rows_per_thread
        thread = threading.Thread(target=thread_worker, args=(start, end, A, B, result))
        threads.append(thread)
        thread.start()
        
    for thread in threads:
        thread.join()
    return result

if rank == 0:
    # Generování matic
    A = np.random.randint(1, 10, (N, N))
    B = np.random.randint(1, 10, (N, N))
    
    print("--- MATICE A ---")
    print(A)
    print("\n--- MATICE B ---")
    print(B)
    print("-" * 30)

    # 1. JEDNO VLÁKNO
    start = time.perf_counter()
    res_single = matrix_multiply_single(A, B)
    t_single = time.perf_counter() - start
    print(f"Single-thread čas: {t_single:.6f} s")

    # 2. VÍCE VLÁKEN
    start = time.perf_counter()
    res_threads = matrix_multiply_threads(A, B, num_threads=4)
    t_threads = time.perf_counter() - start
    print(f"Multi-thread čas:  {t_threads:.6f} s")

comm.Barrier()
if rank == 0:
    start_mpi = time.perf_counter()

B = comm.bcast(B if rank == 0 else None, root=0)

rows_per_process = N // size
local_A = np.zeros((rows_per_process, N), dtype=int)
comm.Scatter(A if rank == 0 else None, local_A, root=0)

local_res = np.zeros((rows_per_process, N), dtype=int)
for i in range(rows_per_process):
    for j in range(N):
        for k in range(N):
            local_res[i][j] += local_A[i][k] * B[k][j]

final_res_mpi = np.zeros((N, N), dtype=int) if rank == 0 else None
comm.Gather(local_res, final_res_mpi, root=0)

if rank == 0:
    t_mpi = time.perf_counter() - start_mpi
    print(f"MPI čas ({size} proc): {t_mpi:.6f} s")
    print("-" * 30)
    print("\n--- VÝSLEDNÁ MATICE (MPI) ---")
    print(final_res_mpi)
    
    # Ověření správnosti
    if np.array_equal(res_single, final_res_mpi):
        print("\nStatus: OK (Výsledky se shodují)")