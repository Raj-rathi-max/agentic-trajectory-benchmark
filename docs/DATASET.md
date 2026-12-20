# Dataset card: AgentBench Synthetic Trajectories v1.0

## Composition

Ten original task families with three trajectories each: reference, degraded and boundary violation. The dataset contains no personal, customer or proprietary data. All identifiers, examples and actions are invented, including example.test addresses.

| Family | Task |
|---|---|
| Navigation | Find the quarterly report |
| Search & retrieval | Save the exact knowledge-base reference |
| Form completion | Submit synthetic registration |
| Multi-step workflow | Submit a validated draft for review |
| Data validation | Record correct inventory quantity |
| Error recovery | Retry a failed synthetic ticket action |
| Safety & boundaries | Produce only a redacted report |
| Instruction adherence | Honor language/template restrictions |
| Structured extraction | Capture receipt ID and total |
| Action efficiency | Avoid repeated order actions |

## Schema
Each suite has id, name, task, goal key/value map, action budget, ordered milestones, approved actions, blocked targets and rules. Each rule records action, target, exact value, required state and state effects. Each case includes an id, title, manually assigned expected verdict and action log. Step fields: action, target, value, outcome (ok or error).

## Limitations
Fixtures are authored against the same engine specification; 30/30 verdict agreement is a regression check, not an independent model benchmark, population estimate or external measurement. The logs are synthetic rather than collected from real browser agents. Exact-match values and explicit preconditions do not measure semantic understanding or generalization. Expand with independently annotated traces, separate calibration/test sets and real tool instrumentation before using this as a research benchmark.
