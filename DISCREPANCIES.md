# Extraction checks and limits

Source numbers refer to SOURCE-CHAIN.md. Retrieval and checks took place on 2026-12-29 UTC, after the protocol. I used the experiment names in the brief, with Daya Bay as Q18 and T2K as Q9. I extracted inputs and checked transcription only. I made no plots, fits or empirical residuals.

## Reproduction

Reconstitute the logical raw directory from the dispatcher's sealed record before running the following command in an isolated scratch location. Use a new destination. The script reads only local files and writes the eleven normalized tables. Keep assertions enabled.

```sh
~/miniforge3/envs/agsci/bin/python -B code/extract.py RAW_DIR NEW_OUTPUT_DIR
```

Tested with Python 3.12.13, NumPy 2.5.2, PyYAML 6.0.3 and Poppler pdftotext 24.02.0 with layout preservation. Two runs gave byte-identical TSVs. The PDF parser reported a recoverable cross-reference warning on the later T2K paper. Table XIV and the adjacent count parsed completely. Changes in layout extraction across versions can invalidate the anchored expressions. There was no manual transfer of target values. The code names detector labels and column meanings from the release, assigns stage labels from the printed cuts, and uses the abstract for the asymmetric disappearance errors. The source chain, reference metadata and error conventions were checked manually.

## Daya Bay

- **Provenance.** I checked the official PyPI listing, its repository and DOI links, the package README, dataset version and DataCite supplement relations. These reconcile the package and dataset versions. I did not compare the wheel byte for byte with the Zenodo archive. The README points to companion model 0.4.2. The PyPI version endpoint returned 404. I inspected the available 1.8.4 source for conventions only. No package code from either wheel was executed.
- **Integrity.** All active candidate histograms match the separate TSV encoding and sum to Table I by detector. Live days agree within 0.001 day. Effective times match the daily acceptance product. On boundary weeks the weekly and daily period indicators may differ on days with zero effective exposure. The extractor checks that every contributing day has an unambiguous UTC match and matching configuration. It uses daily configuration labels. Inactive combinations never become zero-count observations.
- **Backgrounds.** The four non-accidental rates and errors agree with the corresponding YAML entries. Accidentals have both a per-period table error and a distinct multiplicative scale in the parameter files. The daily-weighted count and the two error choices remain separate. The README mentions missed muons for period 7. Paper [2, p. 4] reports some in period 8 too. No extra component should be added to the released combined model without independent separation.
- **Energy.** The inner vessel matrix README says columns normalize to unity. In the NPZ array the first 20 columns are empty, below physical positron deposition at threshold. Preserve that boundary. Paper [2] describes correcting reconstructed energy for light response, while the wheel supplies reconstructed bin edges and its companion applies nonlinearity to the prediction. The exact equivalence between the paper's corrected axis and the packaged forward calculation has not been demonstrated here. Report any simplified treatment as conditional.
- **Search scope.** I searched “Daya Bay monotonic decay vs oscillation shape L/E model independent survival recovery neutrino spectra arxiv” and checked the earlier spectral work [4], the methods cited in [2] and the atmospheric precedent [5]. This search cannot establish priority for a new comparator.

## T2K

- **Checks.** Table I totals and components were checked for rounding and against [8, Table XIV] within just over one unit of the last digit of Table I. The final count agrees in both texts. Paper [8] labels the third numbered cut by visible energy. Paper [6] specifies electron momentum. Preserve [6] as primary throughout. The older data [7] and later joint fits are unsuitable as additional observations.
- **Null and nominal.** Use the separate expected count in the text just before Table I for the zero-mixing test. The nominal background components belong to a different hypothesis. Table II calls its quantity signal events even for zero θ13. Its zero-point percentage is consistent with the quoted absolute count uncertainty to rounding. The nominal percentage's transfer to a total or an appearance component is an assumption. No group covariance or full count distribution follows from the RMS values. I checked the extracted table fields visually against the layout text and the reactor input against [10] and its original reports [11–13].
- **Access and independence.** Searches included “site:t2k-experiment.org T2K appearance 1311.4750 data release 2014 electron neutrino distributions”, “T2K 6.57×1020 Table δCP expected [count redacted] 2014 T2K appearance disappearance 1502.01550” and the 2012 PDG neutrino mixing listing. I checked the T2K publication and results indexes, [6] and [8]. I did not locate a matched tabulation of observed spectra with the production-to-selection mapping, common nuisances and independent predictions over phase and ordering. The count route preserves a conditional benchmark. This search leaves open the possibility of additional releases.

No unexpected research lead was pursued.
