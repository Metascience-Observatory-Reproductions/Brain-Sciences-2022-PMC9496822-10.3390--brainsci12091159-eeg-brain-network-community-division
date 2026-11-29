% Regenerate the MFMICD points of Figure 6 (PMC9496822, Brain Sci 2022, 12(9), 1159) and compare them
% with the points read from the PDF. Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave has no rng('default'), so the same Mersenne Twister state is loaded from
% mt19937_seed5489_state.txt (624 state words plus the position word, as Octave expects); the first
% two draws are then 0.8147 and 0.9058, MATLAB's well-known first values.
%
%   Figure 6a, MFMICD (Q):   Q   = 0.52  + 0.12 * r(57:72)
%   Figure 6b, MFMICD (NMI): NMI = 0.385 + 0.01 * r(73:88)     (r = rand(88,1), 1-based)
%
% The published values are marker positions read from the PDF (extract_figure_points.py), in axis
% units; the tolerance is 0.01 pt on the page, converted with each panel's own scale.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
r = rand(88, 1);
fprintf('first draws: %.4f %.4f\n', r(1), r(2));

fid = fopen('Brain-Sciences-2022-PMC9496822-10.3390--brainsci12091159-eeg-brain-network-community-division.csv');
fgetl(fid);
panel = {}; series = {}; y = []; v = [];
while true
  ln = fgetl(fid);
  if ~ischar(ln), break; end
  f = strsplit(ln, ',');
  panel{end+1} = f{2}; series{end+1} = f{3};
  y(end+1) = str2double(f{6}); v(end+1) = str2double(f{7});
end
fclose(fid);
panel = char(panel); series = series(:)';

ok = 0; n = 0;
recipes = {'a', 'Q', 0.52, 0.12, 56; 'b', 'NMI', 0.385, 0.01, 72};
for k = 1:2
  p = recipes{k, 1}; lo = recipes{k, 3}; span = recipes{k, 4}; start = recipes{k, 5};
  inpanel = (panel == p)';
  c = polyfit(y(inpanel), v(inpanel), 1);
  tol = 0.01 * abs(c(1));
  sel = inpanel & strcmp(series, 'MFMICD');
  pub = v(sel)';
  gen = lo + span * r(start+1:start+16);
  good = abs(pub - gen) <= tol;
  fprintf('Figure 6%s MFMICD (%s): %d of %d points within 0.01 pt; largest |published - generated| = %.2e\n', ...
          p, recipes{k, 2}, nnz(good), numel(good), max(abs(pub - gen)));
  ok = ok + nnz(good); n = n + numel(good);
end
fprintf('\n%d of %d MFMICD points of Figure 6 within 0.01 pt of 0.52 + 0.12 u (draws 56-71) and 0.385 + 0.01 u (draws 72-87), seed 5489.\n', ok, n);
