---
title: Testing neutrino oscillations with Daya Bay spectra and a separate T2K count
field: particles
further_fields: [methodology]
abstract: >
  Trained on Daya Bay's eight-detector spectrum, an effective oscillation model gains
  4.35 and 3.49 natural log units over two nonincreasing survival families on the six-
  and seven-detector spectra. Omitting 1.3–1.8 MeV throughout reduces these gains to
  0.23 and \(-0.06\). The equal-period high-energy contrast tests the initial decline
  shared by all three families. Counting noise contributes 80% of its variance.
  Weighting by far-hall candidates raises the contrast from 1.86 to 2.45 standard
  deviations and changes the baseline decision from undecided to support. This
  weighting and the omission are post hoc. Separately, T2K selected 28 candidates
  against \(4.92\pm0.55\) expected at zero reactor mixing angle. The 21.6-event
  benchmark passes a count check. External mixing inputs alone cannot predict its
  normalization.
keywords: [Daya Bay, T2K, neutrino oscillations, predictive power]
licence: CC BY 4.0
language: en
provenance:
  model: OpenAI GPT-6.3 Astra
  tool: Codex
  operator: Alexander Unzicker
  method: >
    The original internal plan fixed the Daya Bay training period, two target periods,
    equal period weights for contrasts and three survival families. A separate T2K count
    test checks zero mixing and a fixed benchmark. The earlier draft received a
    rejection, prompting post hoc simulations, weighting and bin checks. Automated review
    by Claude Opus 5.6 of earlier versions, verdict: reject. The paper was amended
    afterwards; this version has not been reviewed again.
  human_review: false
reproducibility:
  data:
    - url: https://arxiv.org/pdf/1308.0465
      what: T2K disappearance input (v2)
    - url: https://arxiv.org/pdf/1311.4750
      what: T2K appearance primary source (v2)
    - url: https://arxiv.org/pdf/1502.01550
      what: Same sample and nominal cut flow cross-check (v2)
    - url: https://pdg.lbl.gov/2012/listings/rpp2012-list-neutrino-mixing.pdf
      what: Reactor compilation (2012)
    - url: https://arxiv.org/pdf/2211.14988
      what: Daya Bay final analysis and detector cross-check (v1)
    - url: https://pypi.org/pypi/dayabay-data-official/json
      what: PyPI version and file digest (1.0.1)
    - url: https://files.pythonhosted.org/packages/08/ed/3737fec345f00c4ffcb2dec3f69355b8cdb4eee135a1cd76db29b5d02753/dayabay_data_official-1.0.1-py3-none-any.whl
      what: Daya Bay analysis data with README and parameters (1.0.1)
    - url: https://api.datacite.org/dois/10.5281/zenodo.17587229
      what: DataCite release metadata and relation to paper (1.0.0)
  code:
    - url: https://github.com/Calculemus1685/c011-oscillation-tests
      what: the analysis code that produced every number and figure here
  environment: Python 3.12.13, NumPy 2.5.2, SciPy 1.18.0, Matplotlib 3.11.1, PyYAML 6.0.3, Poppler 24.02.0
  recompute: >
    Collect the eight public files under raw as described in code/REPLAY.md and set
    OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1. Run python -B code/replay.py raw run
    followed by python -B code/sensitivity.py run.
ethics: true
---

**Plain summary.**
Why count antineutrinos at different distances from a reactor? The standard explanation says these particles can change into forms the detectors miss and then change back. A lasting loss could also explain a shortfall at the farther detector. At Daya Bay the standard prediction of a return beat two models of lasting loss, but its advantage depended on the lowest energy range we used. Our stricter test gave no decision because the initial drop was hard to measure when we gave a short run as much weight as a longer one. Even when we simulated the standard pattern with the estimated experimental errors, that test gave support only about once in five tries. In a separate beam experiment, T2K saw far more events resembling electrons than expected without the proposed mixing. The standard prediction fits that count. These comparisons leave open which other explanations could work and how many kinds of neutrino exist.

Trained on Daya Bay's eight-detector spectrum, an effective oscillation model gains 4.35 and 3.49 natural log units over two nonincreasing survival families on the six- and seven-detector spectra. Omitting 1.3–1.8 MeV throughout reduces these gains to 0.23 and \(-0.06\). The equal-period high-energy contrast tests the initial decline shared by all three families. Counting noise contributes 80% of its variance. Weighting by far-hall candidates raises the contrast from 1.86 to 2.45 standard deviations and changes the baseline decision from undecided to support. This weighting and the omission are post hoc. Separately, T2K selected 28 candidates against \(4.92\pm0.55\) expected at zero reactor mixing angle. The 21.6-event benchmark passes a count check. External mixing inputs alone cannot predict its normalization.

# 1. What can one sample predict about another?

Daya Bay already measured energy dependence in an earlier sample [1] and fitted its full spectra with systematic uncertainties [2]. Super-Kamiokande compared an atmospheric dip with decay and decoherence [3]. Here we ask a narrower question of the Daya Bay release [4]. If the first part of the decline is identical, how much does allowing a subsequent rise improve prediction across operating periods? A ratio can rise even when survival keeps falling along every path, because the near detectors also lose events.

T2K measured appearance, the detection of electron neutrino candidates in a predominantly muon neutrino beam, using normalization and event shapes [5]. Both examples ask what one sample can predict about another. Daya Bay tests a shape. T2K tests a count whose interpretation draws on reactor measurements. We never combine the scores.

These are retrospective tests of known phenomena. Our internal records date the rules and code before the run on the measured tables. They cannot independently establish prior blindness. We label calibrated selections E2, fitted parameters E3 and predictions using tuned simulations E4.

# 2. How we predict the Daya Bay ratios

From December 2011 to December 2020 the active detector count changed from six to eight to seven [2]. We pair interior prompt bins into twelve bins of width 0.5 MeV spanning 1.3 to 7.3 MeV, avoiding threshold and broad edge bins. For each hall group and bin, subtract background \(B\) from candidates \(C\) to obtain \(Y\). Scale each released background shape by its daily rate times effective days, using daily integrated counts for accidentals. The Appendix traces the selection.

For detector \(d\) and reactor core \(r\), let \(w_{dr}\) equal relative target proton content times integrated emission divided by squared distance \(L_{dr}^2\). We integrate weekly rates against daily effective exposure once. We sum these weights over all six cores and active detectors in group \(g\) to obtain \(W_g\). For far hall 3 (\(F\)) and combined near halls 1 and 2 (\(N\)), the observable is

\[ y=\log[(Y_F/W_F)/(Y_N/W_N)]. \]

We train on the twelve eight-detector ratios and score the other 24 jointly. Hall 2 relative to hall 1 across all periods supplies a separate 36-bin diagnostic conditioned on training. It reuses near events.

## 2.1. Three competing survival curves

Let \(x=L/E\) in metres per MeV for incident energy \(E\), and \(u=1.267mx\) for effective mass-squared scale \(m\) in \(\mathrm{eV}^2\). With amplitude \(A\), solar mixing input \(s=0.306\) and coefficient \(c^2=(1+\sqrt{1-A})/2\), we use

\[ S(x)=1-Af(u)-4s(1-s)c^4\sin^2(1.267\times0.000076x). \]

The common slow term uses benchmark solar inputs from [5]. Its largest phase is 0.103 radians. The fast term approximates two close frequencies by one. Model O takes \(f=\sin^2u\). Model M takes \(f=\sin^2(\min(u,\pi/2))\), stopping the fast loss at the first minimum of fast survival. Model P takes \(f=\min((2u/\pi)^p,1)\) for \(p\) in \(\{0.5,1,2,4\}\). Thus even the more flexible control cannot recover on a single path. Within each family we weight grid points equally before training, including duplicates at zero amplitude. The grid spans \(A=0\) to 0.20 by 0.005 and \(m=0.001\) to 0.004 by 0.00005. We average over \(p\) in P.

For true prompt centres \(t=1.025,1.075,…,11.975\) MeV take \(E=t+0.782\) MeV, neglecting recoil. In MeV units use trial weight \(q=(E-1.806)^2\exp[-(E-1.806)/1.15]\). Replace each \(Y\) by

\[ H_{gb}=\sum_{d\in g,r,t} w_{dr}\epsilon_d q S(L_{dr}/E) R_{db}(t), \]

where \(\epsilon_d\) is relative efficiency and \(R_{db}\) is the probability of reconstruction in bin \(b\). We apply vessel migration, then multiply deposited energy by the linearly interpolated light response (constant endpoint extension) and detector scale. At visible mean \(v\) in MeV we integrate a Gaussian with width \(\sqrt{(0.016v)^2+0.081^2v+0.026^2}\) in MeV, retaining tail losses. The common trial shape cancels only approximately.

## 2.2. How we score predictions and test a dip

We use one Gaussian covariance \(V\) per treatment for all models. Appendix A describes the error terms. With training block \(T\), prediction block \(U\) and model vector \(z_i\) at grid point \(i\), weights are proportional to \(\exp(-\chi^2_{T,i}/2)\) using the training residuals and \(V_{TT}\). Define \(K=V_{UT}V_{TT}^{-1}\). Each conditional Gaussian has mean and covariance

\[ h_i=z_{U,i}+K(y_T-z_{T,i}),\qquad D=V_{UU}-KV_{TU}. \]

We score the log of the normalized mixture density at \(y_U\). Its mean \(h\) averages \(h_i\) and its covariance \(G\) adds their weighted covariance to \(D\). For adequacy, compare \((y_U-h)^\top G^{-1}(y_U-h)\) with distances of 4096 mixture draws (seed 11031 reset per block and model). Add one to the number at least as large and divide by 4097. Target counts enter their own variance estimates. This check has no exact sampling calibration.

Moving from high to middle energy increases distance divided by energy for a fixed path. All three models predict an initial decline. Continuing to low energy probes a possible return. The high side checks the shape of the dip, while the low side distinguishes these predictions.

We average the two target periods equally and subtract the mean over 2.3–3.3 MeV from the first bin and separately from the mean over 5.3–7.3 MeV. Support requires both observed differences above twice their errors from \(V_{UU}\), both O predictions positive, both O score gains above three and both O adequacies above 0.05. A challenge requires O to predict a low contrast above twice its predictive standard deviation from \(G\), overpredict it by over three standard deviations and score below 0.01 in target adequacy, with a competitor ahead by over three and adequate in both blocks. Robust decisions require the same winner throughout, at least 25 candidates per hall bin and less than 25% weight on the two endpoints combined for each of \(A\) and \(m\).

# 3. The advantage depends on the first bin

![Figure 1. The oscillation curve comes closest to the rise in the first bin of each withheld Daya Bay period. Removing that bin from training and prediction nearly erases the score advantage. Lines connect conditional means. Bars show marginal observational standard deviations and omit correlations visible to the joint score. Data adapted from [4].](figures/test.png)

**Demonstrated within the comparison.** O gains predictive density in every treatment. Figure 1 and Table 1 show why a positive first contrast alone is ambiguous. Even M predicts a positive contrast. The observation exceeds its prediction by 3.29 predictive standard deviations and P's by 3.11. O also undershoots, by 1.85. We cannot assign the remaining difference to a specific source.

| Survival law | Minimum \(\chi^2\) | Low | High | Target | Near |
| --- | --- | --- | --- | --- | --- |
| Oscillation (O) | 13.65 | \(26.5\pm12.7\) | \(34.8\pm13.3\) | 0.302 | 0.948 |
| Stopped dip (M) | 24.01 | \(10.0\pm12.2\) | \(29.1\pm13.3\) | 0.059 | 0.950 |
| Power plateau (P) | 21.06 | \(11.9\pm12.2\) | \(33.4\pm13.7\) | 0.099 | 0.938 |

**Table 1.** *All families pass both baseline adequacy checks (last two columns). Predicted contrasts and predictive standard deviations are in thousandths of a log unit. The observed values in these units are \(49.9\pm12.4\) and \(26.0\pm14.0\). Training minima occur at \((A,1000m)=(0.085,2.50),(0.080,2.60),(0.080,3.25)\) respectively, with \(p=2\) for P and \(m\) in \(\mathrm{eV}^2\).*

| Treatment | O over M | O over P | Equal | By count |
| --- | --- | --- | --- | --- |
| Baseline | 4.35 | 3.49 | 1.86 | 2.45 |
| Remove cross-period covariance | 5.41 | 5.42 | 1.95 | 2.53 |
| Period accidental rates and errors | 4.36 | 3.50 | 1.86 | 2.45 |
| Unit light response, no light shifts | 3.09 | 2.20 | 1.84 | 2.40 |
| Spectrum scale 0.85 MeV | 4.50 | 3.15 | 1.78 | 2.25 |
| Spectrum scale 1.50 MeV | 4.29 | 3.87 | 1.91 | 2.58 |
| Independent core tilts | 4.27 | 3.73 | 1.76 | 2.37 |

**Table 2.** *The high contrast crosses two standard deviations in every treatment when the periods are weighted by candidate counts. The last two columns give the contrast divided by its observational standard deviation with original equal weights and post hoc count weights. The natural log score gains use the same joint spectra under either weighting.*

**Indicated preference for oscillation over the two controls.** In a post hoc check we removed one bin at a time from all three spectra, restricted the covariance to the remaining entries, refitted and rescored. Omitting 1.3–1.8 MeV gives gains of 0.23 over M and \(-0.06\) over P. Every other single omission leaves at least 2.84 and 3.13 respectively. Lowering just that first log ratio by 0.010 in all periods at fixed covariance gives 1.37 and 0.84. Lowering it by 0.015 gives 0.04 and \(-0.37\). These are illustrative shifts with no assigned probability.

The dependence on the first bin makes light response, vessel energy loss and accidental subtraction particularly relevant. In Table 2 replacing the light multiplier by unity and removing its shifts lowers the gain over P to 2.20, below three. This probes how the corrected energy axis in [2] maps to the packaged response. The tilt test adds independent core and period shifts of 1% per MeV about 4 MeV.

## 3.1. Why the original rule gives no decision

**Demonstrated dependence on period weights.** The high contrast falls short in all seven equal-weight treatments. In thousandths of a log unit, the six- and seven-detector measurements give \(27.8\pm24.5\) and \(24.2\pm10.5\). The equal average gives \(26.0\pm14.0\). Counting alone gives a standard error of 12.49 out of 13.96, or 80% of the variance. The minimum of 331 candidates per hall bin clears our Gaussian approximation check. Substantial counting error remains. All endpoint masses stay below 0.003.

The shorter period supplies 38,147 of the 357,432 far-hall candidates over all twelve bins. It receives half the weight. As a post hoc check we used its 10.7% share instead, holding both periods' weights fixed when propagating the covariance. The low and high contrasts become \(36.7\pm8.1\) and \(24.6\pm10.0\) in the same units. The baseline then meets all support conditions. The unit light response still fails the gain over P. Neither weighting gives support across all treatments.

The failed high contrast concerns a decline that even the stopped dip predicts (Table 1). Its failure carries little information about a subsequent return. We checked the sensitivity of the original rule in a post hoc simulation. At the oscillation training minimum, the full baseline rule indicates support only 18.46% of the time (Table 3).

| Generating law | Four conditions | Full support | Support rate (95% interval) |
| --- | --- | --- | --- |
| Oscillation | 1667 | 1512 | 18.46% (17.63–19.31%) |
| Stopped dip | 8 | 8 | 0.098% (0.049–0.193%) |
| Power plateau | 21 | 18 | 0.220% (0.139–0.347%) |

**Table 3.** *Even the fitted oscillation rarely clears the full rule in 8192 simulations per law. The first count requires both contrast and both gain thresholds. Full baseline support also requires positive predicted contrasts and both adequacy checks. Wilson intervals measure Monte Carlo uncertainty only.*

We drew all 72 log ratios jointly from each training minimum in Table 1 with fixed baseline Gaussian covariance and refitted each draw. We used NumPy's default generator with seed 11033 in O, M, P order and the original adequacy procedure. Both gains reached their observed values together in 1784, 2 and 10 draws respectively. These frequencies apply to three fitted points. They do not measure error rates for whole families or for the rule across seven treatments.

# 4. T2K tests an excess and a benchmark separately

Let \(\theta_{13}\) denote the reactor mixing angle. For \(6.57\times10^{20}\) protons on target in January 2010–May 2013, T2K selected \(n=28\) electron-like events [5]. The central 68.27% exact Poisson interval for a fixed mean is 22.74–34.35. The zero-\(\theta_{13}\) mean \(b=4.92\) has systematic width \(\sigma=0.55\) events (11.18%, close to Table II's 11.1%). The excess is 23.08. The nominal mean \(a=21.6\) includes 17.3 appearance, 3.2 intrinsic beam electron, 0.1 muon charged-current and 1.0 neutral-current events. Mixing can change the background too. We use the separately reported null. The observed count exceeds \(a\) by 6.4.

For an uncertain mean with expectation \(\mu\) and width \(\tau\) we mix Poisson counts over a gamma law of shape \(\mu^2/\tau^2\) and scale \(\tau^2/\mu\). We apply Table II's 8.8% nominal error to the total as an assumption. We also try a lognormal of equal moments (80-point Gaussian quadrature), remove near constraints in the error budget, or add \(0.088\times17.3\) and \(\sigma\) linearly for a correlated nominal stress. For the near test, combine beam, unshared interaction and far transport percentages in quadrature, respectively \((25.9,7.5,3.5)\) nominal and \((21.7,6.8,7.3)\) null. This widens uncertainties at fixed means.

| Treatment | Null upper tail | Null 95% | Nominal two-sided | Nominal 95% |
| --- | --- | --- | --- | --- |
| Gamma | \(1.11\times10^{-11}\) | 1–10 | 0.245 | 12–32 |
| Lognormal | \(1.36\times10^{-11}\) | 1–10 | 0.245 | 12–32 |
| Without near constraint | \(4.84\times10^{-9}\) | 1–11 | 0.408 | 9–38 |
| Correlated nominal | \(1.11\times10^{-11}\) | 1–10 | 0.251 | 12–32 |

**Table 4.** *Only nominal predictive intervals include 28. Intervals are central integer counts. Tails include the observed count. The two-sided value doubles the smaller tail, capped at unity. The last row retains the baseline null.*

**Holds up.** The excess clears the required upper tail below 0.01 throughout Table 4. The benchmark clears 0.05 throughout on the two-sided check (below 0.01 throughout would challenge it). Even using only the baseline count mean and variance, Cantelli's inequality gives

\[ \Pr(N_{\mathrm{count}}\ge28)\le
 \frac{b+\sigma^2}{b+\sigma^2+(28-b)^2}=0.009709, \]

where \(N_{\mathrm{count}}\) denotes a random null count. This bound depends on accepting those moments. The much smaller model tails depend on distributional choices. T2K's momentum-angle likelihood and simulation calibration [5] answer a different question.

## 4.1. How far can other measurements take the prediction?

Table I in [5] assumes normal mass ordering, zero charge-parity phase and reference values \((r,j,d)=(0.1,0.5,2.4)\) for reactor mixing \(r=\sin^2(2\theta_{13})\), atmospheric mixing \(j=\sin^2\theta_{23}\) and absolute atmospheric mass-squared splitting \(d\) in \(10^{-3} \mathrm{eV}^2\). The later joint analysis describes an independently chosen parameter point [6]. We retain the simulation normalization and use only the leading vacuum term at the beam peak (295 km, 0.6 GeV). With \(\phi(d)=1.267\times0.001d\times295/0.6\), our expected count is

\[ a-17.3+17.3\,\frac{r}{0.1}\frac{j}{0.5}
 \frac{\sin^2\phi(d)}{\sin^2\phi(2.4)}. \]

The 2012 reactor average \(r=0.098\pm0.013\) [7] includes Double Chooz [8], RENO [9] and early Daya Bay [10], overlapping our reactor sample. The earlier T2K disappearance analysis [11] gives \(j=0.514\pm0.082\) and \(d=2.44^{+0.17}_{-0.15}\). It fixes reactor mixing at \(r=0.098\) and the phase at zero and shares beam periods, near constraints and detector inputs with appearance.

**Independent absolute prediction not reproducible from these inputs.** The central transfer gives 21.78. Crossing each central value and both quoted endpoints gives 27 totals spanning 16.81–27.26, below the observation by 11.19 to 0.74 events respectively. This range describes sensitivity of means. It has no coverage probability and omits counting fluctuations, interference, matter effects, phase and ordering changes, energy-dependent acceptance and the joint parameter likelihood. A single template integral cannot determine the flux, interaction and selection weights needed to integrate a different energy dependence.

# 5. What would change the conclusions?

The strongest limitation at Daya Bay is shared information. Periods separate events, yet full-run calibration and backgrounds fitted to candidates can transmit information between them. The covariance omits arbitrary shape errors and background-count dependence. Its derivatives use an oscillating reference for every family. Other monotone curves and time-dependent reactor spectra remain possible. A new measurement with more distance coverage, joint response and background uncertainties and precise resolution of both sides could meet the support or challenge rule. A count forecast for a disjoint T2K exposure would need a fixed energy-dependent transfer and shared nuisance model before opening the selection. Earlier appearance work [12] and the joint fit [6] reuse events.

**Conclusion.** The first Daya Bay bin drives a predictive advantage over M and P only. Our original rule gives no decision because the initial decline falls short of its threshold with equal period weights. Other nonincreasing survival laws remain untested. T2K's excess and compatibility with the fixed template survive the count tests. These results constrain descriptions of selected events. They do not identify a unique propagation law or particle content.

# Appendix A. Selection, uncertainty and implementation checks

**Daya Bay.** Photomultipliers read scintillation light. The earlier trigger used 45 channels or 65 photoelectrons [13]. The final selection [2] paired a 0.7–12 MeV prompt deposit with a 6–12 MeV capture candidate after 1–200 microseconds, rejecting flashes, muon intervals and extra activity. Neutron captures, alpha decays, gamma sources and boron-12 constrain response. We found no imposed survival minimum in those controls. Singles constrain accidentals, calibration sources test americium-carbon simulation and material estimates enter alpha-induced neutron rates. Muon correlations in candidates constrain lithium and helium. High-energy and tagged samples constrain fast neutrons and missed muons. We add no separate missed-muon term.

Propagate independent counting variances \(C\) by the log-ratio Jacobian (signed reciprocal group yields), preserving common near noise. Add outer products of background rate shifts with common americium-carbon, hall-specific fast and lithium/helium, detector-specific accidental (1%) and deployment-specific alpha-neutron errors. For model shifts take half the difference at opposite unit changes about O at \(A=0.1\), \(m=0.0024\), holding \(W\) fixed. Share detector efficiency and scale shifts (0.1063%, 0.2%, correlation 0.545) across periods. Combine power and yield errors (0.5%, 0.6%) in quadrature per core. Use global resolution shifts (30% per coefficient), four light-curve deviations and a 4% vessel off-diagonal shift balanced on the diagonal as a linear perturbation.

**T2K.** Timed photomultiplier hits in water [12] lead to contained events with low outer activity, inner energy above 30 MeV, timing from \(-2\) to \(+10\) microseconds and vertices at least 2 m inside the wall. Table I of [5] gives 377 such events, then 193 single rings, 60 electron-like, 57 above 100 MeV/\(c\) momentum, 44 without a decay electron, 39 below 1.25 GeV reconstructed energy and 28 after two-photon rejection. Energy assumes quasielastic scattering on a bound neutron. Cosmic muons, decay electrons, atmospheric events and hybrid photon samples test calibration and rejection [5], [6], [11]. Hadron data constrain beam simulation. NEUT models interactions. Near detector ND280 constrains 22 flux and five shared interaction parameters, leaving carbon-to-oxygen differences [5]. Neither experiment's tables recover discarded events or total trigger losses.

**Synthetic checks.** With independent Gaussian log-survival errors of 0.005 on training and test grids \(x=100,200,…,1000\), each of 1024 trials per truth favoured its generator O or M by over three against the other (seed 11032). At \((A,m)=(0.1,0.0025)\) the training mean biases were \((-0.000102,-0.000000122)\) for O and \((-0.0000163,0.00000906)\) for M, with scatters \((0.00242,0.0000315)\) and \((0.00174,0.000100)\) respectively. For gamma mixtures with means 10 and 35 and widths 2, the threshold of 21 events gave false-positive probability 0.00752 and power 0.994. These checks use designed leverage and do not calibrate experimental significance.

# Data and code availability

The designated repository is [github.com/Calculemus1685/c011-oscillation-tests](https://github.com/Calculemus1685/c011-oscillation-tests). We thank the Daya Bay Collaboration for the full release [4] and [2] ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), adapted by regrouping and modelling spectra). On 29 December 2026 we used `dayabay-data-official` 1.0.1, dataset 1.0.0. We checked the wheel digest against PyPI and detector totals against Table I. We consulted companion `dayabay-model` 1.8.4 for conventions. Version 0.4.2 cited in the documentation was unavailable from PyPI [not retrieved].

Use Python 3.12.13 with NumPy 2.5.2, SciPy 1.18.0, Matplotlib 3.11.1, PyYAML 6.0.3 and Poppler 24.02.0. See `code/REPLAY.md` for offline commands and `code/DATA-MANIFEST.tsv` for source links and checksums. The dated method record accompanies `METHOD.md`. The original results and the post hoc checks are separate files in `results/`.

# Production and review

The analysis and manuscript were produced with OpenAI GPT-6.3 Astra via Codex under the responsibility of Alexander Unzicker. Claude Opus 5.6 reviewed the earlier draft. The rejection prompted the weighting, bin and simulation checks. We invite readers to check the code, sources and interpretation.

# Closing note

Results in science are never final. The findings reported here depend on the data,
methods and sources available at the date of this paper. Further investigation,
independent repetition and criticism are welcome.

# References

1. F. P. An et al., Daya Bay spectral measurement (2014), arXiv:1310.6732v2.
2. F. P. An et al., Precision measurement at kilometre-scale baselines (2023), arXiv:2211.14988v1, doi:10.1103/PhysRevLett.130.161802.
3. Y. Ashie et al., Atmospheric oscillatory signature (2004), arXiv:hep-ex/0404034v1.
4. Daya Bay Collaboration, Full Data Release of the Daya Bay Reactor Neutrino Experiment (2025), [doi:10.5281/zenodo.17587229](https://doi.org/10.5281/zenodo.17587229).
5. K. Abe et al., Observation of electron neutrino appearance (2014), arXiv:1311.4750v2.
6. K. Abe et al., T2K joint appearance and disappearance (2015), arXiv:1502.01550v2.
7. J. Beringer et al., Review of Particle Physics (2012), [Neutrino Mixing listing](https://pdg.lbl.gov/2012/listings/rpp2012-list-neutrino-mixing.pdf), p. 23, doi:10.1103/PhysRevD.86.010001.
8. Y. Abe et al., Double Chooz disappearance indication (2012), arXiv:1112.6353v3.
9. J. K. Ahn et al., RENO disappearance (2012), arXiv:1204.0626v2.
10. F. P. An et al., Daya Bay disappearance (2012), arXiv:1203.1669v2.
11. K. Abe et al., Off-axis muon neutrino disappearance (2013), arXiv:1308.0465v2.
12. K. Abe et al., Evidence of electron neutrino appearance (2013), arXiv:1304.0841v2.
13. F. P. An et al., Daya Bay measurement with 1230 days (2017), arXiv:1610.04802v1.
