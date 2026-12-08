# Window Margin

An interactive timing-policy debugger after [SigmaScheduling](https://arxiv.org/abs/2507.10798v2). Independent study by Harsh Kashyap.

[Open the application](https://harsh23kashyap.github.io/window-margin/) · [Findings](FINDINGS.md) · [Frozen protocol](PROTOCOL.md) · [Source ledger](READING.md)

Of 375 authored finite distributions, 102 targets are unattainable after the earliest-time boundary. Sigma-z misses 60 of 273 attainable targets. A standard moment bound with an explicit strict-time/clip guard issues 132 certificates, none false in this finite cohort. This is a mathematical stress test with exact known moments, not participant data, clinical benefit or a full source-study reproduction. The paper does not promise a distribution-free guarantee.

Open context 26 to compare an attainable target miss; context 1 demonstrates the clipping ceiling, context 5 an uncertified success, and context 365 a zero-variance tie. Move the time probe for exact browser calculations, replay every support atom, filter saved results and export full JSON or support CSV. Saved policies never rerun in the browser. The label-informed oracle uses information unavailable to moment-only policies.

## Reproduce

Python 3.12 or later, standard library only, CPU; no packages, model or private dataset required.

```sh
python3 research/check.py --report analysis/recheck.json
python3 research/controls.py
python3 research/fresh_check.py
python3 build.py
python3 -m http.server 8000 --directory website
```

For a separate fresh study, use `python3 research/study.py --output /tmp/window-margin-results` and validate with `python3 research/check.py --output /tmp/window-margin-results --report /tmp/window-margin-check.json`. Do not overwrite the original results. Two clean runs compare every one of 377 scientific files; timing/environment records are separate. Each scientific invocation is bounded by the prospective 300-second budget.

The root Git commit seals protocol and concrete inputs before scoring. See inputs/seal.json for scope: its scheduling_endpoints_scored=false records that historical sealing stage. Exact input and protocol bytes remain unchanged. Gaussian critical coefficients are frozen finite rational approximations. Coverage and delay use exact fractions; delay is undefined at zero coverage.

Acquired papers/figures, private routing notes and machine execution metadata are excluded. No source participant data or upstream program is redistributed or executed. Code and authored results are MIT; see NOTICE.md for source attribution. QA.md states tested interactions and remaining manual gaps.
