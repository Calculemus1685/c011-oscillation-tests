# T011 | What would distinguish the explanations?

Daya Bay asks whether a deficit shrinks again after reaching its deepest point. T2K asks whether electron-like events exceed the expected background and whether other measurements predict their number. Each test stands on its own.

## Daya Bay recovery (Q18)

Verify the official `dayabay-data-official` package or repository version against DOI 10.5281/zenodo.17587229 and match it to arXiv:2211.14988, Table I and Eq. 3. Prioritize prompt energy counts by detector and period, bin edges, background rates and shapes, exposure, efficiencies, reactor distances and time weights, energy response and correlated errors.

Compare oscillation with survival that cannot increase as distance divided by energy grows. Apply each law to all reactor paths, including those to near detectors, before averaging and accounting for energy resolution. Use common calibration constraints. Check relative detector response and background shifts against controls.

- **Support.** Oscillation predicts recovery in withheld spectra, fits those observations adequately and beats the allowed monotone models across calibrated controls.
- **Challenge.** With enough sensitivity to resolve the predicted rise, withheld data robustly exclude it. Check whether monotone attenuation predicts the same data successfully.
- **Undecided.** A far-to-near ratio can turn as its denominator changes. Limited distance coverage, uncertain weights or comparable predictions warrant only a conditional shape comparison. Quantify its sensitivity to the missing inputs where possible.

## T2K appearance (Q9)

From arXiv:1311.4750, Tables I–II, trace selection counts, background components, signal assumptions, near-detector constraints and systematic errors. Prefer spectra with matching cuts and exposure. Otherwise use the final count. Trace the disappearance likelihood in reference [30] and the reactor mixing constraint through the 2012 Particle Data Group average to their original samples.

- **Support.** Test whether the count exceeds the background after propagating uncertainty. For predictive support, require an independent conversion forecast that separates signal from background and agrees with the count.
- **Challenge.** A precise null can exclude a predicted excess. Even a clear excess can fall outside the allowed conversion predictions. Require disagreement to survive background, selection and shared uncertainty checks.
- **Undecided.** A wide range across phase and mass ordering can leave both explanations viable. Reusing the appearance count to set the signal removes the independent test. Report conditional bounds or template comparisons separately.

## Before testing

Use T007 as a locator. Check prior and later studies for similar tests and sample overlap. Freeze exclusions, prediction targets, uncertainty scenarios and decision thresholds from redacted schemas. Validate sensitivity and false positives on synthetic cases. Log unexpected leads separately. A failure challenges the tested implementation only.
