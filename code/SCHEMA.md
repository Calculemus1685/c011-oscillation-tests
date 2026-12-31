# Sealed input contract

All analysis files are UTF-8 TSVs under logical path `data/`, with one header, tab separators, LF, decimal points and no row indices. Resolve logical paths with the dispatcher's record. Numeric columns are finite. The only missing value is a literal hyphen in the first observed T2K cell. No combined detector or period totals are analysis rows.

## Daya Bay

Use integer period labels **6, 8, 7**, in time order. Detector codes in hall order are AD11 AD12 | AD21 AD22 | AD31 AD32 AD33 AD34. These correspond to published detectors 1 2 | 3 8 | 4 5 6 7. Period 6 omits AD22 and AD34, 8 uses all, 7 omits AD11. These 21 combinations index spectra, rates, exposure and paths, in period then detector order.

| File | Rows | Columns in order and meaning |
|---|---:|---|
| spectra.tsv | 5040 | period ad bin low high candidates accidentals alpha_neutron amc fast_neutrons lithium_helium |
| rates.tsv | 105 | period ad source per_day sigma_day |
| exposure.tsv | 21 | period ad live_days effective_days proton_factor daily_accidentals |
| paths.tsv | 126 | period ad core metres emitted |
| edges.tsv | 27 | edge_MeV |
| controls.tsv | 7 | parameter nominal sigma_percent |
| nonlinearity.tsv | 458 | MeV nominal pull0 pull1 pull2 pull3 |
| iav.tsv | 240 | in0 through in239, in numerical order |

**Spectra.** Within each group, integer bin i runs from 0 to 239 with reconstructed prompt edges i/20 and (i+1)/20 MeV. The selection starts at 0.7 MeV. Lower bins are structural zeros, including for backgrounds. The integer candidate count includes backgrounds. The last five columns are separate unit-sum bin masses in the same grid, never densities or observed counts. The release combines fast neutrons and a contribution from missed muons in its fast-neutron template. To reproduce the published binning, sum within the edge grid 0.7, then 1.3 to 7.3 in steps of 0.25, then 12 MeV. Keep bin correlations if reusing the same near data.

**Exposure and sources.** Rates and absolute errors are in events per day before the veto and multiplicity acceptance. Source strings follow the five spectrum columns in order. Multiply by effective_days, the sum of daily live seconds times joint acceptance divided by 86400. live_days omits acceptance. For accidentals the release model instead sums daily rates times daily effective days. That sum is daily_accidentals in events, an alternative central value to the period approximation. proton_factor is relative target size, applicable to reactor events only. The common detection efficiency and nominal target count can be absorbed into a common yield in a relative analysis.

Each detector-period has six core rows R1 through R6 in order. metres is the fixed path length. emitted is the sum of the weekly model rate per second times the detector's daily effective seconds, matched by UTC interval, with no geometric, target, oscillation, interaction or response factor. For relative weights use emitted divided by squared distance. It **already includes exposure**. Emission weights are integrated above threshold and derive from the release's fission model. They do not capture time-dependent spectral differences. A common emitted spectral shape within a period is an assumption.

**Controls.** sigma_percent is a relative percentage for every row. Parameter order is a_nonuniform, b_stat, c_noise, efficiency_factor, energy_scale_factor, thermal_power, accidental_scale. For visible energy E in MeV use fractional width sqrt(a²+b²/E+c²/E²). Resolution is common in the companion implementation. Efficiency and energy factors have within-detector correlation +0.545 from detector_relative.yaml. Use distinct detector errors, accounting for repeat deployment. thermal_power is per core. The paper also quotes a 0.6% per-core fuel yield uncertainty. Use common AmC, hall-specific fast and lithium/helium pulls per source, detector-specific accidental scales, and separate alpha-neutron errors as guides from the release README. Cross-period correlations need explicit choices. The accidental_scale nuisance is an alternative to the table error. The release does not provide a complete covariance of selected spectra in these files.

**Response.** The inner acrylic vessel matrix maps equal-width prompt bins (same 0 to 12 grid) by output row and input column. Columns 0–19 vanish, higher columns sum to one. The release gives a 0.04 absolute uncertainty on the off-diagonal scale around unity. Preserve normalization of valid columns if varying it. The liquid scintillator curves use deposited energy 1.022 through 11.990 MeV in steps of 0.024. Each is a dimensionless multiplier. The nominal visible energy is E times nominal. A unit nuisance adds E times (pull minus nominal) per detector_lsnl.yaml. Treat extrapolation outside the grid explicitly. Companion code orders vessel, light response and relative scale, then visible-energy resolution. These are forward model inputs. Do not apply a second correction to released counts. A mapping from incoming antineutrino energy to positron deposition is still needed. State recoil, threshold and any resolution approximations.

## T2K

| File | Rows | Columns in order |
|---|---:|---|
| selection.tsv | 8 | stage observed appearance_cc mu_cc beam_e_cc nc total_mc |
| errors.tsv | 5 | component nominal_pct null_pct |
| inputs.tsv | 4 | parameter value minus plus |

**Selection.** Ordered stage labels fv, fcfv, single, electron, momentum, no_decay, energy, pi0_veto. The first is a true fiducial volume simulation with no observation. Subsequent observations are integer counts in nested selections. The final row alone is the final sample. Simulated columns are event expectations, respectively appearance charged current, muon charged current, beam electron charged current, neutral current and total. Accept independent last-digit rounding. Table I uses normal ordering, sin²(2θ13) = 0.1, sin²θ23 = 0.5, Δm²32 = +0.0024 eV² and δ = 0. The paper's other fixed inputs are sin²θ12 = 0.306 and Δm²21 = 0.000076 eV². Baseline 295 km, beam peak 0.6 GeV, exposure 6.57 × 10²⁰ protons on target. A peak-energy probability alone does not determine the selected yield.

**Errors.** Ordered labels beam_near, beam_no_near, unshared_xsec, far_transport, total. Table II gives percentage RMS divided by mean at nominal and zero θ13, respectively. beam_no_near replaces beam_near in an illustrative loss of the near constraint. It is not an extra term. The total is published separately. These summaries do not define correlations or tail laws. See DISCREPANCIES.md for interpretation.

**Inputs.** Each uncertainty is a positive magnitude. null_events is the paper's separate zero-θ13 candidate expectation and absolute systematic error in events. The null_pct total describes the same uncertainty to rounding. reactor_sin2_2theta13 is the dimensionless PDG 2012 average and its quoted Gaussian width. mu_sin2_theta23 (dimensionless) and mu_abs_dm32_milli (units 0.001 eV²) are the earlier disappearance point estimates and reported errors in normal ordering, including asymmetric mass errors. These marginal summaries cannot reproduce the joint likelihood or its shared nuisance dependence.
