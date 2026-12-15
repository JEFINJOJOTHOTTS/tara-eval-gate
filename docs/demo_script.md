# 2-minute recording script
0:00 Context: Tara RF planner rules from the Nov 18 session (cap 4, 50 lakh, 90 days, genre reasons). A prompt edit can silently break them.
0:20 `python3 evaluate.py prompts/baseline.txt` -> 100%, PASSED (baseline).
0:35 `python3 evaluate.py prompts/tone_tweak_safe.txt` -> PASSED (harmless change is not blocked).
0:50 `python3 evaluate.py prompts/regression_no_cap.txt` -> 87.5%, BLOCKED, two cap cases listed.
1:10 `python3 evaluate.py prompts/broken.txt` -> 0%, BLOCKED (deliberately broken prompt).
1:30 `python3 tests/test_gate.py` -> 4 tests OK. Show cases.json briefly.
1:45 Close: runs in CI before deploy; with an API key the same cases test a real model; Scenarios A and C are designed.
