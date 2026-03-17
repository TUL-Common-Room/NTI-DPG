# Cvičení 2

## Zadání
- Vytvořte aplikaci která bude implementovat vám již námé 2 řadící algoritmy - QuickSort a MergeSort - s následujícími parametry:
    - Vygenerujete si pole či obdobnou kolekci 1.000 náhodných čísel v rozmezí 1 - 10.000. Vygenerované hodnoty budou jedinečné.
    - Implementujte tyto algoritmy:
        - QuickSort v jednom vlákně
        - QuickSort jako multithread
        - QuickSort v MPI
        - MergeSort v jednom vlákně
        - MergeSort jako multithread
        - MergeSort v MPI
    - Pomocí každého algoritmu seřaďte výše uvedenou řadu hodnot.
    - Pro každý algoritmus zaznamenejte dobu trvání běhu
    - Zkontrolujte seřazené hodnoty a srovnejte časy běhu jednotlivých algoritmů

V rámci tohoto úkolu nic neodevzdáváte - budu provádět průběžnou kontrolu na cvičení.


## Output
(env) kevin-danek@pop-os:~/Prace/DPG/cviceni_2$ mpiexec -n 4 python main.py
Spuštěno přes MPI. Celkem procesů (uzlů): 4
Generuji 1000 unikátních čísel (1 - 10000)...

======================================================================
Algoritmus                     | Průměrný čas (s)   | Status
======================================================================
QuickSort - Single Thread      | 0.000755           | OK
QuickSort - Multi Thread       | 0.001653           | OK
QuickSort - MPI (mpi4py)       | 0.000372           | OK
MergeSort - Single Thread      | 0.001595           | OK
MergeSort - Multi Thread       | 0.003314           | OK
MergeSort - MPI (mpi4py)       | 0.000457           | OK
======================================================================