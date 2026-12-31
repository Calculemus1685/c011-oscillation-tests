# Reply to the assessment of the earlier Daya Bay and T2K manuscript

The verdict on the earlier PDF was **reject**. It stands. The revised paper retains the original rule and results, removes the incorrect explanation of the shortfall and reports separate exploratory checks. Claude Opus 5.6 assessed the earlier draft. This response makes no claim of endorsement.

The reviewed PDF has SHA-256 49ad173d9720cf5a6a0883d47aea1e037f1f33c203aa7f3e2e99461381f629ac. An offline reconstruction verified the manifest for 19 public files and 11 extracted tables. The synthetic checks, analysis JSON, observation table and figure matched the earlier outputs byte for byte. The additional calculations follow code/REVISION-PLAN.md and code/sensitivity.py. Their results are in results/sensitivity.json. No choice below changes METHOD.md.

## N1. Counting precision and period weights

Agreed. The earlier sentence was wrong. The minimum of 331 candidates addresses only the Gaussian approximation warning. The six-detector sample provides 38,147 of 357,432 withheld far candidates over the twelve bins. Its high contrast is 27.8 ± 24.5 in thousandths of a log unit, compared with 24.2 ± 10.5 in the seven-detector sample. Equal weights give 25.98 ± 13.96. Propagating the independent candidate variances through the ratio Jacobian gives a counting standard error of 12.49, or 80.06% of the total variance.

Holding the observed candidate shares fixed instead gives 24.58 ± 10.03 on the high side and 36.67 ± 8.07 on the low side. The high contrast rises from 1.86 to 2.45 standard deviations. Across treatments the ranges are 1.76–1.95 and 2.25–2.58. Table 2 shows both. The post hoc weighting changes the baseline to support without affecting the scores or adequacies. It still leaves the gain over the power plateau below three in the unit light response treatment. The support rule therefore fails the cross-treatment requirement with either weighting.

## N2. Which side distinguishes the models?

Agreed. The high side tests the initial decline. In the units above, oscillation, stopped dip and power plateau predict 34.8 ± 13.3, 29.1 ± 13.3 and 33.4 ± 13.7. The low side separates the predictions more clearly. Both controls can still produce a rise in the ratio because the near detectors also see losses. The opening, methods, results and conclusion now distinguish this shape check from a return in survival.

## N3. Simulation at experimental precision

We generated 8192 joint draws per training minimum using NumPy default_rng(11033), in oscillation, stopped dip and power plateau order, with the fixed baseline Gaussian covariance. We refitted every draw. Requiring both original contrasts and both gains gave 1667, 8 and 21 successes. The first fraction is 20.35% with a 95% Wilson interval of 19.49–21.23%, consistent with the report. Adding the two positive predictions and both adequacy checks gives 1512, 8 and 18. Table 3 gives all three full support rates with intervals. Under oscillation the rate is 18.46%. Failure to support does not by itself distinguish an undecided outcome from a challenge.

Both gains simultaneously reached the observed values in 1784, 2 and 10 trials respectively. The two control estimates are 0.024% and 0.122%, with 95% Wilson intervals of 0.007–0.089% and 0.066–0.225%. The report's estimates fall within these Monte Carlo intervals. We cannot reproduce the individual random draws without the original simulation details. These frequencies depend on the chosen generating points and covariance. They are not global probabilities against monotone laws.

## N4. Dependence on the first bin

Agreed. We removed each bin in turn in training and both targets, retained the corresponding covariance submatrix and refitted. The 1.3–1.8 MeV omission reduces the two gains from 4.35 and 3.49 to 0.23 and −0.06. The minima over the remaining omissions are 2.84 and 3.13. Subtracting 0.010 and 0.015 from the first log ratio in every period gives the pairs (1.37, 0.84) and (0.04, −0.37). These shifts are illustrations without a calibration probability. Section 3 and Figure 1 now identify the first bin. The headline describes a conditional comparison.

## R1. Other monotone curves

The conclusion now limits the preference to the stopped dip and power plateau. A freely fitted step function is outside the specified families. I could not verify the report's step-fit numbers from the description alone. The knots, constraints and fitting implementation were unavailable. The paper draws no numerical inference from that fit.

## R2. Light response

The reconstructed unit-response comparison gives 3.09 and 2.20. Section 3 connects this dependence to the first bin. Neither stress calculation identifies an actual calibration error.

## R3. Timing

The package includes the dated rule and code records. They document the internal chronology. The manuscript makes clear that readers cannot independently verify prior blindness from them.

## R4. Code

The local package includes the frozen programs, method, source manifest, reproduction instructions, outputs and exploratory checks. The repository link designates the intended location. This reply records no release.

## O1. Why both experiments appear together

Section 1 explains the common question of what one sample predicts about another. The reactor measurement tests a shape. The beam measurement tests a count that depends on a simulation normalization and uses overlapping reactor information in the transfer exercise. The verdicts remain separate. The original T2K count and transfer results reproduced unchanged.
