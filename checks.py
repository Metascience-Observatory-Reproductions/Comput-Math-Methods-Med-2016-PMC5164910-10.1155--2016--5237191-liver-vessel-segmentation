"""Consistency checks on Tables 2 and 3 of PMC5164910 that need no random-number generator.

Uses only the published values (table2.csv, table3.csv) and numbers quoted from the article.
Run:  python checks.py
"""

import csv
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def load(name):
    rows = list(csv.DictReader(open(HERE / name)))
    body = {k: np.array([float(r[k]) for r in rows[:20]]) for k in rows[0] if k != "row"}
    mean = {k: rows[20][k] for k in rows[0] if k != "row"}
    return body, mean


T2, M2 = load("table2.csv")
T3, M3 = load("table3.csv")
rows = np.arange(1, 21)
trunc = lambda x, d: math.floor(x * 10**d) / 10**d

print("1. Specificity, FCM minus Accuracy, FCM (printed values)")
d = T2["Specificity_FCM"] - T2["Accuracy_FCM"]
print(f"   equals 6.9 in {int(np.sum(np.abs(d - 6.9) < 1e-9))} of 20 rows (min {d.min():.4f}, max {d.max():.4f})")

print("\n2. FP, Proposed method = round(TN x (100 / Specificity - 1)), from printed TN and Specificity")
fp = T3["TN_Proposed"] * (100 / T2["Specificity_Proposed"] - 1)
print(f"   equal in {int(np.sum(np.round(fp) == T3['FP_Proposed']))} of 20 rows; "
      f"largest |published - computed| = {np.max(np.abs(T3['FP_Proposed'] - fp)):.3f}")

print("\n3. TN, FCM: the value implied by FP and Specificity (FCM), and by FP, FN, TP and Accuracy (FCM)")
tn_spec = T3["FP_FCM"] / (100 / T2["Specificity_FCM"] - 1)
a = T2["Accuracy_FCM"] / 100
tn_acc = (a * (T3["TP_FCM"] + T3["FP_FCM"] + T3["FN_FCM"]) - T3["TP_FCM"]) / (1 - a)
gap = tn_spec - T3["TN_FCM"]
print("   row  published  implied(spec)  implied(acc)  implied(spec) - published")
for i in range(20):
    print(f"   {rows[i]:3d}  {T3['TN_FCM'][i]:9.0f}  {tn_spec[i]:13.1f}  {tn_acc[i]:12.1f}  {gap[i]:10.1f}")
same = np.abs(gap) < 5
print(f"   consistent (|gap| < 5) in {int(same.sum())} rows: {list(rows[same])}")
print(f"   other rows, gap rounded to the nearest 100: {[int(round(g, -2)) for g in gap[~same]]}")
print(f"   largest |implied(spec) - implied(acc)| over all rows: {np.max(np.abs(tn_spec - tn_acc)):.1f}")

print("\n4. Columns of Table 3 that are exact linear functions of columns of Table 2")
for x_name, x, y_name, y in [
    ("Accuracy, Proposed", T2["Accuracy_Proposed"], "TP, FCM", T3["TP_FCM"]),
    ("Specificity, Proposed", T2["Specificity_Proposed"], "TN, FCM implied by FP and Specificity (check 3)", tn_spec),
    ("Specificity, Proposed", T2["Specificity_Proposed"], "TN, FCM as published", T3["TN_FCM"]),
]:
    A = np.c_[np.ones(20), x]
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = np.max(np.abs(A @ c - y))
    r = np.corrcoef(x, y)[0, 1]
    print(f"   {y_name} vs {x_name}: slope {c[1]:.2f}, Pearson r = {r:.6f}, largest residual {res:.2f}")

print("\n5. Table 2 recomputed from Table 3 (Specificity = TN/(TN+FP), Sensitivity = TP/(TP+FN),")
print("   Accuracy = (TP+TN)/(TP+TN+FP+FN)), as |recomputed - published| in percentage points")
for m in ("Proposed", "FCM"):
    TP, TN, FP, FN = (T3[f"{k}_{m}"] for k in ("TP", "TN", "FP", "FN"))
    for name, v in [("Specificity", 100 * TN / (TN + FP)), ("Accuracy", 100 * (TP + TN) / (TP + TN + FP + FN)),
                    ("Sensitivity", 100 * TP / (TP + FN))]:
        dd = np.abs(v - T2[f"{name}_{m}"])
        print(f"   {m:8s} {name:11s}: within 0.001 in {int(np.sum(dd < 1e-3)):2d} of 20 rows; largest {dd.max():.4f}")

print("\n6. The Mean rows recomputed from the 20 rows")
print("   column                 printed      mean of rows   printed = rounded / truncated?")
for T, M, dec in [(T2, M2, None), (T3, M3, 0)]:
    for k, v in T.items():
        mu = v.mean()
        p = M[k]
        dp = len(p.split(".")[1]) if "." in p else 0
        how = ("rounded" if abs(round(mu, dp) - float(p)) < 1e-9 else
               "truncated" if abs(trunc(mu, dp) - float(p)) < 1e-9 else "neither")
        print(f"   {k:22s} {p:>10s}  {mu:14.5f}   {how}")

print("\n7. Figures quoted in the text")
for label, quoted, col in [("accuracy (Results)", "91.01", "Accuracy_Proposed"),
                           ("specificity (Results, Abstract, Conclusions)", "94.11", "Specificity_Proposed"),
                           ("CPU time (Results, Abstract)", "27.17", "CPU_time_s_Proposed"),
                           ("sensitivity (Results, Abstract, Conclusions)", "83.62", "Sensitivity_Proposed")]:
    print(f"   {label}: {quoted}; printed Mean {M2[col]}; mean of the 20 rows {T2[col].mean():.5f}")
print("   Conclusions: \"accuracy of 94%\"; mean of the 20 Accuracy, Proposed values "
      f"{T2['Accuracy_Proposed'].mean():.3f}")

print("\n8. Range of every column")
for T in (T2, T3):
    for k, v in T.items():
        print(f"   {k:22s} {v.min():>12g} to {v.max():<12g}")

print("\n9. Pixel totals TP+TN+FP+FN per image (the paper's images are 512 x 512 = 262144 pixels)")
tot = {m: sum(T3[f"{k}_{m}"] for k in ("TP", "TN", "FP", "FN")) for m in ("Proposed", "FCM")}
for m, s in tot.items():
    print(f"   {m:8s}: {s.min():.0f} to {s.max():.0f}")
print(f"   the two methods give the same total for the same image in "
      f"{int(np.sum(tot['Proposed'] == tot['FCM']))} of 20 rows")
