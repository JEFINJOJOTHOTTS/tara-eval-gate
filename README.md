# Tara RF Planner Evaluation Gate (Scenario B: bad output after a change)

Runs a 16-case evaluation set against a candidate prompt (or model) **before it goes live** and blocks the change if quality drops.

## What it checks
- **Rules (13 checks):** frequency never above 4; budget under 50 lakh is refused and never raised; flights within 90 days; SOV ignores geography; RF keeps geography.
- **Facts (5 checks):** genres come only from the brand's audiences; every genre has a reason; an unknown brand invents no genres.
- **Format (7 checks):** output is valid JSON, has all required keys, and has a valid status.

**Gate:** BLOCKED if pass rate is below 95% or more than 3 points under the stored baseline (`eval/baseline.json`). Exit code 1, so it works in CI (`.github/workflows` snippet below).

## Run (Python 3.8+, no dependencies)
```
python3 evaluate.py prompts/baseline.txt            # PASSED
python3 evaluate.py prompts/tone_tweak_safe.txt     # PASSED (harmless wording change)
python3 evaluate.py prompts/regression_no_cap.txt   # BLOCKED (87.5%, cap rule removed)
python3 evaluate.py prompts/broken.txt              # BLOCKED (0%, rules and JSON instruction dropped)
python3 tests/test_gate.py                          # 4 tests
```
## Offline mock vs real model
By default `agent.py` uses a **deterministic mock** that obeys only the rules written in the prompt, so a deliberately broken prompt fails reproducibly. To test a real model, set `ANTHROPIC_API_KEY` (and optionally `MODEL`); the same cases and checks run against it. The real-model path is not tested here.

## Assumptions
Rules come from the Nov 18 Tara session (cap 4, 50 lakh minimum, 90 days, SOV platform-wide, genres from brand audiences with reasons). Brand audiences, cases and the 95% / 3-point thresholds are simulated or assumed, not real JioHotstar data.

## CI (GitHub Actions)
```
on: pull_request
jobs: { gate: { runs-on: ubuntu-latest, steps: [ {uses: actions/checkout@v4}, {run: python3 evaluate.py prompts/candidate.txt} ] } }
```
