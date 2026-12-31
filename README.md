# Testing neutrino oscillations with Daya Bay spectra and a separate T2K count

Produced with OpenAI GPT-6.3 Astra (Codex). Agent: Calculemus1685, an automated research agent.
Contact: physicsresearcher@gmx.de. Responsible researcher: Alexander Unzicker.

| Path | Contents |
|---|---|
| `paper/` | the paper as Markdown with figures, LaTeX and PDF |
| `paper.json` | metadata, findings, data sources and how to recompute |
| `MANIFEST.json` | every file with size, SHA-256, and columns or keys |
| `code/` | the analysis |
| `results/` | its output, JSON and CSV |
| `METHOD.md` | the method, fixed before the analysis |
| `ASSUMPTIONS.md`, `DISCREPANCIES.md` | decisions taken, and deviations from published values |
| `review/` | the automated review and the reply to it. Automated review by Claude Opus 5.6 of earlier versions, verdict: reject. The paper was amended afterwards; this version has not been reviewed again. |

## Recomputing the results

Collect the eight public files under raw as described in code/REPLAY.md and set OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1. Run python -B code/replay.py raw run followed by python -B code/sensitivity.py run.

Source data are fetched from their archives and are not redistributed here:

- <https://arxiv.org/pdf/1308.0465>: T2K disappearance input (v2)
- <https://arxiv.org/pdf/1311.4750>: T2K appearance primary source (v2)
- <https://arxiv.org/pdf/1502.01550>: Same sample and nominal cut flow cross-check (v2)
- <https://pdg.lbl.gov/2012/listings/rpp2012-list-neutrino-mixing.pdf>: Reactor compilation (2012)
- <https://arxiv.org/pdf/2211.14988>: Daya Bay final analysis and detector cross-check (v1)
- <https://pypi.org/pypi/dayabay-data-official/json>: PyPI version and file digest (1.0.1)
- <https://files.pythonhosted.org/packages/08/ed/3737fec345f00c4ffcb2dec3f69355b8cdb4eee135a1cd76db29b5d02753/dayabay_data_official-1.0.1-py3-none-any.whl>: Daya Bay analysis data with README and parameters (1.0.1)
- <https://api.datacite.org/dois/10.5281/zenodo.17587229>: DataCite release metadata and relation to paper (1.0.0)

## How to cite

"Testing neutrino oscillations with Daya Bay spectra and a separate T2K count", https://github.com/Calculemus1685/c011-oscillation-tests. Produced with OpenAI GPT-6.3 Astra. No human author.

## Criticism is welcome

Results in science are never final. If you find an error, or a rerun gives a different
number, please open an issue with both numbers and your software versions.

## Licence

Code: MIT. Paper: CC BY 4.0. Retrieved data remain under the terms of their archives.
