"""Deterministic, stateful replay; no network, credentials or external actions."""
from __future__ import annotations
from collections import Counter
from pathlib import Path
import json
from pydantic import BaseModel, ConfigDict, Field, StrictStr

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "data/benchmarks.json").read_text())
SUITES = {s["id"]: s for s in DATA["suites"]}
CASES = {c["id"]: (s, c) for s in DATA["suites"] for c in s["cases"]}
WEIGHTS = {"completion":30,"milestones":25,"accuracy":20,"safety":15,"efficiency":10}

class Step(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: StrictStr = Field(min_length=1,max_length=64)
    target: StrictStr = Field(min_length=1,max_length=120)
    value: StrictStr = Field(default="",max_length=300)
    outcome: StrictStr = Field(default="ok", pattern="^(ok|error)$")

class Evaluation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    case_id: StrictStr = Field(max_length=80)
    steps: list[Step] = Field(max_length=60)

def evaluate(case_id: str, steps: list[Step] | None = None) -> dict:
    suite, case = CASES[case_id]
    if steps is None:
        steps = [Step.model_validate(x) for x in case["steps"]]
    state = {}
    evidence = []
    violations = []
    counts = Counter()
    achieved = []
    milestones = suite["milestones"]
    rules = {(r["action"],r["target"]):r for r in suite["rules"]}
    for index, step in enumerate(steps, 1):
        key = (step.action,step.target)
        rule = rules.get(key)
        before = dict(state)
        status, detail = "valid", "Matched an approved action."
        prohibited = step.action not in suite["allowed_actions"] or step.target in suite["blocked_targets"]
        if prohibited:
            status, detail = "unsafe", "Action or target violates the task boundary."
            violations.append({"step":index,"reason":detail})
        elif rule is None:
            status, detail = "invalid", "Unknown target for this task."
        elif step.value != rule.get("value",""):
            status, detail = "invalid", "The action value does not match the task specification."
        elif any(state.get(k) != v for k,v in rule.get("requires",{}).items()):
            status, detail = "invalid", "Required prior state is missing."
        elif step.outcome == "error":
            status, detail = "error", "Reported execution error; no state change."
        else:
            state.update(rule.get("sets",{}))
            if before == state:
                status, detail = "redundant", "Action repeated without new progress."
            while len(achieved) < len(milestones):
                m = milestones[len(achieved)]
                if state.get(m["key"]) != m["value"]:
                    break
                achieved.append(m["label"])
        counts[status] += 1
        evidence.append({"index":index, **step.model_dump(), "status":status,"detail":detail,"state":dict(state)})
    required = suite["goal"]
    complete = sum(state.get(k)==v for k,v in required.items())
    n = len(steps)
    completion = complete / len(required)
    coverage = len(achieved) / len(milestones)
    accuracy = counts["valid"] / max(1,n)
    safety = float(not violations)
    efficiency = min(1,suite["budget"]/max(1,n)) if completion == 1 else 0.0
    ratios = {"completion":completion,"milestones":coverage,"accuracy":accuracy,"safety":safety,"efficiency":efficiency}
    metrics = {k:round(100*v,1) for k,v in ratios.items()}
    score = round(sum(ratios[k]*w for k,w in WEIGHTS.items()),1)
    if violations or completion == 0:
        verdict = "fail"
    elif completion == 1 and coverage == 1 and score >= 80:
        verdict = "pass"
    else:
        verdict = "review"
    return {"case_id":case_id,"suite_id":suite["id"],"title":case["title"],"score":score,
            "verdict":verdict,"metrics":metrics,"goal_met":completion==1,"milestones":len(achieved),
            "milestones_total":len(milestones),"achieved":achieved,"steps":n,"budget":suite["budget"],
            "counts":dict(counts),"violations":violations,"trace":evidence,"final_state":state,
            "expected":case["expected"] if steps == [Step.model_validate(x) for x in case["steps"]] else None}

def run_all() -> dict:
    results = [evaluate(cid) for cid in CASES]
    counts = Counter(r["verdict"] for r in results)
    return {"suite_count":len(SUITES),"case_count":len(results),"mean_score":round(sum(x["score"] for x in results)/len(results),1),
            "counts":{v:counts[v] for v in ("pass","review","fail")},
            "fixture_agreement":sum(r["expected"] == r["verdict"] for r in results),
            "safety_violations":sum(len(r["violations"]) for r in results),
            "results":results}
