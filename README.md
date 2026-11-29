# Reproducing data in "Emotional Brain Network Community Division Study Based on an Improved Immunogenetic Algorithm" with a random number generator

**Summary**

- The 32 plotted points of the proposed method's curve (MFMICD) in Figure 6 (panel a, modularity Q, and panel b, NMI, for subjects 1–16) equal `0.52 + 0.12 u` and `0.385 + 0.01 u`, where `u` are 32 consecutive draws (positions 56–87, 0-based) of MATLAB's default generator (Mersenne Twister, seed 5489). `python replay.py` and `replay.m` reproduce all 32.
- The figure presents the curves as "Q and NMI averaged" over 50 independent runs of each algorithm on EEG data. The paper does not say the values were simulated; its data are "available upon request".
- The fitted bounds are round numbers (0.520001 and 0.639997; 0.385000 and 0.395000), and no other start position among the first 20,000 draws comes close.
- The two comparison curves of the same figure (GAcut, Ncut; 64 points) are **not** reproduced and read as values with 2–4 decimals, whereas the MFMICD points are unrounded.
- These are marker positions in a vector figure, not printed digits: the match is to the PDF's coordinate resolution (largest difference 0.0022 pt on the page), not to a printed rounding step.

## Paper

Zhao R., Zhang T., Zhou S., Huang L. "Emotional Brain Network Community Division Study Based on an Improved Immunogenetic Algorithm". *Brain Sciences* 2022, 12(9), 1159. DOI: [10.3390/brainsci12091159](https://doi.org/10.3390/brainsci12091159) · Europe PMC: [PMC9496822](https://europepmc.org/article/PMC/PMC9496822)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Figure 6 (page 10) compares three community-division algorithms, MFMICD (the paper's method), Ncut and GAcut, on 16 subjects of the DEAP EEG database. Panel (a) has the y axis "Q", panel (b) "NMI", both against "Subject Number".

- Caption: "Figure 6. Performance comparison of MFMICD algorithm with Ncut and GAcut algorithms: (a) the evaluation function is Q; (b) the evaluation function is NMI."
- Section 3.2: "The MFMICD was compared to Ncut and Genetic Algorithm Cut (GAcut) algorithms on brain networks in the dataset, where the experimental participants' EEG data came from individuals with participants 1 through 16 watching, and the algorithm was run 50 times independently, with Q and NMI averaged and the relationship plotted as shown in Figure 6." It continues: "The MFMICD algorithm surpasses the other two algorithms in both Q and NMI metrics, and the algorithm is resilient and may be employed for later brain functional network division, according to the experimental data."
- Section 1: "Q measures the strength of the structure inside each community in the network, while NMI assesses the degree of similarity between the communities produced by the algorithm and the actual community division."
- Section 2.2.2: "The DEAP dataset was preprocessed with the EEGLAB tool in MATLAB."
- Data availability: "The data presented in this study are available upon request from the corresponding author."
- The only random numbers the paper mentions are inside the algorithm (Section 2.4.2: "Each round generates a uniform random number between [0, 1], which is used as a selection pointer to determine the selected individuals."), not as a source of the plotted Q and NMI values. No supplementary file exists.

## Finding

The 32 points are reproduced by these lines run in a fresh MATLAB session:

```matlab
rng('default');                       % MATLAB's startup state: Mersenne Twister, seed 5489
r = rand(88, 1);                      % the first 88 draws
Q   = 0.52  + 0.12 * r(57:72);        % Figure 6a, MFMICD, subjects 1-16 (draws 56-71, 0-based)
NMI = 0.385 + 0.01 * r(73:88);        % Figure 6b, MFMICD, subjects 1-16 (draws 72-87, 0-based)
disp([Q NMI])
```

- Each series is 16 consecutive draws in subject order, one per plotted marker. Q is uniform on 0.52–0.64 and NMI uniform on 0.385–0.395. The second block follows the first directly (draws 72–87 after 56–71), so one program drew both in order; draws 0–55 and 88 onwards are not found in any plotted series of the paper (`checks.py`, item 6).
- An unconstrained fit gives lo and hi of 0.520001 and 0.639997 (Q) and 0.385000 and 0.395000 (NMI), within 1e-5 of round numbers, with largest residuals of 0.0016 and 0.0017 pt (item 1). Among the first 20,000 draws, the next-best start position correlates at |r| = 0.870 (Q) and 0.858 (NMI) against 1.000000 for the two found (item 2).
- The paper does not state that the values were simulated.
- In GNU Octave `rng('default')` is a different stream from MATLAB's, so the block above only checks that it runs; `replay.m` loads MATLAB's state from `mt19937_seed5489_state.txt` and gives MATLAB's first draws (0.8147, 0.9058).

**Tolerance.** `extract_figure_points.py` reads each marker's centre from the PDF's vector graphics and converts it to axis units with the 8 major tick marks of its y axis (largest tick residual 3.7e-06 in Q, 4.9e-07 in NMI). A marker has no printed digits, so `replay.py` accepts 0.01 pt (2.9e-05 Q units, 2.9e-06 NMI units); the largest difference is 6.4e-06 Q and 4.8e-07 NMI, i.e. 0.0022 pt and 0.0017 pt. The replay kit generated by the screen reports "0 of 29" because it compares at a 1e-8 tolerance; this is an artefact of reading dots from a PDF, not a mismatch; the "Generator details" table below shows the same "0 of 15" and "0 of 14" for that reason.

`python replay.py` (NumPy only) and `octave --no-gui --quiet replay.m` both end with:

```
32 of 32 MFMICD points of Figure 6 within 0.01 pt of 0.52 + 0.12 u (draws 56-71) and 0.385 + 0.01 u (draws 72-87), seed 5489.
```

## Published vs generated values

All 16 subjects of both panels; `published` is read off the y axis of the PDF, `generated` is `lo + (hi − lo) · u`. `compare.csv` has the unrounded values and the differences.

<table>
  <thead>
    <tr><th rowspan="2">Subject number</th><th colspan="3">Figure 6a, MFMICD: Q (draw)</th><th colspan="3">Figure 6b, MFMICD: NMI (draw)</th></tr>
    <tr><th>published</th><th>generated</th><th>draw</th><th>published</th><th>generated</th><th>draw</th></tr>
  </thead>
  <tbody>
    <tr><td align="center">1</td><td align="right">0.63516</td><td align="right">0.63517</td><td align="right">56</td><td align="right">0.393143</td><td align="right">0.393143</td><td align="right">72</td></tr>
    <tr><td align="center">2</td><td align="right">0.56085</td><td align="right">0.56085</td><td align="right">57</td><td align="right">0.387436</td><td align="right">0.387435</td><td align="right">73</td></tr>
    <tr><td align="center">3</td><td align="right">0.59023</td><td align="right">0.59023</td><td align="right">58</td><td align="right">0.394292</td><td align="right">0.394293</td><td align="right">74</td></tr>
    <tr><td align="center">4</td><td align="right">0.54686</td><td align="right">0.54686</td><td align="right">59</td><td align="right">0.388500</td><td align="right">0.388500</td><td align="right">75</td></tr>
    <tr><td align="center">5</td><td align="right">0.61015</td><td align="right">0.61015</td><td align="right">60</td><td align="right">0.386966</td><td align="right">0.386966</td><td align="right">76</td></tr>
    <tr><td align="center">6</td><td align="right">0.55061</td><td align="right">0.55061</td><td align="right">61</td><td align="right">0.387511</td><td align="right">0.387511</td><td align="right">77</td></tr>
    <tr><td align="center">7</td><td align="right">0.58072</td><td align="right">0.58071</td><td align="right">62</td><td align="right">0.391161</td><td align="right">0.391160</td><td align="right">78</td></tr>
    <tr><td align="center">8</td><td align="right">0.60389</td><td align="right">0.60389</td><td align="right">63</td><td align="right">0.389733</td><td align="right">0.389733</td><td align="right">79</td></tr>
    <tr><td align="center">9</td><td align="right">0.62691</td><td align="right">0.62691</td><td align="right">64</td><td align="right">0.388516</td><td align="right">0.388517</td><td align="right">80</td></tr>
    <tr><td align="center">10</td><td align="right">0.63511</td><td align="right">0.63511</td><td align="right">65</td><td align="right">0.393308</td><td align="right">0.393308</td><td align="right">81</td></tr>
    <tr><td align="center">11</td><td align="right">0.58566</td><td align="right">0.58567</td><td align="right">66</td><td align="right">0.390853</td><td align="right">0.390853</td><td align="right">82</td></tr>
    <tr><td align="center">12</td><td align="right">0.53663</td><td align="right">0.53663</td><td align="right">67</td><td align="right">0.390498</td><td align="right">0.390497</td><td align="right">83</td></tr>
    <tr><td align="center">13</td><td align="right">0.53792</td><td align="right">0.53792</td><td align="right">68</td><td align="right">0.394172</td><td align="right">0.394172</td><td align="right">84</td></tr>
    <tr><td align="center">14</td><td align="right">0.55090</td><td align="right">0.55090</td><td align="right">69</td><td align="right">0.387858</td><td align="right">0.387858</td><td align="right">85</td></tr>
    <tr><td align="center">15</td><td align="right">0.62088</td><td align="right">0.62089</td><td align="right">70</td><td align="right">0.392572</td><td align="right">0.392572</td><td align="right">86</td></tr>
    <tr><td align="center">16</td><td align="right">0.55051</td><td align="right">0.55051</td><td align="right">71</td><td align="right">0.392537</td><td align="right">0.392537</td><td align="right">87</td></tr>
  </tbody>
</table>

## Figure overlays

Red ring: a published point that the generator reproduces. Black `+`: the generated value. Grey ring: a published point that is not reproduced.

![Figure 6: 32 of 96 points reproduced](overlays/figure_6_overlay.png)

Figure 6 of Zhao et al. 2022 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Round bounds.** The unconstrained fit of the MFMICD points to the draws gives lo and hi of 0.520001 / 0.639997 (Q) and 0.385000 / 0.395000 (NMI).
2. **No other start.** Of 19,985 sixteen-draw windows among the first 20,000 draws, only draws 56 and 72 correlate at |r| = 1.000000 with the Q and NMI points; the next best are 0.870 and 0.858.
3. **Decimals of each curve.** The Ncut points sit within 0.01 pt of a multiple of 0.001 for 16 of 16 (Q) and 12 of 16 (NMI) points, and of 0.0001 for 16 of 16 in both; GAcut Q fits 2 decimals for 14 of 16 points (after a constant shift for the triangle markers), GAcut NMI 3 decimals for 14 of 16. The MFMICD points fit 2 or 3 decimals for 0 of 16 in both panels.
4. **Comparison curves.** No 16-draw window among the first 20,000 matches GAcut or Ncut (best |r| 0.765–0.924; none ≥ 0.999).
5. **The paper's claim.** "The MFMICD algorithm surpasses the other two algorithms in both Q and NMI metrics" (3.2). With the plotted values, MFMICD is above both curves for 13 of 16 subjects in Q (not for subjects 6, 12 and 13; for subject 6 it is 0.5506 against GAcut 0.6015) and for 16 of 16 in NMI.
6. **Whole PDF.** Of 50 coordinate series of 8 or more points (markers of one colour and size, or polyline vertices) on the 15 pages, the only ones that fit the first 6,000 draws of seed 5489 are the MFMICD markers and lines of Figure 6 (draws 56–71 and 72–87). No other figure of the paper has a match.

## Not explained

- The GAcut and Ncut curves of Figure 6 (64 points) are not reproduced by seed 5489 or any other tested start (items 3, 4 and 6). They look like values entered with 2–4 decimals.
- Draws 0–55 are not found in any plotted series; neither are draws 88 onwards. Other seeds and generators were not searched beyond the screen's own index.
- Which quantity the matched points represent is not established: the paper calls them averages of 50 runs, and the values are indistinguishable from draws of a uniform generator.

## Open checks

- Whether the authors' MATLAB code, or the per-run Q and NMI values behind the 50-run averages, exist (the paper says data are available upon request; the authors were not contacted).

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF screen, 2026-11-29).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC9496822.1/PMC9496822.1.pdf [page 10], y 'p10-fam12' | `np.random.seed(5489)`, then `486.10977231279264 + -41.58194760896773 * np.random.random_sample(72)` | `rng('default')`, then `486.10977231279264 + -41.58194760896773 * rand(72, 1)` | 56–71 | 0 of 15 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC9496822.1/PMC9496822.1.pdf [page 10], y 'p10-fam17' | `np.random.seed(5489)`, then `475.175553501042 + -34.63154728456649 * np.random.random_sample(88)` | `rng('default')`, then `475.175553501042 + -34.63154728456649 * rand(88, 1)` | 72–87 | 0 of 14 |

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
| `Brain-Sciences-2022-PMC9496822-10.3390--brainsci12091159-eeg-brain-network-community-division.csv` | the 96 markers of Figure 6 (3 series × 16 subjects × 2 panels) read from the PDF, in axis units |
| `extract_figure_points.py` | reads the markers and axis ticks from `sources/10.3390--brainsci12091159.pdf` (PyMuPDF) and writes the CSV |
| `replay.py` | regenerates the 32 MFMICD values with NumPy, compares them, writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `checks.py` | the supporting observations above |
| `compare.csv` | published, generated and difference for each of the 32 points |
| `make_overlays.py`, `overlays/figure_6_overlay.png` | the figure with the reproduced points marked |
| `requirements.txt` | `numpy`, `pymupdf`, `matplotlib` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

(`extract_figure_points.py` needs the open-access article PDF saved as `sources/10.3390--brainsci12091159.pdf`; the CSV it writes is already included.)

**Funding stated** (Funding). "This research was funded by the National Natural Science Foundation of China (grant number 61977039)."
