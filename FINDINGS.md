# Window Margin — exact authored timing findings

The frozen 375 finite timing contexts contain 102 targets that no decision at or after 04:00 can achieve. Sigma-z is below target in 162/375 overall, including 60/273 where the target is attainable. These exact counts stress a source-aligned scheduling formula with exact moments under authored non-Gaussian shapes, clipping and ties; they are not participant frequencies, a reproduction of Oralytics or evidence that the source claimed a distribution-free guarantee.

The Moment guard issues 132 certificates, with zero false certificates in the finite cohort. Of 243 uncertified schedules, 141 nevertheless meet the target and 102 do not. Thus uncertified does not mean failed or infeasible. For 12 zero-SD contexts, a strict one-minute lead covers the point mass while the unguarded zero-variance substitution ties and misses it. No claim follows for real estimated SD=0, which does not establish true zero variance.

| Endpoint | Exact count / denominator |
|---|---:|
| Target unattainable after earliest-time boundary | 102 / 375 |
| Sigma-z below target, all contexts | 162 / 375 |
| Sigma-z below target, attainable contexts | 60 / 273 |
| Guard certificates issued | 132 / 375 |
| False issued guard certificates | 0 / 132 |
| Uncertified guard schedules that still meet target | 141 / 243 |
| Sigma-z schedules moved later by clipping | 152 / 375 |
| Guard schedules moved later by clipping | 243 / 375 |
| Zero-SD cases improved by strict-time guard | 12 / 15 zero-SD cases |

## Openable examples

Context 26 is a symmetric two-point distribution, mean 05:00, SD 24 minutes, events at 04:36/05:24 with half the mass each and target 4/5. Sigma-z schedules 04:39 and covers only the later atom (1/2). The unclipped moment guard schedules 04:12 and covers both atoms. The label-informed latest-time oracle schedules 04:35. The policies have different achieved coverage; their conditional mean delays must be read with that coverage.

Context 1 has mean 04:00 and SD 12, events at 03:48/04:12. At or after 04:00, at most half the probability can be covered, below target 7/10. More nominal lead cannot repair an earliest-time restriction. Context 5 has events at 04:03/04:27 and target 4/5: the guard is clipped and uncertified but actually covers both atoms. Context 365 is a point mass at 04:15: the unguarded SD=0 decision ties at 04:15, while the guard at 04:14 covers it strictly.

## What the result establishes

The independent implementation uses exact rational masses, exact integer-minute rounding and exact survival probabilities. A stronger simple control is the standard one-sided Cantelli offset. The extension adds a true-zero-variance strict-time rule and explicit certificate status when clipping invalidates the sufficient moment bound. The oracle ceiling and latest feasible schedule use full distribution labels and are unavailable from mean/SD alone. Neither the standard bound nor the oracle is claimed novel.

The cohort comprises eight fixed mean-zero/variance-one shapes crossed with three SD scales, five means and three targets, plus fifteen nonduplicated point-mass contexts. Means and SDs equal exact distribution moments. There is no learned predictor, estimated uncertainty, temporal adaptation, participant data, BLR/GEE fitting, real reminder, clinical deployment or behavioral-outcome endpoint. Target-derived Gaussian critical constants are frozen rational approximations, not exact normal quantiles. Integer-minute rounding is a declared local choice. The source's empirical coverage/delay curves and personal data results were not reproduced.

Conditional delay is probability-weighted over covered support atoms and is null at zero coverage. The source paper's participant-specific empirical means and fraction-of-participants targets are a different aggregation. No unmatched-coverage delay comparison is presented as an improvement. Cohort counts are exhaustive properties of the authored stress grid, not natural rates; no confidence interval applies.

## Checks and provenance

Root prospective commit da596ddf7e164e345d146f9fcda7661d087fe11d sealed the protocol and concrete inputs before scoring. An independent checker imports neither the scorer nor any upstream code. It verifies 1,005 exact support atoms, every one of 540,375 integer-time survival states, 1,875 complete policy records, rounding inequalities, oracle times, certificates, null delays and all strata. Seven analytic controls, twelve malformed inputs and ten planted scientific corruptions pass/reject as intended; mutated case hashes are refreshed. Two clean local runs reproduce all 377 scientific JSON files and independently pass. Originals are retained; there was no scientific first-run failure or protocol amendment. Linux, browser and publication evidence remain separate.

The full source paper and all four page renders were read. A scoped search did not identify official SigmaScheduling code or participant data; no upstream program or participant record was acquired. Ben Marlin's live recruitment page now advertises an MS/PhD or PhD role for Summer/Fall2027, superseding cached older pages. Terminal-MS eligibility remains unresolved. No contact is authorized or sent.
