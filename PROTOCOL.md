# Window Margin — prospective clipping and coverage audit

Frozen before cohort scoring, December 8, 2026. Independent mathematical study after SigmaScheduling, arXiv2507.10798v2, September 12, 2025. All four selected-paper pages, Equation 1 and unnumbered formulas, Figures 1–3, Table I and references were read and rendered before design. No appendix is present. Official code or participant data was not identified by the scoped artifact search; this is a bounded independent implementation, not a reproduction of the Oralytics analysis.

## Question and hypothesis

When a scheduler cannot act before an earliest allowed time, how often does a nominal uncertainty-based coverage target fail on authored finite timing distributions, and can an explicit moment certificate avoid claiming a guarantee lost to clipping or strict-time ties? Hypothesis: Gaussian critical values do not guarantee the nominal target for non-Gaussian or clipped timing distributions, while an exact moment-bound guard issues only correct certificates under its declared exact-moment assumption. The paper evaluates empirical curves and does not claim a distribution-free guarantee; this study must not attribute that stronger claim to its authors.

## Concrete cohort and information boundary

The study day uses integer minutes 0–1440; earliest allowed decision is minute 240 (04:00), matching the paper's morning clipping rule. Predictions equal the true finite-distribution mean; uncertainty equals its true SD. Exact moments deliberately isolate distribution shape, clipping and tie effects. They are not estimated from trial data or claimed available to real deployments.

Use these eight ordered mean-zero, variance-one finite shapes, written as offset:probability:
1. symmetric: -1:1/2, +1:1/2.
2. early-tail: -3:1/10, +1/3:9/10.
3. late-tail: -1/3:9/10, +3:1/10.
4. center-heavy: -2:1/8, 0:3/4, +2:1/8.
5. rare-tails: -3:1/18, 0:8/9, +3:1/18.
6. early-three: -2:1/6, 0:1/2, +1:1/3.
7. late-three: -1:1/3, 0:1/2, +2:1/6.
8. four-point: -2:1/10, -1/2:2/5, +1/2:2/5, +2:1/10.

For each shape, cross SD scale {12,24,48} minutes, mean offsets {0,15,30,60,120} minutes after 04:00, and target coverages {7/10,4/5,9/10}, in that nested order. This yields 360 contexts. Add one degenerate shape with all mass at its mean, SD scale 0 only, the same five mean offsets and three targets: 15 more contexts, avoiding duplicate zero-variance scale copies. Total 375. All transformed event times are exact integer minutes within the study day. Preserve every support atom and its rational weight. No randomness, seed, sampled participant, train/test split, outcome-based exclusion or optional stopping applies.

Freeze the complete concrete support, weights, mean, SD, clipping bound, target, critical coefficients and stable context IDs before evaluating schedules. Input moment and domain validation is structural preparation, not a scheduling endpoint. Gaussian multipliers are the Python NormalDist inverse CDF at the three targets, converted once to decimal-string rational constants in the frozen input. These finite constants approximate the Gaussian critical values; no exact Gaussian quantile or clinical coverage guarantee is claimed. Scoring thereafter uses integer/Fraction arithmetic only.

## Methods and fair comparisons

Every method sees the same frozen mean, SD, earliest time and target; only the labeled oracle also sees the complete finite distribution. Each produces one integer-minute decision time. A decision at t covers an event at T only when t < T. Equality is a miss. Floor a continuous proposed time to a whole minute, then clip upward to 04:00. Rounding/clipping are explicit local implementation choices; the paper does not specify an integer-minute grid.

- Fixed one-hour lead: max(240, mean - 60). This is a simple source-aligned comparator, not a tuned reproduction of the paper's entire F curve.
- Sigma-z: max(240, floor(mean - z_p × SD)), independently implementing Equation 1 with c=-z_p. The target-derived c varies across authored target contexts, rather than claiming the paper used those c values. Gaussian assumptions are not met by most authored shapes.
- Moment offset: max(240, floor(mean - SD × sqrt(p/(1-p)))). This is the standard one-sided Cantelli control, not a novel method. With positive true variance and no upward clipping, strict-before coverage is at least p. Zero variance needs a separate tie rule and is not certified merely by substituting SD=0.
- Moment guard (extension): use the moment offset for positive variance. For exactly zero true variance, use mean - 1 minute to precede the point mass strictly. Record the raw integer decision, clipped decision and certificate status. Issue a target certificate only when the raw decision is at least 240, with the positive-variance Cantelli justification or the exact degenerate tie justification. When clipping moves the raw decision later, retain the clipped schedule for comparison but label it uncertified. Uncertified does not mean infeasible; no abstention or intervention delivery is implied.
- Exact latest-time oracle: using full support labels, find the latest allowed integer time with strict-before coverage at least p. If none exists, record infeasible with a null decision and null delay. This diagnostic is unavailable from mean/SD alone and is not a deployable proposed method.

Compute floor(mean-sqrt(q)) exactly as mean-ceil_sqrt(q), since every mean is an integer. Use integer square-root comparisons on rational q; no floating tolerance changes a boundary. For Sigma-z, use the frozen rational z_p times the integer SD and exact rational ceiling. Retain all raw and clipped times.

## Endpoints and interpretation

Primary report: exact count/fraction of Sigma-z schedules below their nominal p, both over all 375 contexts and separately where the oracle says p is attainable. Report the exact structural ceiling C=P(T>240) for every context and the count where C<p. C is label-informed diagnostic knowledge, not an estimate available to a real scheduler. The equivalence C<p iff no allowed decision can meet p is independently checked.

Extension endpoint: number of Moment guard certificates issued, number of issued certificates whose actual coverage is below p (must remain zero to support the hypothesis), number of uncertified schedules that nevertheless meet p, and comparisons with the unguarded zero-variance substitution. Do not claim a failed target in an uncertified schedule is a false certificate. Keep clipping, non-Gaussian shape and zero-SD strata separate. Save all results if the hypothesis fails.

Secondary: exact achieved coverage, target shortfall, clipping indicator, number/weight of tied events, and mean lead time conditional on coverage for each scheduled policy. Conditional delay is null if coverage is zero. Compare delay only with its accompanying achieved coverage and denominator; no global statement of better timing from unmatched coverage is permitted. Oracle delay and lead-time gaps are diagnostic, not scientific effect sizes. Whole-cohort averages describe the deliberately crossed finite stresses, not natural population frequencies. There are no confidence intervals, prospective outcomes, participants or clinical-benefit endpoints.

## Validation and resources

Before cohort scoring, use analytic development controls for strict ties, zero-covered-event null delay, a two-point symmetric distribution, a zero-SD point mass and one-minute repair, clipping ceiling at equality, unclipped positive-variance Cantelli coverage, and latest feasible oracle timing. These controls are mathematically specified, not selected from observed evaluation successes.

An independent checker must not import the scorer. It must reconstruct exact moments/weights, evaluate all support events, verify exact rational ceiling/square-root rounding inequalities, enumerate every allowed integer time for the oracle, verify all certificate logic and aggregates/strata. Reject at least ten invalid inputs and eight planted corruptions spanning events, weights, times, clipping, strict ties, coverage, delay/null handling, certificates and aggregate counts. Preserve first failures without silently replacing evidence. Two clean temporary runs must reproduce all exact scientific JSON files; timing/environment metadata is separate.

Python standard library only, CPU, no solver/model training, external APIs, GPU, participant data or clinical record. A complete study, independent check and each controls invocation have 300-second limits. Retain partial evidence on timeout; no tuning or cohort changes. No policy is selected based on observed cohort outcomes.

## Application, publication and contact

Window Margin will display a saved finite timing distribution, earliest-time boundary, raw/clipped policy decisions, strict coverage and conditional delay. Visitors can compare policies, replay the support atoms and export the complete case with exact weights, method evidence and hashes. Distinguish source scheduling formula, standard control, guard certificate and unavailable oracle knowledge. Never imply a real model ran, a reminder was sent or a clinical outcome improved. Handle empty/invalid/error/recovery states and desktop/phone access, with text alternatives for plots.

Only independently authored inputs/code/results/site and appropriate attribution may be public. Acquired PDFs, source figures, health participant data, private contact records and machine metadata are excluded. Ben Marlin's direct-live page advertises an MS/PhD or PhD opening for Summer/Fall2027; terminal-MS eligibility remains unresolved. No admission/enrollment/PhD intention, CV attachment, publication or contact is invented. No email, Gmail draft, form, issue or PR message is authorized or sent. Required sender history remains unverified.
