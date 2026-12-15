import os, sys, unittest
os.chdir(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.getcwd()); os.environ.pop("ANTHROPIC_API_KEY", None)
import evaluate
class T(unittest.TestCase):
    def test_baseline_passes(self): self.assertEqual(evaluate.gate("prompts/baseline.txt"), 0)
    def test_harmless_tweak_passes(self): self.assertEqual(evaluate.gate("prompts/tone_tweak_safe.txt"), 0)
    def test_broken_prompt_blocked(self): self.assertEqual(evaluate.gate("prompts/broken.txt"), 1)
    def test_single_rule_regression_blocked(self): self.assertEqual(evaluate.gate("prompts/regression_no_cap.txt"), 1)
if __name__ == "__main__": unittest.main()
