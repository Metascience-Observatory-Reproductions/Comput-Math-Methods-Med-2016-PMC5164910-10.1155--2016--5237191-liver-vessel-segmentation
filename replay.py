"""Regenerate Tables 2 and 3 of PMC5164910 from MATLAB's default random stream.

Paper: Ahmadi K, Karimi A, Fouladi Nia B. "New Technique for Automatic Segmentation of Blood
Vessels in CT Scan Images of Liver Based on Optimized Fuzzy C-Means Method." Computational and
Mathematical Methods in Medicine 2016, Article ID 5237191. https://doi.org/10.1155/2016/5237191

MATLAB's `rand` in a fresh session (or after `rng('default')`) is the Mersenne Twister seeded
with 5489, and each double is built from two 32-bit outputs exactly as NumPy's legacy
`RandomState.random_sample` builds it. So `np.random.RandomState(5489).random_sample()` gives the
same doubles as MATLAB's `rand`. `replay.m` is the MATLAB / GNU Octave version.

Every published cell of Tables 2 and 3 that the recipe reproduces is checked; the cells it does
not reproduce are written to compare.csv too (TN, FCM) or listed under "Not explained" in the
README (both Sensitivity columns and FN, Proposed method).

Run:  python replay.py      (needs only numpy; exits non-zero if any claimed cell fails)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sci = lambda d: "0" if d == 0 else f"{d:.2e}"   # published minus generated
r4 = lambda x: np.array([float(f"{v:.4f}") for v in x])   # a value as printed with 4 decimals

# --- the generating recipe (one session, nine blocks of 20 draws) -------------------------
rs = np.random.RandomState(5489)          # MATLAB: rng('default')  (or a fresh session)
r = [rs.random_sample(20) for _ in range(9)]   # MATLAB: r1 = rand(20,1); ... r9 = rand(20,1)
# r[4] (draws 81-100) and r[7] (draws 141-160) are not found in either table

# Table 2 (printed with 4 decimals)
acc_p = 89.5 + 3 * r[2]                   # Accuracy, Proposed method     (draws 41-60)
spec_p = 92.6 + 3 * r[3]                  # Specificity, Proposed method  (draws 61-80)
acc_f = 79 + 6 * r[5]                     # Accuracy, FCM                 (draws 101-120)
spec_f = acc_f + 6.9                      # Specificity, FCM = Accuracy, FCM + 6.9
cpu_p = 26.25 + 2 * r[6]                  # CPU time (s), Proposed method (draws 121-140)
cpu_f = 12.6 + 1 * r[8]                   # CPU time (s), FCM             (draws 161-180)

# Table 3 (printed as whole numbers)
tp_p = 48807.35 + 2000 * r[0]             # TP, Proposed method (draws 1-20)
tn_p = 131314.85 + 10000 * r[1]           # TN, Proposed method (draws 21-40)
tp_f = 48807.35 + 2000 * r[2]             # TP, FCM: the same draws as Accuracy, Proposed
tn_f = 131314.85 + 10000 * r[3]           # TN, FCM: the same draws as Specificity, Proposed
# FP and FN follow from the specificity and accuracy as printed (4 decimals) and the unrounded
# TP and TN: Specificity = TN/(TN+FP), Accuracy = (TP+TN)/(TP+TN+FP+FN)
fp_p = tn_p * (100 / r4(spec_p) - 1)
fp_f = tn_f * (100 / r4(spec_f) - 1)
fn_f = (tp_f + tn_f) * 100 / r4(acc_f) - tp_f - tn_f - fp_f

# --- compare with the published tables -----------------------------------------------------
t2 = list(csv.DictReader(open(HERE / "table2.csv")))[:20]
t3 = list(csv.DictReader(open(HERE / "table3.csv")))[:20]
cols = [  # (table, column, generated, decimals)
    (t2, "Accuracy_Proposed", acc_p, 4), (t2, "Accuracy_FCM", acc_f, 4),
    (t2, "Specificity_Proposed", spec_p, 4), (t2, "Specificity_FCM", spec_f, 4),
    (t2, "CPU_time_s_Proposed", cpu_p, 4), (t2, "CPU_time_s_FCM", cpu_f, 4),
    (t3, "TP_Proposed", tp_p, 0), (t3, "TP_FCM", tp_f, 0),
    (t3, "TN_Proposed", tn_p, 0), (t3, "TN_FCM", tn_f, 0),
    (t3, "FP_Proposed", fp_p, 0), (t3, "FP_FCM", fp_f, 0), (t3, "FN_FCM", fn_f, 0),
]
# TN, FCM: the published value equals the generated one in 9 rows; in the other 11 it is the
# generated value minus a round amount (see checks.py). Only the 9 equal cells are claimed.
TN_FCM_CLAIMED = {3, 4, 7, 8, 9, 16, 17, 18, 19}

out = [{"row": i + 1} for i in range(20)]
tally = {}
for tab, col, g, dec in cols:
    for i in range(20):
        txt = tab[i][col]
        p = float(txt)
        printed = f"{g[i]:.{dec}f}"
        claimed = col != "TN_FCM" or (i + 1) in TN_FCM_CLAIMED
        ok = abs(float(printed) - p) < 1e-9
        out[i][f"{col}_published"] = txt
        out[i][f"{col}_generated"] = repr(float(g[i]))
        out[i][f"{col}_diff"] = sci(p - float(g[i]))
        t = tally.setdefault(col, [0, 0, 0])
        t[0] += claimed and ok
        t[1] += claimed
        t[2] += (not claimed) and ok

with open(HERE / "compare.csv", "w", newline="") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

n_ok = sum(t[0] for t in tally.values())
n = sum(t[1] for t in tally.values())
for col, (a, b, extra) in tally.items():
    note = f"  ({20 - b} other cells not claimed; {extra} of them equal)" if b < 20 else ""
    print(f"{col:22s} {a:2d} of {b:2d} reproduced{note}")

# The offsets 48807.35 and 131314.85 are one choice: with multipliers 2000 and 10000, any offset
# in the intervals below reproduces every claimed TP (40 cells) and TN (29 cells).
def interval(pairs, b):
    lo = max(p - 0.5 - b * u for p, u in pairs)
    hi = min(p + 0.5 - b * u for p, u in pairs)
    return lo, hi
tp_pairs = [(float(t3[i][c]), r[k][i]) for c, k in (("TP_Proposed", 0), ("TP_FCM", 2)) for i in range(20)]
tn_pairs = [(float(t3[i]["TN_Proposed"]), r[1][i]) for i in range(20)] + \
           [(float(t3[i - 1]["TN_FCM"]), r[3][i - 1]) for i in sorted(TN_FCM_CLAIMED)]
print("\nTP offset with 2000 x draw:  %.3f to %.3f" % interval(tp_pairs, 2000))
print("TN offset with 10000 x draw: %.3f to %.3f" % interval(tn_pairs, 10000))
print("TN, FCM published - generated, rows not claimed: " + ", ".join(
    f"row {i + 1}: {float(t3[i]['TN_FCM']) - round(tn_f[i]):.0f}" for i in range(20) if i + 1 not in TN_FCM_CLAIMED))
print(f"\n{n_ok} of {n} claimed cells (Tables 2 and 3) reproduced exactly at the printed precision.")
sys.exit(0 if n_ok == n else 1)
