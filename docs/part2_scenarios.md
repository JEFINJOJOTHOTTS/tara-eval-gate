# Part 2: Three scenarios on three customers
(S) = from the provided Pulse sessions or screenshot. (A) = my assumption or inference. [add] = attach real logs, tickets or commits. **No real incident of any of the three is documented in the sessions.**

## Pairing and why
| Scenario | Customer | Why |
|---|---|---|
| A. Silent data failure | HUL | Adfluence and Gallery5 data is uploaded manually by CSV (S). Sangam home cards read 25 and 28 days old (screenshot), a symptom worth investigating, not proof of a failed load. |
| **B. Bad output after a change** | **JioHotstar** | Tara has firm, testable rules: frequency cap 4, 50 lakh minimum, 90 days, SOV platform-wide, genres from brand audiences with reasons (S). Output is structured, so checks are objective. **Built.** |
| C. Integration access lost | Unilever Indonesia | Activation pushes to TikTok and DV360, Google Ads is next, and Sketch Pro has no staging (S). |

## B. Bad output after a change: JioHotstar (built: this repo)
1. **Detection.** Before any prompt or model change deploys, run 16 cases checking rules, facts and format; block if the pass rate is under 95% or 3+ points below baseline. In production also sample live plans against the same checks.
2. **Root cause.** The mechanism: a prompt edit or model swap drops or weakens a rule the output depends on. Demonstrated here by `regression_no_cap.txt` (cap removed, 87.5%) and `broken.txt` (rules and JSON instruction removed, 0%). The known RF API issue (identical frequency 2+ to 5+) is an upstream value problem (S), not a prompt change; add a case for it once expected values are defined. [add: real change request or commit]
3. **Impact and fix.** Advertisers could get plans above the frequency cap or with budgets silently raised, and the plan would look normal. Fix: gate every change in CI, add each production miss as a new case, enforce hard rules in code validators rather than relying on the prompt alone. Prevent: version prompts, keep the baseline, review thresholds.

## A. Silent data failure: HUL (designed)
1. **Detection.** Per-source check of load age, data age and row count vs recent loads, alerting before users notice (a version of this was built earlier: `sangam-data-monitor`).
2. **Root cause (A).** Manual CSV uploads (S) have no automated job or success check. This is an inference; confirm in HUL's load logs. HUL-side failures such as revoked service accounts and expired tokens are also noted (S).
3. **Impact and fix.** Outdated trend or creator data could reach planning (A). Fix: monitor, "last updated" on every card, a named owner per file.

## C. Integration access lost: Unilever Indonesia (designed)
1. **Detection.** Daily read-only call per brand and platform (TikTok, DV360, Signal, Meta); warn before token expiry; alert on 401/403.
2. **Root cause (A).** Expired or revoked tokens, or changed ad-account permissions, found only when activation fails.
3. **Impact and fix.** Plans cannot be published mid-campaign and WPP falls back to manual steps. Runbook: identify brand and platform, re-authorise with the brand admin, re-run the validated plan, never push test data to Sketch Pro, confirm via the media analyst, log in the ticket.
