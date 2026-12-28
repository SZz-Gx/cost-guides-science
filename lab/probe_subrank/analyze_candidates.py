"""Structure analysis of candidate solutions saved by ensemble.py (candidates/r{r}_s{s}.npy).

Input array shape (3, s, r, r) = [A, B, C]; T[a,b,c] = sum_{x,y,z} A[a,x,y] B[b,x,z] C[c,y,z].
Reports (numerical facts only, no proof):
  * RMS of the saved real solution
  * row-wise dominance statistics of A, B, C
  * thresholded 0/1 candidate: exact integer residual of T(A01,B01,C01) vs delta
  * support table per row (if sparse)
"""
import glob
import json
import os
import sys

import numpy as np


def tensor(A, B, C):
    M = np.einsum('axy,bxz->abyz', A, B)
    return np.einsum('abyz,cyz->abc', M, C)


def rms_real(A, B, C):
    s = A.shape[0]
    R = tensor(A, B, C).astype(float)
    idx = np.arange(s)
    R[idx, idx, idx] -= 1.0
    return float(np.sqrt(np.mean(R * R)))


def rms_int(A0, B0, C0):
    s = A0.shape[0]
    T = np.einsum('axy,bxz,cyz->abc', A0, B0, C0)
    idx = np.arange(s)
    target = np.zeros_like(T)
    target[idx, idx, idx] = 1
    mism = int(np.sum(T != target))
    return mism, int(np.max(np.abs(T - target))) if T.size else 0


def row_stats(X, name):
    s, r, _ = X.shape
    flat = np.abs(X.reshape(s, r * r))
    flat_sorted = np.sort(flat, axis=1)[:, ::-1]
    mx = flat_sorted[:, 0]
    sec = flat_sorted[:, 1]
    ratio = mx / np.maximum(sec, 1e-300)
    n_gt_01 = (flat > 0.1 * mx[:, None]).sum(axis=1)
    n_gt_1e2 = (flat > 0.01 * mx[:, None]).sum(axis=1)
    l2 = np.linalg.norm(X.reshape(s, r * r), axis=1)
    return dict(name=name, min_max=float(mx.min()), max_max=float(mx.max()),
                min_second=float(sec.min()), median_ratio_max_over_second=float(np.median(ratio)),
                min_ratio=float(ratio.min()), counts_gt10pct=sorted(set(int(x) for x in n_gt_01)),
                counts_gt1pct=sorted(set(int(x) for x in n_gt_1e2)),
                row_l2=[float(v) for v in l2], n_entries_gt_0p05=int((flat > 0.05).sum()),
                n_entries=int(flat.size))


def analyze(path, verbose=True):
    arr = np.load(path)
    _, s, r, _ = arr.shape
    A, B, C = arr
    res = dict(file=os.path.basename(path), r=int(r), s=int(s), rms_real=rms_real(A, B, C))
    out = [f"== {res['file']}  r={r} s={s}  RMS(real)={res['rms_real']:.3e}"]
    for X, name in [(A, 'A'), (B, 'B'), (C, 'C')]:
        st = row_stats(X, name)
        res[name + '_stats'] = st
        out.append(f"  {name}: row max in [{st['min_max']:.4f},{st['max_max']:.4f}], "
                   f"min 2nd-largest={st['min_second']:.4f}, ratio max/2nd: median {st['median_ratio_max_over_second']:.3g} "
                   f"min {st['min_ratio']:.3g}; #entries>10%max per row {st['counts_gt10pct']}; "
                   f"#entries>1%max {st['counts_gt1pct']}; total entries>0.05: {st['n_entries_gt_0p05']}/{st['n_entries']}")
    # 0/1 candidate by thresholding at half the row max (then check exact integer tensor)
    cands = {}
    for thr_mode in ['half_row_max', 'argmax_only', 'round']:
        A0 = np.zeros_like(A, dtype=np.int64)
        B0 = np.zeros_like(B, dtype=np.int64)
        C0 = np.zeros_like(C, dtype=np.int64)
        for X, X0 in [(A, A0), (B, B0), (C, C0)]:
            f = X.reshape(s, r * r)
            if thr_mode == 'half_row_max':
                m = np.max(np.abs(f), axis=1, keepdims=True)
                X0.reshape(s, r * r)[:] = (np.abs(f) > 0.5 * m).astype(np.int64)
            elif thr_mode == 'argmax_only':
                idx = np.argmax(np.abs(f), axis=1)
                X0.reshape(s, r * r)[np.arange(s), idx] = 1
            else:
                X0.reshape(s, r * r)[:] = np.rint(f).astype(np.int64)
        mism, maxerr = rms_int(A0, B0, C0)
        nz = [int(X0.sum()) for X0 in (A0, B0, C0)]
        cands[thr_mode] = dict(mismatches=mism, max_abs_dev=maxerr, nnz_A=nz[0], nnz_B=nz[1], nnz_C=nz[2])
        out.append(f"  0/1 candidate [{thr_mode}]: mismatching entries of T vs delta = {mism} (max |dev|={maxerr}), nnz A/B/C = {nz}")
    res['binary_candidates'] = cands
    # supports if sparse (<=3 per row each)
    for thr_mode in ['half_row_max', 'argmax_only']:
        A0 = np.zeros_like(A, dtype=np.int64)
        B0 = np.zeros_like(B, dtype=np.int64)
        C0 = np.zeros_like(C, dtype=np.int64)
        for X, X0 in [(A, A0), (B, B0), (C, C0)]:
            f = X.reshape(s, r * r)
            if thr_mode == 'half_row_max':
                m = np.max(np.abs(f), axis=1, keepdims=True)
                X0.reshape(s, r * r)[:] = (np.abs(f) > 0.5 * m).astype(np.int64)
            else:
                idx = np.argmax(np.abs(f), axis=1)
                X0.reshape(s, r * r)[np.arange(s), idx] = 1
        if cands[thr_mode]['mismatches'] == 0:
            supp = []
            for a in range(s):
                row = []
                for X0 in (A0, B0, C0):
                    nz = np.argwhere(X0[a] != 0)
                    row.append([(int(x), int(y)) for x, y in nz])
                supp.append(row)
            res['exact_binary_support_' + thr_mode] = supp
            out.append(f"  EXACT 0/1 candidate found with rule {thr_mode} (numeric rounding, needs certification)")
    if verbose:
        print('\n'.join(out), flush=True)
    return res, out


if __name__ == '__main__':
    paths = sys.argv[1:] or sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'candidates', '*.npy')))
    results = []
    allout = []
    for p in paths:
        if 'smoke' in p and len(sys.argv) == 1:
            continue
        try:
            res, out = analyze(p)
            results.append(res)
            allout.extend(out)
        except Exception as exc:  # keep going on partial files
            allout.append(f"== {p}: FAILED {exc!r}")
    print('\n'.join(allout))
    if results:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'candidates', 'analysis.json'), 'w') as fh:
            json.dump(results, fh, indent=1)
