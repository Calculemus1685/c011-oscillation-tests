# T011 | Design before access to measured values

Can a model trained on one Daya Bay configuration predict the shape seen in the other two? Does the final T2K count exceed its zero-mixing expectation, and can another measurement predict its size? Keep separate verdicts. The inputs are selected records (E2), model parameters (E3) and partly tuned simulations (E4). The analysis concerns description and conditional prediction. It cannot count flavours or identify elementary constituents.

Use only the eleven logical tables in SCHEMA.md. Verify the sealed record mapping, sizes and hashes before use. Enforce headers, row counts, ordered keys, active sets, grids, finite values, integer counts, structural zeros, nonnegative templates, rates, errors and emissions, positive lengths, detector exposures and target factors, effective days at most live days, constant lengths per path and the specified missing cell. Check unit sums including the empty vessel columns as in extract.py (absolute tolerance 2e-7 for sums and 1e-8 for coordinates). Require nested observed T2K counts, nonnegative simulation, component sums within 0.251 events and positive input error magnitudes. Reject corrupt contracts. Flag a scientifically undefined comparison separately and retain the other experiment. No outcome-dependent cuts, adjustments or retries.

## Daya Bay | A prediction across operating periods

Use the twelve 0.5 MeV bins from 1.3 to 7.3 MeV, pairing interior release bins to reduce counting noise and excluding threshold and broad end bins. Sum counts and backgrounds before taking ratios. Multiply each source template by rate times effective days, substituting daily_accidentals for the accidental count. Sum active detectors in each hall. Let C be candidates, B background and Y = C − B. Require positive Y throughout. For detector d and core r in each period use w_dr = proton_factor times emitted divided by metres squared. Let W be the sum of these weights in a group. Exposure enters w once.

Use F = hall 3 and N = halls 1 and 2 combined. For each bin take y = log[(Y_F/W_F)/(Y_N/W_N)]. Use hall 2 versus hall 1 in the same formula as a relative response check. Train on the eight-detector F/N spectrum alone. Predict the concatenated six- and seven-detector F/N spectra as the primary target. Reserve all three hall 2/1 spectra as a diagnostic, conditional only on training. They reuse near events and supply no extra votes. Distinct periods separate selected events. Shared calibrations and background estimates, including fits to candidates, preclude a fully independent forecast.

### Two survival laws and one more flexible control

Use x = L/Eν in metres per MeV and phase u = 1.267 m x with m in eV². Use an effective vacuum model with survival 1 − A f(u) − S(x). Take S = 4s(1−s) c⁴ sin²(1.267 × 0.000076 x), s = 0.306 and c² = (1 + sqrt(1−A))/2. The solar inputs follow the fixed benchmark in SCHEMA.md. This approximates the fast doublet with one effective frequency. Apply this same slow loss to all models and check monotonicity of S over sampled paths.

- O uses f = sin²(u).
- M uses f = sin²(min(u, π/2)). It gives the same initial dip but stops recovering after the first minimum.
- P uses f = min((2u/π)^p, 1) with p in {0.5, 1, 2, 4}. This permits different approaches to a plateau.

Give equal discrete mass to each grid point within each model. Use A from 0 to 0.20 in steps of 0.005 and m from 0.001 to 0.004 in steps of 0.00005. These are design ranges, with a turnover scale near the benchmark in SCHEMA.md. Include all duplicates at zero amplitude. The extra shape index in P is averaged over. These finite families leave other monotone laws untested.

Sum over true prompt centres t = 1.025, 1.075, …, 11.975 MeV. Take Eν = t + 0.782 MeV, approximating threshold kinematics and neglecting recoil. Weight each centre by q = (Eν − 1.806)² exp[−(Eν − 1.806)/1.15], a smooth trial interaction spectrum with energies in MeV. This is a within-bin weighting assumption, with no prediction of absolute flux. Apply the vessel matrix, then at each output centre z use visible mean v = z times the linearly interpolated nominal light multiplier (constant endpoints) times relative energy scale. Use Gaussian bin probabilities from the differences of cumulative normals with width sqrt(a²v²+b²v+c_noise²) from controls.tsv. Preserve lost tails. Denote the resulting bin probability by R_db(t). Use nominal efficiency and scale factors. For speed, precompute response sums against q and q times each loss shape by path and frequency, then combine linearly over amplitude including its solar coefficient. Form group expectation

    H_gb = Σ_{d in g,r,t} w_dr efficiency_d q(t) survival(x_dr(t)) R_db(t).

Replace Y by H in the normalized log ratios, keeping W fixed. Thus both numerator and denominator undergo propagation and smearing. The common incident shape cancels only approximately. A minimum in the ratio need not be a minimum in survival.

### Errors shared across observations

Use a Gaussian approximation on the joint vector of log ratios. Construct V once per scenario, identical for all competitors. Propagate independent hall candidate variances C through the Jacobian of y with respect to hall Y (signed reciprocal group Y for each contributing hall). This retains shared near noise. Add outer products of the following one-standard-deviation shift vectors. Assume independent pulls except where specified.

1. Propagate background shifts through the same Jacobian with subtraction sign. Use sigma_day times effective days times the template. For accidentals instead use the control fractional error times daily_accidentals by detector. Use one AmC pull, one per hall per source for fast and lithium/helium, one per detector-period for alpha-neutron. Reuse other pulls over periods.
2. Compute model shifts as half the difference between plus and minus perturbations, using the fixed O reference A = 0.1 and m = 0.0024 for derivatives only. Use relative control errors in percent divided by 100. Vary efficiency and scale per detector across periods, adding both cross products times 0.545 within each detector. Vary emitted per core across periods with independent power and 0.006 yield fractions in quadrature. Leave W fixed in the shifts.
3. Vary each resolution parameter globally and each common light curve by ±(pull − nominal). Vary the vessel off-diagonal entries by factors 1 ± 0.04, restoring valid column sums through the diagonal. For this derivative use the linear tangent even if an endpoint would be nonphysical.

Require finite calculations and positive definite V. Report minimum hall C and flag C below 25 in any fitted or checked bin as a Gaussian approximation warning. The observed variance estimates are plug-ins. Training uses only training rows of the Jacobian and corresponding covariance block. Held-out observations enter the error estimates used to score them. Scores are conditional Gaussian diagnostics, without exact sampling calibration. Missing shape and time dependence, background-count covariance and the fixed derivative point limit interpretation.

Run the following separate changes from baseline, recalculating the entire comparison each time.

- Remove cross-period blocks of V, retaining all within-period covariance.
- Use period rate times effective days and its table error for accidentals, preserving detector correlations.
- Use the identity light multiplier with no light pulls to probe the corrected-axis ambiguity.
- Change the spectral scale 1.15 to 0.85 and 1.50 separately.
- Allow an additional independent core tilt per period, multiplying q for that core by 1 ± 0.01(Eν − 4) in the derivative calculation. This is a stress size per MeV with no claimed calibration.

### Scoring and interpretation

For each family use weights proportional to exp(−χ²_train/2) on the grid, normalized with log-sum-exp. Report training minimum χ², maximizing point (first in ascending A,m,p order on ties), marginal means and mass at either endpoint combined for each of A and m. For each target block U (primary or diagnostic), take T as training and K = V_UT V_TT^{-1}. The conditional distribution at grid point i is normal with

    h_i = model_U,i + K (y_T − model_T,i)
    D = V_UU − K V_TU.

Compute the normalized mixture log density at y_U including the Gaussian determinant. Report differences O minus M and O minus P in natural logs. Give predictive mean h and covariance G = D + weighted covariance of h_i. Check adequacy with distance (y_U − h)' G^{-1} (y_U − h). Compare with 4096 draws from the same weighted mixture, sampling grid indices then adding normal noise with covariance D. Use (1 + number at least as large)/(4097). Use NumPy default_rng with seed 11031 reset for each block and model. This checks conditional consistency, with no scan for the best subset.

For the observed recovery contrast take equal period averages over the two targets. Compare the first bin and separately the mean over 5.3–7.3 to the mean over 2.3–3.3, subtracting the latter in both cases. Report both differences in log units with standard deviations from V_UU, predictions and spreads from h,G and standardized prediction errors. These windows probe both sides of the benchmark dip. A positive first contrast alone is insufficient.

- Indicate a ratio turnover if both observed contrasts exceed twice their own standard deviations. Indicate conditional support for O if this holds, O predicts both positive, both log advantages exceed 3, and O adequacy exceeds 0.05 in target and diagnostic.
- Challenge O if its predicted first contrast exceeds twice its predictive spread, the observation lies over three predictive standard deviations below that prediction, O target adequacy is below 0.01, and the same monotone competitor leads by over 3 and passes both adequacy checks above 0.05. Report other poor fits as such.
- Require the same decision across scenarios for robustness, with no small-count warning and less than 0.25 posterior endpoint mass for each A and m in the favoured model. Otherwise label the result conditional or undecided and identify the failed criteria. These thresholds are descriptive, without a global significance claim.

## T2K | Count excess and a fixed benchmark

Tabulate cut survival fractions relative to the preceding stage for observed counts and for each simulation component and total. Mark unavailable or zero denominators. Give the final simulated composition. The nested observations supply one final count n at pi0_veto. Use null_events for mean b and its larger error σ for the zero-mixing test. Compare σ/b to the null total percentage. Keep the nominal total_mc, denoted a, distinct from b. Give n − b, n − a and the count n with its central 68.27% exact Poisson interval (Garwood).

Use Poisson sampling with a gamma-distributed mean matching each prescribed mean μ and standard deviation τ. Equivalently use a negative binomial with shape μ²/τ² and success probability μ/(μ+τ²), or Poisson at τ = 0. Report inclusive upper and lower tails and central 95% integer predictive intervals. Use upper tail for excess and twice the smaller tail capped at one for benchmark adequacy. Use b,σ and a,a times nominal total fractional error. Repeat separately with

1. a lognormal mean with the same moments, using 80-point Gauss-Hermite integration over a standard normal with log variance log(1+τ²/μ²) and log mean log μ minus half that variance,
2. a loss of near constraints, replacing the total fractional error at each hypothesis by the quadrature sum of beam_no_near, unshared_xsec and far_transport fractions in its column,
3. nominal error applied only to appearance_cc, adding σ linearly for a fully correlated background stress. Leave the null unchanged here.

For n > b also give the moment-only Cantelli upper bound (b+σ²)/(b+σ²+(n−b)²) on the null upper tail, otherwise one. Indicate excess if upper tails are below 0.01 across the specified distributions and error scenarios. State separately whether the bound guarantees that threshold. Count agreement with the fixed template requires two-sided tails above 0.05 throughout. Values below 0.01 throughout challenge that template. Otherwise report ambiguity. These are conditional count checks, with no inference of the collaboration's significance.

Quantify how far external inputs alone take a transfer. Hold nominal backgrounds a − appearance_cc fixed. Multiply appearance_cc by

    (r/0.1)(j/0.5) sin²(1.267 × 0.001 d × 295/0.6)
                       / sin²(1.267 × 0.0024 × 295/0.6),

where r,j,d are the reactor, muon mixing and milli-unit mass entries of inputs.tsv. Tabulate the central transferred total and range over the 27 combinations of central, lower and upper quoted points. Report n minus these extrema. This leading vacuum term at beam peak is an illustrative sensitivity to the inputs. The range has no coverage interpretation. It omits interference, matter, phase and ordering variation and energy-dependent acceptance. No independent prediction verdict is available because the absolute normalization comes from Table I and the required transfer and shared likelihood are missing. Record overlap with Daya Bay and T2K disappearance as traced in SOURCE-CHAIN.md. Never combine scores.

## Validation and records

Use production routines before opening empirical inputs. For mock data exercise all table types, hash rejection, a malformed key and the full CLI including scenarios. Require finite valid outputs, correct plot generation and the following checks.

- Identical survival one gives zero normalized log ratios with common detector response to 1e-9. Check monotone loss and agreement of O and M through π/2 to 1e-12. Verify bin sums against direct addition and shared-near covariance against a hand-built Jacobian to 1e-9. Check one-point conditioning against a two-variable normal with unit variances and correlation 0.5 (training residual 2 gives shift 1 and variance 0.75).
- With default_rng(11032) use 1024 independent mock draws per truth on identical training and test grids, ten x values equally spaced from 100 to 1000, model means log survival, A = 0.1, m = 0.0025, O then M truth and independent 0.005 Gaussian errors. Use the same grid weighting and predictive density routines, vectorizing or batching without adequacy draws. Report bias and scatter of estimated A,m and frequencies of each score preference over 3 in the O versus M comparison. For the generating family use the training posterior means and require absolute mean signed errors below 0.02 and 0.0003 respectively, O preference above 80% for O and below 5% for M. This verifies recovery under designed leverage only.
- Check zero-width tails against Poisson, gamma shape one against geometric tails, transfer at the benchmark against unity and quadrature weights against unit mass to 1e-10. For gamma mixture μ = 10, τ = 2 compute the smallest integer giving upper tail below 0.01. Require exact false-positive probability below 0.01 and power above 0.8 under μ = 35, τ = 2. Record both. Stop before empirical access if validation fails.

Save all decisions, assumptions used numerically, checks, scores and scenario shifts from baseline in results/analysis.json. Save bin-level candidates, backgrounds, net yields, ratios, errors and model predictions plus T2K cut flow in results/observations.tsv with explicit row types and units. Include any unexpected lead as exploratory in JSON only. Draw results/figures/test.pdf with the named six- and seven-detector Daya Bay F/N observations in log units with marginal one-standard-deviation bars from V and three baseline conditional mean curves, distinguished by colour and line type, against reconstructed prompt energy in MeV. Include a legend and period labels. Keep validation and software records in the separate phase-4 deliverables. No post-access changes.
