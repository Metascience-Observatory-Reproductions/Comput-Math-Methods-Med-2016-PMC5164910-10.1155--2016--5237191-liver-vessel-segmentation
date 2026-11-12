% Regenerate Tables 2 and 3 of PMC5164910 (Ahmadi, Karimi & Fouladi Nia 2016,
% doi:10.1155/2016/5237191) from MATLAB's default random stream.
% Runs in MATLAB, or in GNU Octave:  octave --no-gui --quiet replay.m
% Octave's own default stream differs, so under Octave the MATLAB startup state
% (Mersenne Twister, seed 5489) is loaded from mt19937_seed5489_state.txt.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end

% --- the generating recipe: nine blocks of 20 draws ---------------------------
r1 = rand(20,1); r2 = rand(20,1); r3 = rand(20,1); r4 = rand(20,1);
r5 = rand(20,1);                       % draws 81-100: not found in either table
r6 = rand(20,1); r7 = rand(20,1);
r8 = rand(20,1);                       % draws 141-160: not found in either table
r9 = rand(20,1);

% Table 2 (4 decimals)
acc_p  = 89.5 + 3*r3;                  % Accuracy, Proposed method
spec_p = 92.6 + 3*r4;                  % Specificity, Proposed method
acc_f  = 79 + 6*r6;                    % Accuracy, FCM
spec_f = acc_f + 6.9;                  % Specificity, FCM
cpu_p  = 26.25 + 2*r7;                 % CPU time (s), Proposed method
cpu_f  = 12.6 + r9;                    % CPU time (s), FCM

% Table 3 (whole numbers)
p4 = @(x) round(x*1e4)/1e4;            % a value as printed with 4 decimals
tp_p = 48807.35 + 2000*r1;             % TP, Proposed method
tn_p = 131314.85 + 10000*r2;           % TN, Proposed method
tp_f = 48807.35 + 2000*r3;             % TP, FCM (same draws as Accuracy, Proposed)
tn_f = 131314.85 + 10000*r4;           % TN, FCM (same draws as Specificity, Proposed)
fp_p = tn_p .* (100 ./ p4(spec_p) - 1);
fp_f = tn_f .* (100 ./ p4(spec_f) - 1);
fn_f = (tp_f + tn_f) * 100 ./ p4(acc_f) - tp_f - tn_f - fp_f;

% --- compare with the published tables ----------------------------------------
fid = fopen('table2.csv'); fgetl(fid); T2 = zeros(20,8);
for i = 1:20, s = strsplit(fgetl(fid), ','); T2(i,:) = str2double(s(2:9)); end
fclose(fid);
fid = fopen('table3.csv'); fgetl(fid); T3 = zeros(20,8);
for i = 1:20, s = strsplit(fgetl(fid), ','); T3(i,:) = str2double(s(2:9)); end
fclose(fid);

% columns of table2.csv: AccP AccF SpecP SpecF CPUP CPUF SensP SensF
% columns of table3.csv: TPP TPF TNP TNF FPP FPF FNP FNF
gen  = {acc_p, acc_f, spec_p, spec_f, cpu_p, cpu_f, tp_p, tp_f, tn_p, tn_f, fp_p, fp_f, fn_f};
pub  = {T2(:,1), T2(:,2), T2(:,3), T2(:,4), T2(:,5), T2(:,6), ...
        T3(:,1), T3(:,2), T3(:,3), T3(:,4), T3(:,5), T3(:,6), T3(:,8)};
dec  = [4 4 4 4 4 4 0 0 0 0 0 0 0];
tn_fcm_claimed = [3 4 7 8 9 16 17 18 19];   % TN, FCM: the 9 rows that equal the draw
n_ok = 0; n = 0;
for k = 1:numel(gen)
  rows = 1:20;
  if k == 10, rows = tn_fcm_claimed; end
  for i = rows
    printed = str2double(sprintf(['%.' num2str(dec(k)) 'f'], gen{k}(i)));
    n = n + 1;
    n_ok = n_ok + (abs(printed - pub{k}(i)) < 1e-9);
  end
end
fprintf('%d of %d claimed cells (Tables 2 and 3) reproduced in MATLAB/Octave.\n', n_ok, n);
if n_ok < n, exit(1); end
