#!/usr/bin/env bash
# Reproduce the subrank probe (run from lab/probe_subrank).
# Environment: Python 3.11 with numpy 2.4.4 / scipy 1.17.1.  All runs single-threaded BLAS.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
PY="py -3.11 -B"

# r=4
$PY ensemble.py --r 4 --s 8  --budget 25  --sweeps 4000 --nfev 60 --out res_r4.jsonl
$PY ensemble.py --r 4 --s 9  --budget 110 --sweeps 4000 --nfev 80 --out res_r4.jsonl
$PY ensemble.py --r 4 --s 10 --budget 120 --sweeps 4000 --nfev 80 --out res_r4_s10.jsonl
$PY ensemble.py --r 4 --s 11 --budget 120 --sweeps 4000 --nfev 80 --out res_r4_s11.jsonl
$PY ensemble.py --r 4 --s 12 --budget 120 --sweeps 4000 --nfev 80 --out res_r4_s12.jsonl
# r=5
$PY ensemble.py --r 5 --s 8  --budget 30  --sweeps 1500 --nfev 60 --method trf --out res_r5_s8.jsonl
$PY ensemble.py --r 5 --s 9  --budget 120 --sweeps 2500 --nfev 60 --out res_r5_s9.jsonl
$PY ensemble.py --r 5 --s 10 --budget 120 --sweeps 2500 --nfev 60 --out res_r5_s10.jsonl
$PY ensemble.py --r 5 --s 11 --budget 120 --sweeps 2500 --nfev 60 --out res_r5_s11.jsonl
$PY ensemble.py --r 5 --s 12 --budget 120 --sweeps 2500 --nfev 60 --out res_r5_s12.jsonl
# small sanity
$PY solver.py --r 2 --s 2 --restarts 3 --maxnfev 200 --timelimit 20
$PY solver.py --r 3 --s 6 --restarts 2 --maxnfev 600 --timelimit 30 --seed 1
# combinatorial layer
$PY wcalc.py
