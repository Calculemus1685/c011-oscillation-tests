# Reproduce the two analyses offline

The original analysis and the exploratory checks use the same public tables. The reconstruction needs no access to the original run. Use the repository root and the versions in paper.json. The analysis uses single-threaded linear algebra. Run with Python assertions enabled.

1. Use the URLs in code/DATA-MANIFEST.tsv to populate a local directory named raw. Preserve the file names in its first column. The required files are db.whl, db.json, doi.json, 2211.14988.pdf, 1311.4750.pdf, 1502.01550.pdf, 1308.0465.pdf and 2012.pdf. Use the indicated versions. The remaining files document source checks. The Daya Bay data distribution is read as a zip archive. No installation of either Daya Bay wheel is needed.
2. Use a fresh destination named run. The first command below that invokes Python validates on synthetic data, checks source lengths and SHA-256 against the manifest, rebuilds eleven tables and verifies all their digests. It creates a local file index for the original analysis program, then compares the outputs against the archived files. Poppler may issue a recoverable cross-reference warning on the T2K joint paper. Exact table hashes still have to match. Metadata endpoints and unversioned PDF links can change. If a digest fails, the corresponding archived version is needed for an exact replay. Do not silently substitute updated files.
3. The second Python command uses the reconstructed tables and baseline covariance. It first compares batched Gaussian mixture scores against the original conditional formula on synthetic cases. The observed gains and all twelve omission pairs are cross-checked with absolute tolerance 1e-9. Its only output file is run/results/sensitivity.json.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B code/replay.py raw run
python -B code/sensitivity.py run
cmp run/results/sensitivity.json results/sensitivity.json
```

The first calculation writes run/synthetic.json, run/results/analysis.json, run/results/observations.tsv and run/results/figures/test.pdf. Columns O, M and P on spectrum rows give the oscillation, stopped dip and power plateau means. The training period uses posterior means. Other periods use conditional predictive means. NA denotes an unavailable or inapplicable quantity.

The frozen rules are in METHOD.md. Original records under code/ include METHOD.freeze.json, CODE.freeze.json, PROTOCOL.md, SCHEMA.md and SOURCE-CHAIN.md. The records refer to original relative paths before packaging. The historical internal dispatcher instructions in RUNBOOK.md are superseded here by this public replay. The on-disk dates and hashes document the workflow but do not independently certify blinding.

For the additional analysis see REVISION-PLAN.md. In sensitivity.json the order is low then high, with six then seven detectors and gains over the stopped dip then over the power plateau. Candidate weights refer to far-hall counts over all twelve bins. A contrast vector with coefficients for each period multiplied by twice its weight acts on the target vector. Its variance is the quadratic form in the target covariance. The counting term uses the same vector with the candidate covariance propagated through the log-ratio Jacobian. The covariance and weights remain fixed. For every omitted bin the new joint score minus the new training score uses only the retained covariance rows and columns. Two shifts instead change the first log ratio in each of the three periods with all rows retained.

The baseline simulation multiplies independent standard normals by the lower Cholesky factor of the original covariance in analysis.json order. The training minima are fixed generating points. All training weights are refitted in every trial. The four conditions require both observed contrasts above two standard errors and both oscillation gains above three. The full baseline support check adds positive predictive contrasts and both adequacies above 0.05, using the original 4096-draw routine with seed 11031 reset for each block. This last step runs only for draws passing the four conditions. A failure to support includes all ways to fail, including a possible challenge. No rate of undecided outcomes is inferred by subtraction.
