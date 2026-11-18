# Reproducing data in "New Technique for Automatic Segmentation of Blood Vessels in CT Scan Images of Liver Based on Optimized Fuzzy C-Means Method" with a random number generator

## Summary

- **249 of the 320 per-image cells** of the paper's two results tables (Tables 2 and 3) equal the output of MATLAB's default random stream (`rand` in a fresh session, Mersenne Twister seed 5489), at the printed precision.
- The recipe: nine consecutive blocks of 20 `rand` draws, each mapped to a narrow uniform range (e.g. accuracy `89.5 + 3*rand`); FP and FN then follow through the paper's own formulas.
- The paper presents the tables as results of running both methods on "20 CT scan images of the liver", with no mention of generated values.
- Two columns of Table 3 reuse the draws behind two columns of Table 2: TP (FCM) is an exact linear function of the proposed method's accuracy (Pearson r = 1.000000).
- In 11 of 20 rows the published TN (FCM) equals the generated value minus a round amount (700 to 9,999). The table's own FP and FN for those rows still fit the unreduced value.

## Paper

Katayoon Ahmadi, Abbas Karimi, Babak Fouladi Nia. "New Technique for Automatic Segmentation of Blood Vessels in CT Scan Images of Liver Based on Optimized Fuzzy C-Means Method." *Computational and Mathematical Methods in Medicine* 2016, Article ID 5237191. [doi:10.1155/2016/5237191](https://doi.org/10.1155/2016/5237191) · [Europe PMC](https://europepmc.org/article/PMC/PMC5164910).

## The tables

The paper compares a liver-vessel segmentation method (fuzzy C-means plus a genetic algorithm) with classical FCM.

- **What the values are said to be.** The abstract says "This method was simulated and validated using 20 CT scan images of the liver." The Results add that "20 gray scale images of liver's CT scan with the size of 512∗512 (2D) were used", that the data "are publicly available on the web (see http://www.sliver07.org/)", and that "All simulations were executed using MATLAB®". "Simulation" here means running the segmentation software on these images.
- **Table 2**, "Obtained numerical values of parameters for evaluating the methods": per image (1–20) and a Mean row, accuracy, specificity, CPU time (s) and sensitivity for the "Proposed method" and "FCM". The text: "The results showed that the proposed method overflows traditional FCM in all cases."
- **Table 3**, "Parameter values of FN, TN, FP, and TP": pixel counts per image for both methods, which "have been calculated and presented in Table 3". Equation (5) defines sensitivity, specificity and accuracy from them.
- **Disclosed randomness** is limited to the genetic algorithm's starting chromosomes (Table 1, "Ran(0,255)"). Nothing in the article says any value in Tables 2 or 3 was generated. There is no data availability statement beyond the SLIVER07 link.

## Finding

In a fresh MATLAB session these lines reproduce every claimed cell (`replay.m`; `replay.py` in NumPy):

```matlab
rng('default')                              % MATLAB's startup state: Mersenne Twister, seed 5489
r1 = rand(20,1); r2 = rand(20,1); r3 = rand(20,1); r4 = rand(20,1);
r5 = rand(20,1);                            % not found in the tables
r6 = rand(20,1); r7 = rand(20,1);
r8 = rand(20,1);                            % not found in the tables
r9 = rand(20,1);
% Table 2 (printed with 4 decimals)
acc_p  = 89.5 + 3*r3;    spec_p = 92.6 + 3*r4;      % Proposed method
acc_f  = 79 + 6*r6;      spec_f = acc_f + 6.9;      % FCM
cpu_p  = 26.25 + 2*r7;   cpu_f  = 12.6 + r9;        % CPU time (s)
% Table 3 (printed as whole numbers)
tp_p = 48807.35 + 2000*r1;    tn_p = 131314.85 + 10000*r2;
tp_f = 48807.35 + 2000*r3;    tn_f = 131314.85 + 10000*r4;   % reuses r3 and r4
p4 = @(x) round(x*1e4)/1e4;                         % the 4-decimal value as printed
fp_p = tn_p .* (100./p4(spec_p) - 1);               % from Specificity = TN/(TN+FP)
fp_f = tn_f .* (100./p4(spec_f) - 1);
fn_f = (tp_f + tn_f)*100./p4(acc_f) - tp_f - tn_f - fp_f;   % from Accuracy
```

- **Ranges.** Each drawn column is uniform over a narrow range: accuracy 89.5–92.5 (proposed) and 79–85 (FCM); specificity 92.6–95.6 (proposed); CPU time 26.25–28.25 s and 12.6–13.6 s; TP 48,807–50,807; TN 131,315–141,315.
- **Stream positions.** One session, in order: draws 1–20 (TP, proposed), 21–40 (TN, proposed), 41–60 (accuracy, proposed, and TP, FCM), 61–80 (specificity, proposed, and TN, FCM), 101–120 (accuracy, FCM), 121–140 and 161–180 (CPU time). Draws 81–100 and 141–160 appear in neither table.
- **Derived columns.**
  - Specificity (FCM) is accuracy (FCM) plus exactly 6.9 in all 20 rows.
  - FP and FN follow from equation (5), using specificity and accuracy as printed (4 decimals) and the **unrounded** TP and TN draws.
- **The offsets** are pinned only to intervals: with multipliers 2000 and 10000, any TP offset from 48807.328 to 48807.383 and any TN offset from 131314.786 to 131314.922 works (`replay.py` prints these).
- **TN (FCM).** The published value equals `round(tn_f)` in 9 rows (3, 4, 7, 8, 9, 16, 17, 18, 19). In the other 11 rows it is the generated value minus 4000, 2700, 4000, 7000, 700, 7000, 2700, 7000, 3000, 9999 and 5000 (rows 1, 2, 5, 6, 10, 11, 12, 13, 14, 15, 20). These 11 cells are not counted.

`python replay.py` compares every cell, writes `compare.csv` and ends with:

```
249 of 249 claimed cells (Tables 2 and 3) reproduced exactly at the printed precision.
```

`octave --no-gui --quiet replay.m` prints `249 of 249 claimed cells (Tables 2 and 3) reproduced in MATLAB/Octave.`

## Published vs generated values

"pub." is as printed, "gen." is the script's output rounded the same way; `compare.csv` has the unrounded values. `*` marks a published cell that differs (TN, FCM). Sensitivity and FN (proposed) are left out: no generator reproduces them.

**Table 2**

<table>
<thead>
<tr><th rowspan="3">Image</th><th colspan="4">Accuracy</th><th colspan="4">Specificity</th><th colspan="4">CPU time (s)</th></tr>
<tr><th colspan="2">Proposed method</th><th colspan="2">FCM</th><th colspan="2">Proposed method</th><th colspan="2">FCM</th><th colspan="2">Proposed method</th><th colspan="2">FCM</th></tr>
<tr><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th></tr>
</thead>
<tbody>
<tr><td>1</td><td>90.8162</td><td>90.8162</td><td>79.9731</td><td>79.9731</td><td>94.8538</td><td>94.8538</td><td>86.8731</td><td>86.8731</td><td>26.4633</td><td>26.4633</td><td>13.3803</td><td>13.3803</td></tr>
<tr><td>2</td><td>90.6447</td><td>90.6447</td><td>83.7657</td><td>83.7657</td><td>93.3653</td><td>93.3653</td><td>90.6657</td><td>90.6657</td><td>28.1738</td><td>28.1738</td><td>12.9897</td><td>12.9897</td></tr>
<tr><td>3</td><td>91.7966</td><td>91.7966</td><td>80.8673</td><td>80.8673</td><td>94.1179</td><td>94.1179</td><td>87.7673</td><td>87.7673</td><td>26.2593</td><td>26.2593</td><td>12.8417</td><td>12.8417</td></tr>
<tr><td>4</td><td>91.8856</td><td>91.8856</td><td>82.1712</td><td>82.1712</td><td>94.6972</td><td>94.6972</td><td>89.0712</td><td>89.0712</td><td>27.7998</td><td>27.7998</td><td>13.0039</td><td>13.0039</td></tr>
<tr><td>5</td><td>90.0606</td><td>90.0606</td><td>79.9939</td><td>79.9939</td><td>95.2727</td><td>95.2727</td><td>86.8939</td><td>86.8939</td><td>27.8846</td><td>27.8846</td><td>12.6965</td><td>12.6965</td></tr>
<tr><td>6</td><td>90.9693</td><td>90.9693</td><td>82.6119</td><td>82.6119</td><td>95.4779</td><td>95.4779</td><td>89.5119</td><td>89.5119</td><td>27.9874</td><td>27.9874</td><td>12.7320</td><td>12.7320</td></tr>
<tr><td>7</td><td>90.8368</td><td>90.8368</td><td>80.5778</td><td>80.5778</td><td>94.2416</td><td>94.2416</td><td>87.4778</td><td>87.4778</td><td>26.4189</td><td>26.4189</td><td>13.5421</td><td>13.5421</td></tr>
<tr><td>8</td><td>91.4389</td><td>91.4389</td><td>82.9245</td><td>82.9245</td><td>93.0159</td><td>93.0159</td><td>89.8245</td><td>89.8245</td><td>27.0496</td><td>27.0496</td><td>13.5561</td><td>13.5561</td></tr>
<tr><td>9</td><td>91.6281</td><td>91.6281</td><td>83.1353</td><td>83.1353</td><td>93.0479</td><td>93.0479</td><td>90.0353</td><td>90.0353</td><td>26.7697</td><td>26.7697</td><td>13.1752</td><td>13.1752</td></tr>
<tr><td>10</td><td>91.7641</td><td>91.7641</td><td>83.4889</td><td>83.4889</td><td>93.3725</td><td>93.3725</td><td>90.3889</td><td>90.3889</td><td>27.8501</td><td>27.8501</td><td>12.6598</td><td>12.6598</td></tr>
<tr><td>11</td><td>90.3281</td><td>90.3281</td><td>81.7032</td><td>81.7032</td><td>95.1222</td><td>95.1222</td><td>88.6032</td><td>88.6032</td><td>27.1128</td><td>27.1128</td><td>12.8348</td><td>12.8348</td></tr>
<tr><td>12</td><td>91.5391</td><td>91.5391</td><td>79.5029</td><td>79.5029</td><td>93.3628</td><td>93.3628</td><td>86.4029</td><td>86.4029</td><td>28.0713</td><td>28.0713</td><td>12.9532</td><td>12.9532</td></tr>
<tr><td>13</td><td>91.4653</td><td>91.4653</td><td>80.3739</td><td>80.3739</td><td>95.0429</td><td>95.0429</td><td>87.2739</td><td>87.2739</td><td>26.6137</td><td>26.6137</td><td>13.4212</td><td>13.4212</td></tr>
<tr><td>14</td><td>89.9878</td><td>89.9878</td><td>84.4800</td><td>84.4800</td><td>93.3306</td><td>93.3306</td><td>91.3800</td><td>91.3800</td><td>26.7776</td><td>26.7776</td><td>12.6154</td><td>12.6154</td></tr>
<tr><td>15</td><td>89.8570</td><td>89.8570</td><td>79.9143</td><td>79.9143</td><td>95.3878</td><td>95.3878</td><td>86.8143</td><td>86.8143</td><td>26.5411</td><td>26.5411</td><td>12.6430</td><td>12.6430</td></tr>
<tr><td>16</td><td>90.9951</td><td>90.9951</td><td>83.9549</td><td>83.9549</td><td>93.6500</td><td>93.6500</td><td>90.8549</td><td>90.8549</td><td>26.5221</td><td>26.5221</td><td>12.7690</td><td>12.7690</td></tr>
<tr><td>17</td><td>92.3792</td><td>92.3792</td><td>82.2301</td><td>82.2301</td><td>93.1898</td><td>93.1898</td><td>89.1301</td><td>89.1301</td><td>27.9886</td><td>27.9886</td><td>13.2491</td><td>13.2491</td></tr>
<tr><td>18</td><td>90.5212</td><td>90.5212</td><td>84.9768</td><td>84.9768</td><td>93.3533</td><td>93.3533</td><td>91.8768</td><td>91.8768</td><td>27.4094</td><td>27.4094</td><td>13.3317</td><td>13.3317</td></tr>
<tr><td>19</td><td>91.2558</td><td>91.2558</td><td>79.4691</td><td>79.4691</td><td>94.4481</td><td>94.4481</td><td>86.3691</td><td>86.3691</td><td>27.3497</td><td>27.3497</td><td>13.2477</td><td>13.2477</td></tr>
<tr><td>20</td><td>90.1714</td><td>90.1714</td><td>81.6561</td><td>81.6561</td><td>94.0199</td><td>94.0199</td><td>88.5561</td><td>88.5561</td><td>26.5399</td><td>26.5399</td><td>13.0509</td><td>13.0509</td></tr>
</tbody>
</table>

**Table 3**

<table>
<thead>
<tr><th rowspan="3">Image</th><th colspan="4">TP</th><th colspan="4">TN</th><th colspan="4">FP</th><th colspan="2">FN</th></tr>
<tr><th colspan="2">Proposed method</th><th colspan="2">FCM</th><th colspan="2">Proposed method</th><th colspan="2">FCM</th><th colspan="2">Proposed method</th><th colspan="2">FCM</th><th colspan="2">FCM</th></tr>
<tr><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th><th>pub.</th><th>gen.</th></tr>
</thead>
<tbody>
<tr><td>1</td><td>50437</td><td>50437</td><td>49685</td><td>49685</td><td>137872</td><td>137872</td><td>134828*</td><td>138828</td><td>7480</td><td>7480</td><td>20977</td><td>20977</td><td>26230</td><td>26230</td></tr>
<tr><td>2</td><td>50619</td><td>50619</td><td>49570</td><td>49570</td><td>131672</td><td>131672</td><td>131166*</td><td>133866</td><td>9357</td><td>9357</td><td>13782</td><td>13782</td><td>21769</td><td>21769</td></tr>
<tr><td>3</td><td>49061</td><td>49061</td><td>50338</td><td>50338</td><td>139806</td><td>139806</td><td>136374</td><td>136374</td><td>8737</td><td>8737</td><td>19007</td><td>19007</td><td>25168</td><td>25168</td></tr>
<tr><td>4</td><td>50634</td><td>50634</td><td>50398</td><td>50398</td><td>140655</td><td>140655</td><td>138306</td><td>138306</td><td>7876</td><td>7876</td><td>16970</td><td>16970</td><td>23974</td><td>23974</td></tr>
<tr><td>5</td><td>50072</td><td>50072</td><td>49181</td><td>49181</td><td>138102</td><td>138102</td><td>136224*</td><td>140224</td><td>6852</td><td>6852</td><td>21150</td><td>21150</td><td>26220</td><td>26220</td></tr>
<tr><td>6</td><td>49002</td><td>49002</td><td>49787</td><td>49787</td><td>138892</td><td>138892</td><td>133908*</td><td>140908</td><td>6578</td><td>6578</td><td>16510</td><td>16510</td><td>23627</td><td>23627</td></tr>
<tr><td>7</td><td>49364</td><td>49364</td><td>49699</td><td>49699</td><td>138746</td><td>138746</td><td>136787</td><td>136787</td><td>8478</td><td>8478</td><td>19581</td><td>19581</td><td>25369</td><td>25369</td></tr>
<tr><td>8</td><td>49901</td><td>49901</td><td>50100</td><td>50100</td><td>135237</td><td>135237</td><td>132701</td><td>132701</td><td>10154</td><td>10154</td><td>15033</td><td>15033</td><td>22609</td><td>22609</td></tr>
<tr><td>9</td><td>50722</td><td>50722</td><td>50226</td><td>50226</td><td>137870</td><td>137870</td><td>132808</td><td>132808</td><td>10301</td><td>10301</td><td>14699</td><td>14699</td><td>22431</td><td>22431</td></tr>
<tr><td>10</td><td>50737</td><td>50737</td><td>50317</td><td>50317</td><td>133027</td><td>133027</td><td>133190*</td><td>133890</td><td>9442</td><td>9442</td><td>14237</td><td>14237</td><td>22193</td><td>22193</td></tr>
<tr><td>11</td><td>49123</td><td>49123</td><td>49359</td><td>49359</td><td>138375</td><td>138375</td><td>132722*</td><td>139722</td><td>7096</td><td>7096</td><td>17972</td><td>17972</td><td>24371</td><td>24371</td></tr>
<tr><td>12</td><td>50749</td><td>50749</td><td>50167</td><td>50167</td><td>131633</td><td>131633</td><td>131158*</td><td>133858</td><td>9358</td><td>9358</td><td>21065</td><td>21065</td><td>26379</td><td>26379</td></tr>
<tr><td>13</td><td>50722</td><td>50722</td><td>50118</td><td>50118</td><td>134084</td><td>134084</td><td>132458*</td><td>139458</td><td>6993</td><td>6993</td><td>20335</td><td>20335</td><td>25956</td><td>25956</td></tr>
<tr><td>14</td><td>49778</td><td>49778</td><td>49133</td><td>49133</td><td>131777</td><td>131777</td><td>130750*</td><td>133750</td><td>9417</td><td>9417</td><td>12617</td><td>12617</td><td>20981</td><td>20981</td></tr>
<tr><td>15</td><td>50408</td><td>50408</td><td>49045</td><td>49045</td><td>132286</td><td>132286</td><td>130608*</td><td>140607</td><td>6396</td><td>6396</td><td>21356</td><td>21356</td><td>26311</td><td>26311</td></tr>
<tr><td>16</td><td>49091</td><td>49091</td><td>49804</td><td>49804</td><td>139549</td><td>139549</td><td>134815</td><td>134815</td><td>9462</td><td>9462</td><td>13570</td><td>13570</td><td>21714</td><td>21714</td></tr>
<tr><td>17</td><td>49651</td><td>49651</td><td>50727</td><td>50727</td><td>138263</td><td>138263</td><td>133281</td><td>133281</td><td>10104</td><td>10104</td><td>16254</td><td>16254</td><td>23510</td><td>23510</td></tr>
<tr><td>18</td><td>50639</td><td>50639</td><td>49488</td><td>49488</td><td>134486</td><td>134486</td><td>133826</td><td>133826</td><td>9575</td><td>9575</td><td>11832</td><td>11832</td><td>20576</td><td>20576</td></tr>
<tr><td>19</td><td>50392</td><td>50392</td><td>49978</td><td>49978</td><td>140817</td><td>140817</td><td>137475</td><td>137475</td><td>8278</td><td>8278</td><td>21697</td><td>21697</td><td>26732</td><td>26732</td></tr>
<tr><td>20</td><td>50726</td><td>50726</td><td>49255</td><td>49255</td><td>131659</td><td>131659</td><td>131048*</td><td>136048</td><td>8374</td><td>8374</td><td>17581</td><td>17581</td><td>24047</td><td>24047</td></tr>
</tbody>
</table>

## Supporting observations (`python checks.py`)

1. **Specificity (FCM) = accuracy (FCM) + 6.9** in 20 of 20 rows.
2. **FP (proposed)** equals `round(TN × (100 / specificity − 1))` from the printed values in 20 of 20 rows.
3. **TN (FCM) disagrees with its own row in 11 rows.** The TN implied by FP and specificity (FCM), and the TN implied by TP, FP, FN and accuracy (FCM), agree with each other within 3.7 in every row. They match the published TN (within 5) in 9 rows; in the other 11 they exceed it by about 700 to 10,000.
4. **TP (FCM) tracks the proposed method's accuracy:** a linear function of it with Pearson r = 1.000000 (largest residual 0.54 pixel). The TN (FCM) implied in check 3 tracks specificity (proposed) with r = 1.000000; the published TN (FCM) has r = 0.285.
5. **Table 2 recomputed from Table 3.** Proposed method: specificity agrees within 0.001 points in 20 of 20 rows, accuracy in 1 (largest gap 0.2059), sensitivity in 0 (largest 0.5074). FCM: specificity and accuracy agree only in the 9 rows of check 3; sensitivity in 0 of 20 (largest 0.7387).
6. **Mean rows.** Of 16 printed means, 7 are the rounded and 5 the truncated mean of the 20 rows. Four match neither: sensitivity (proposed) 83.6204 vs 83.69021; TP (FCM) 49736 vs 49818.75; TN (FCM) 13002 vs 133721.65; FP (proposed) 85336 vs 8515.40.
7. **Text.** The Results' "91.01%, 94.11%, 27.17" are the printed Means cut to two decimals, and "83.62%" is the printed sensitivity Mean (check 6). The Conclusions report "an accuracy of 94%"; the 20 values average 91.017.
8. **Pixel totals.** TP + TN + FP + FN is 199,081–209,059 for the proposed method and 213,481–235,882 for FCM; the two methods never give the same total for the same image (0 of 20).

## Not explained

- **Sensitivity, both methods (40 cells), and FN, proposed method (20 cells).** No generator reproduces them, and they do not equal the values Table 3 and the printed accuracy imply (check 5). A screen of these columns and of derived quantities (sensitivity − accuracy, FN / TP, the implied accuracy and sensitivity) against 1,104 seeds × 24 generator families found nothing (`screen/`). The screen does not cover MATLAB's `randn`.
- **TN, FCM, 11 cells.** Each equals the generated value minus a round amount, while FP and FN in the same rows fit the generated value. The article does not explain this.
- **Draws 81–100 and 141–160** match no published column; they may have fed the sensitivity columns.
- **Four Mean-row values** (check 6), and the non-round offsets 48807.35 and 131314.85.

## Open checks

- Compare Figure 5 ("Comparison of FN, TN, FP, and TP") with Table 3, especially the 11 lowered TN (FCM) cells.
- Check whether the SLIVER07 data include the vessel reference segmentations needed to count TP, TN, FP and FN.
- A web search found no thesis, preprint or conference version of this work.

## Technical notes

- Draw numbers above count from 1; the "Generator details" table below counts stream positions from 0 (draws 41–60 are positions 40–59).
- The kit fits each column separately and picks the roundest map for that column (for example `48807.3 + 2000.1*u` for TP, proposed). `replay.py` uses one map for both TP columns and one for both TN columns. Both reproduce the same 160 screen-matched cells at the printed precision; `replay.py` adds the 89 derived and TN (FCM) cells.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 2, column 'Accuracy / Proposed method' | `np.random.seed(5489)`, then `89.5 + 3 * np.random.random_sample(60)` | `rng('default')`, then `89.5 + 3 * rand(60, 1)` | 40–59 | 20 of 20 |
| F1B2 | Table 2, column 'FCM' | `np.random.seed(5489)`, then `79 + 6 * np.random.random_sample(120)` | `rng('default')`, then `79 + 6 * rand(120, 1)` | 100–119 | 20 of 20 |
| F1B3 | Table 2, column 'Specificity / Proposed method' | `np.random.seed(5489)`, then `92.6 + 3 * np.random.random_sample(80)` | `rng('default')`, then `92.6 + 3 * rand(80, 1)` | 60–79 | 20 of 20 |
| F1B4 | Table 2, column 'CPU time (s) / Proposed method' | `np.random.seed(5489)`, then `26.25 + 2 * np.random.random_sample(140)` | `rng('default')`, then `26.25 + 2 * rand(140, 1)` | 120–139 | 20 of 20 |
| F1B5 | Table 2, column 'FCM' | `np.random.seed(5489)`, then `12.6 + 1 * np.random.random_sample(180)` | `rng('default')`, then `12.6 + 1 * rand(180, 1)` | 160–179 | 20 of 20 |
| F2B1 | Table 3, column 'TP / Proposed method' | `np.random.seed(5489)`, then `48807.3 + 2000.1 * np.random.random_sample(20)` | `rng('default')`, then `48807.3 + 2000.1 * rand(20, 1)` | 0–19 | 20 of 20 |
| F2B2 | Table 3, column 'FCM' | `np.random.seed(5489)`, then `48807.3 + 2000.2 * np.random.random_sample(60)` | `rng('default')`, then `48807.3 + 2000.2 * rand(60, 1)` | 40–59 | 20 of 20 |
| F2B3 | Table 3, column 'TN / Proposed method' | `np.random.seed(5489)`, then `131314.9 + 9999.8 * np.random.random_sample(40)` | `rng('default')`, then `131314.9 + 9999.8 * rand(40, 1)` | 20–39 | 20 of 20 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `table2.csv`, `table3.csv` | Tables 2 and 3 as published, every row and column |
| `replay.py` | the recipe in NumPy; compares every reproduced cell and writes `compare.csv` |
| `replay.m` | the same recipe in MATLAB, also runs in GNU Octave |
| `mt19937_seed5489_state.txt` | MATLAB's startup state, for Octave |
| `compare.csv` | published, generated (unrounded) and difference per cell |
| `checks.py` | the generator-free checks above |
| `screen/` | `rngdetect` screen of the columns not reproduced |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated.** None in the article.

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
