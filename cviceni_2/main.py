import sys
import random
import time
import threading
from mpi4py import MPI

# Zvýšení limitu rekurze pro QuickSort (pro jistotu u hlubších zanoření)
sys.setrecursionlimit(2500)

# Inicializace MPI
comm = MPI.COMM_WORLD
rank = comm.Get_rank()  # ID aktuálního procesu (0 je Master)
size = comm.Get_size()  # Celkový počet spuštěných procesů

def quick_sort_single(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quick_sort_single(left) + middle + quick_sort_single(right)

def quick_sort_multi(arr, depth=0):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]

    if depth < 2:
        res_left, res_right = [], []
        def sort_left(): nonlocal res_left; res_left = quick_sort_multi(left, depth + 1)
        def sort_right(): nonlocal res_right; res_right = quick_sort_multi(right, depth + 1)

        t1 = threading.Thread(target=sort_left)
        t2 = threading.Thread(target=sort_right)
        t1.start(); t2.start()
        t1.join(); t2.join()
        return res_left + middle + res_right
    else:
        return quick_sort_single(left) + middle + quick_sort_single(right)

def merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

def merge_sort_single(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    return merge(merge_sort_single(arr[:mid]), merge_sort_single(arr[mid:]))

def merge_sort_multi(arr, depth=0):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    if depth < 2:
        res_left, res_right = [], []
        def sort_left(): nonlocal res_left; res_left = merge_sort_multi(arr[:mid], depth + 1)
        def sort_right(): nonlocal res_right; res_right = merge_sort_multi(arr[mid:], depth + 1)
        t1 = threading.Thread(target=sort_left)
        t2 = threading.Thread(target=sort_right)
        t1.start(); t2.start()
        t1.join(); t2.join()
        return merge(res_left, res_right)
    else:
        return merge(merge_sort_single(arr[:mid]), merge_sort_single(arr[mid:]))

def mpi_sort(data, use_merge=False):
    # 1. Master připraví bloky dat (Scatter)
    if rank == 0:
        chunk_size = len(data) // size
        chunks = [data[i * chunk_size:(i + 1) * chunk_size] for i in range(size - 1)]
        chunks.append(data[(size - 1) * chunk_size:]) # Poslední proces vezme zbytek
    else:
        chunks = None

    # 2. Rozeslání dat všem procesům
    local_chunk = comm.scatter(chunks, root=0)

    # 3. Každý proces si lokálně seřadí svou část
    if use_merge:
        local_chunk = merge_sort_single(local_chunk)
    else:
        local_chunk = quick_sort_single(local_chunk)

    # 4. Sběr dat zpět k Masterovi (Gather)
    gathered_chunks = comm.gather(local_chunk, root=0)

    # 5. Master sloučí přijaté bloky
    if rank == 0:
        result = []
        for chunk in gathered_chunks:
            result = merge(result, chunk)
        return result
    return None

def benchmark_local(name, func, original_data, iterations):
    if rank != 0: return
    start = time.perf_counter()
    status = "CHYBA"
    for i in range(iterations):
        res = func(original_data.copy())
        if i == iterations - 1 and res == sorted(original_data):
            status = "OK"
    avg_time = (time.perf_counter() - start) / iterations
    print(f"{name:<30} | {avg_time:<18.6f} | {status}")

def benchmark_mpi(name, use_merge, original_data, iterations):
    if rank == 0:
        start = time.perf_counter()
        status = "CHYBA"

    for i in range(iterations):
        # Pouze Master předává plná data, ostatní dávají None
        data_to_sort = original_data.copy() if rank == 0 else None
        res = mpi_sort(data_to_sort, use_merge)
        
        if rank == 0 and i == iterations - 1 and res == sorted(original_data):
            status = "OK"

    if rank == 0:
        avg_time = (time.perf_counter() - start) / iterations
        print(f"{name:<30} | {avg_time:<18.6f} | {status}")


if __name__ == '__main__':
    iterations = 200
    original_data = None

    # Pouze Master komunikuje s uživatelem a generuje data
    if rank == 0:
        print(f"Spuštěno přes MPI. Celkem procesů (uzlů): {size}")
        print("Generuji 1000 unikátních čísel (1 - 10000)...")
        original_data = random.sample(range(1, 10001), 1000)
        
        print("\n======================================================================")
        print(f"{'Algoritmus':<30} | {'Průměrný čas (s)':<18} | Status")
        print("======================================================================")

    benchmark_local("QuickSort - Single Thread", quick_sort_single, original_data, iterations)
    benchmark_local("QuickSort - Multi Thread", quick_sort_multi, original_data, iterations)
    
    benchmark_mpi("QuickSort - MPI (mpi4py)", False, original_data, iterations)
    
    benchmark_local("MergeSort - Single Thread", merge_sort_single, original_data, iterations)
    benchmark_local("MergeSort - Multi Thread", merge_sort_multi, original_data, iterations)
    
    benchmark_mpi("MergeSort - MPI (mpi4py)", True, original_data, iterations)

    if rank == 0:
        print("======================================================================")