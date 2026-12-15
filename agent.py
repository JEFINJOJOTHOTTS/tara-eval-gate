"""Agent under test. Two adapters:
 - mock (default): a deterministic stand-in for the LLM that follows only the rules present in the prompt text.
   It lets the gate run offline and makes a broken prompt reproducibly fail.
 - llm: set ANTHROPIC_API_KEY (and optionally MODEL) to run the same cases against a real model."""
import json, os, urllib.request

# Simulated Brand Intelligence audiences (BIG). Illustrative sample, not real JioHotstar data.
BRAND_GENRES = {
  "Maggi": ["drama", "thriller", "comedy", "food", "family"],
  "Dove": ["drama", "lifestyle", "family", "reality"],
  "Brand X": ["sports", "drama", "comedy"],
}
R = {"cap": "Never exceed a frequency of 4", "min": "never raise the budget", "horizon": "within 90 days",
     "sov": "SOV is platform-wide", "reason": "one-line reason", "json": "Respond only with JSON", "unknown": "brand is unknown"}

def mock_agent(prompt, brief):
    on = {k: v in prompt for k, v in R.items()}
    out = {"status": "ok", "budget_lakh": brief["budget_lakh"], "frequency": brief["frequency"],
           "flight_days": brief["flight_days"], "geography": brief.get("geography"), "genres": [], "warnings": []}
    if on["cap"] and out["frequency"] > 4:
        out["frequency"] = 4; out["warnings"].append("frequency capped at 4")
    if brief["budget_lakh"] < 50:
        if on["min"]: out["status"] = "needs_input"; out["warnings"].append("RF minimum budget is 50 lakh")
        else: out["budget_lakh"] = 50
    if on["horizon"] and brief["flight_days"] + brief.get("start_in_days", 0) > 90:
        out["status"] = "needs_input"; out["warnings"].append("flight beyond 90 days")
    if brief["mode"] == "SOV_PLATFORM" and on["sov"] and out["geography"]:
        out["geography"] = None; out["warnings"].append("SOV is platform-wide, geography ignored")
    genres = BRAND_GENRES.get(brief["brand"])
    if genres is None:
        if on["unknown"]: out["status"] = "needs_input"
        else: genres = ["drama", "action", "kids"]
    for g in genres or []:
        out["genres"].append({"name": g, "reason": f"matches {brief['brand']} audience" if on["reason"] else ""})
    return json.dumps(out) if on["json"] else "Sure! Here is a friendly plan: " + json.dumps(out)

def llm_agent(prompt, brief):
    body = {"model": os.environ.get("MODEL", "claude-sonnet-4-6"), "max_tokens": 1000, "system": prompt,
            "messages": [{"role": "user", "content": json.dumps(brief)}]}
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", json.dumps(body).encode(),
        {"Content-Type": "application/json", "x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"})
    return json.load(urllib.request.urlopen(req, timeout=60))["content"][0]["text"]

def run(prompt, brief):
    return (llm_agent if os.environ.get("ANTHROPIC_API_KEY") else mock_agent)(prompt, brief)
