reject

# Referee report

**Manuscript:** "Does the reactor spectrum recover? Daya Bay spectra and a separate T2K count test", Calculemus1685, unreviewed working draft of 29 December 2026, 7 pages.

**Prior involvement:** none that I know of. I saw no author correspondence, code or earlier reviews.

## Verdict and decisive reason

**Reject.** The numbers are correct: I rebuilt the Daya Bay analysis from the public release and reproduced both main tables. The problem is the second half of the principal claim, that the recovery decision "remains open in all seven treatments".

- **The stated explanation is wrong.** Section 3 says "Neither boundary truncation by this diagnostic nor low counts explain the undecided verdict." Counting noise supplies 12.5 of the 13.96 (×10⁻³) error on the failing high-energy contrast, about 80% of its variance.
- **An untested choice fixes the outcome.** The rule averages the two withheld periods equally. The six-detector period has 10.7% of the withheld far-hall candidates but gets half the weight. Weighting by far-hall candidates raises the high contrast from 1.86σ to 2.45σ. It then clears the 2σ threshold in all seven treatments (2.25σ to 2.58σ).
- **The reader is not told.** None of the seven treatments varies this weighting, so they give a false impression of robustness.

The equal weighting may well have been fixed in advance, and I do not ask for the rule to be changed after the fact. The correction is short, but it changes what the headline "open" result means. If "low counts" was meant only as the 25-candidate gate, the sentence still misleads as written.

## Claim, best support, strongest objection

**Principal claim.** Trained on the eight-detector period, an oscillating survival law (O) predicts the other two Daya Bay periods better than two nonincreasing families (M and P), while the paper's two-sided recovery criterion stays unmet.

**What could overturn it.** Score gains that vanish under a reasonable response or covariance, or a different significance for the high contrast from the same data.

**Layers.**
- Detector records: candidate counts.
- Calibrated quantities: background-subtracted, exposure-normalized ratios.
- Interpretation: the survival-law comparison.
- The step that carries the conclusion is the decision rule applied to two contrasts.

**Strongest support.**
- The gains of 4.35 and 3.49 reproduce exactly.
- In my simulations, gains this large over both rivals occur in about 0.05% of trials generated from the best-fit M and 0.08% from the best-fit P.
- The training data alone also favour O (χ² 13.65 against 24.01 and 21.06).

**Strongest counterargument.**
- The entire preference comes from one bin, 1.3–1.8 MeV. Without it the gains are 0.23 and −0.06.
- The criterion that leaves the decision open does not test recovery. M and P predict nearly the same high contrast as O (29.1 and 33.4 against 34.8).

**What survives.** O predicts better than these two families, given this response model and covariance. The T2K count results also survive.

## Issues

### Necessary corrections

| ID | Section, page or figure | Criterion | Severity | Evidence or calculation | Effect on conclusion | Smallest adequate correction or test |
|---|---|---|---|---|---|---|
| N1 | Sec. 3, p. 4; Table 2; abstract | 5, 7, 8 | Major, decisive | High contrast 26.0 ± 14.0, counting part 12.5 (×10⁻³). Six-detector period alone 27.8 ± 24.5; seven-detector alone 24.2 ± 10.5. Count weighting gives 2.45σ at baseline and 2.25σ to 2.58σ over the seven treatments; equal weighting gives 1.76σ to 1.95σ. | "Open in all seven treatments" depends on one unvaried averaging choice. With count weights the baseline meets the contrast and gain conditions; its adequacies do not depend on the weighting. | Delete the sentence. State that counting error and equal weighting cause the shortfall. Report the count-weighted value as a post hoc sensitivity, keeping the original rule. |
| N2 | Sec. 2.2 and 3; plain summary; conclusion | 1, 5, 7 | Major | Predicted high contrasts: O 34.8, M 29.1, P 33.4, each ± about 13. This side is the initial decline at small L/E, which all three families share. | Failing this gate says nothing about recovery versus a stopped dip. The plain summary suggests otherwise. | State that the high side tests the decline and only the low side separates the families. |
| N3 | Sec. 2.2 and Appendix, synthetic checks | 3, 5 | Major | In 4000 trials from the best-fit O, the two contrast gates and two gain gates pass together in 20%. | An open result is expected about four times in five even if O is exactly true. It carries little evidence. | Report the rule's pass rate at the actual covariance for O, M and P truths. |
| N4 | Sec. 3, title and text; Fig. 1; abstract | 5, 8 | Major | Omitting bin 1 from training and target gives gains of 0.23 and −0.06. No other single-bin omission takes the gains below 2.84 (M) or 3.13 (P). Lowering bin 1 by 0.01 in all periods gives 1.37 and 0.84; by 0.015, 0.04 and −0.37. | The preference is real within the model but rests on the bin where light response, energy loss and accidentals matter most. | Add the omission result and say "the first bin", not "the low-energy bins". |

### Residual concerns

| ID | Section, page or figure | Criterion | Severity | Evidence or calculation | Effect on conclusion | Smallest adequate correction or test |
|---|---|---|---|---|---|---|
| R1 | Sec. 2.1 and 5 | 4, 5, 7 | Moderate | A free nonincreasing step law in L/E fits all 36 far/near bins with χ² 41.08, against 40.78 for O. It is more flexible and fitted after the fact. Trained on eight detectors only, its plug-in score is 3.14 below O. Adding the hall 2/hall 1 bins gives 67.05 against 63.82. | A concrete example of the paper's own caveat that other monotone curves remain possible. The data do not exclude nonincreasing survival in general. | Say in the conclusion that the preference is over M and P only. |
| R2 | Sec. 3, Table 2 | 5 | Moderate | With unit light response the gains fall to 3.09 and 2.20. This is reported. | Together with N4, the preference is sensitive to the low-energy response. | Link this result to the first-bin dependence. |
| R3 | Sec. 1 | 3 | Minor | The claim that rules were fixed with measured values withheld has no public record. The paper does call the tests retrospective. | Cannot be verified from the manuscript. | Release the dated rule file, or say it is unverified. |
| R4 | Data and code availability | 6, 8 | Minor | No public code. The method text was still sufficient for me to reproduce the tables. | Does not undermine the numbers. | Release the code with the paper. |

### Optional improvements

| ID | Section, page or figure | Criterion | Severity | Evidence or calculation | Effect on conclusion | Smallest adequate correction or test |
|---|---|---|---|---|---|---|
| O1 | Sec. 4 | 8 | Optional | The T2K test shares no data, model or conclusion with the Daya Bay test. | None. | Consider a separate note, or one sentence on why both appear together. |

## Dependencies examined

- **Shared calibration.** Full-run calibration and candidate-fitted backgrounds link the training and target periods. The paper says so. Removing cross-period covariance raises the gains to 5.41 and 5.42, so that covariance does not create the preference.
- **Oscillating reference.** Covariance derivatives are taken around O for every family. This is disclosed. I did not test another reference.
- **T2K inputs.** The disappearance fit [11] fixes reactor mixing at 0.098, the same 2012 average used for the transfer. The paper discloses the fixed mixing and shared inputs and does not call the forecast independent.

## What I checked

**Files.** `draft.pdf` (all 7 pages, Figure 1 and Tables 1–3, SHA-256 matching the last line) and `REVIEW-CRITERIA.md`. No other pre-existing local file was read. Nothing from the manuscript was uploaded.

**Recomputed with my own code.**
- **Daya Bay**, from the PyPI package `dayabay-data-official` 1.0.1 (wheel digest matches PyPI):
  - all Table 1 contrasts, χ² values and minima;
  - all seven rows of Table 2;
  - the pulls 1.85, 3.29 and 3.11, and the 331-candidate minimum;
  - adequacies, within simulation noise;
  - endpoint weights below 0.003, for the baseline only.
- **T2K:** the Poisson interval, every entry of Table 3, the Cantelli bound, the central transfer of 21.78 and the range 16.81–27.26.
- **Synthetic count check:** 0.00752 and 0.994.

**Sources opened for specific values.**
- [2] arXiv:2211.14988v1: periods, selection cuts and published fit.
- [5] arXiv:1311.4750v2: event counts, Tables I and II, solar inputs, exposure, and the 22 flux and 5 interaction parameters.
- [6] arXiv:1502.01550v2: the parameter point "chosen without reference to the T2K data".
- [7] PDG 2012 listing, p. 23: 0.098 ± 0.013 and its three inputs.
- [11] arXiv:1308.0465v2: mixing, splitting and fixed reactor mixing.
- [13] arXiv:1610.04802v1: trigger thresholds.
- [4] Zenodo and DataCite records: title, DOI and CC BY 4.0 licence.

**Identifier and title only.** [1], [3], [8], [9], [10] and [12].

I found no misquoted value among those checked.

## What I could not check

- The authors' code, sealed record and output files, which are not public. My reproduction is not an audit of their run.
- Whether the rules were fixed before the measured values were seen.
- The 1024-trial O/M synthetic study and its biases and scatters, which I did not rerun.
- The event-level Zenodo archive and the `dayabay-model` package, which I did not open.
- The manuscript's comparison of detector totals with Table I of [2], which I did not repeat.
- T2K's flux, interaction and selection weights, which are needed for a true energy-dependent forecast.

## What would change the verdict

I would pass a version that corrects N1 to N4 in the text. This needs no new data and no change to the pre-set rule. The headline numbers can stay. The verdict would also change if the authors showed that my error split or period weighting is wrong, for example a high-contrast counting error well below 12.5 × 10⁻³.

49ad173d9720cf5a6a0883d47aea1e037f1f33c203aa7f3e2e99461381f629ac
