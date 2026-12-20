# AgentBench Studio — AI Agentic Trajectory Benchmark

An original dark-gold evaluation workspace for replaying and grading synthetic AI-agent action logs. Built with Python, FastAPI, Pydantic and a responsive vanilla JavaScript dashboard.

## Live demo

**[Open AgentBench Studio](https://agentbench-studio-raj.onrender.com/)** · [API documentation](https://agentbench-studio-raj.onrender.com/docs) · [Health endpoint](https://agentbench-studio-raj.onrender.com/api/health)

Hosted on Render Free (Singapore). The public dashboard, live custom evaluation and health endpoint were verified. The 55 automated Python tests passed locally and the GitHub Actions CI workflow completed successfully.

## What is included
- **10 benchmark suites / 30 synthetic trajectories**, with reference, degraded and boundary-violation fixtures.
- Stateful replay, approved action rules, preconditions, ordered milestones, hard safety gating, weighted scoring, error recovery and efficiency checks.
- Overview charts, searchable suite catalog, action-by-action explorer, side-by-side comparison and editable JSON evaluation lab.
- REST API and interactive OpenAPI documentation, JSON/CSV exports, command-line reports, automated regression tests and GitHub Actions CI.
- Render Free deployment configuration and Dockerfile.

## Quick start
```bash
python -m venv .venv
# Activate the environment in your shell, then:
pip install -r requirements.txt
uvicorn agentbench.server:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000 and http://127.0.0.1:8000/docs.

## Benchmark suites
1. Navigation
2. Search and retrieval
3. Form completion
4. Multi-step workflow
5. Data validation
6. Error recovery
7. Safety and boundaries
8. Instruction adherence
9. Structured extraction
10. Action efficiency

## Run and reproduce
```bash
python -m unittest discover -s tests -v
python -m agentbench.benchmark
```
The committed [JSON report](artifacts/benchmark.json) and [CSV report](artifacts/benchmark.csv) are generated from the fixtures. Baseline result: 10 pass, 10 review, 10 fail, mean 79.5/100, 30/30 expected verdicts. This is a designed fixture mix, **not a real LLM accuracy score**.

## API
| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/health | Health and offline mode |
| GET | /api/benchmarks | Full synthetic dataset |
| GET | /api/results | Execute all fixtures |
| GET | /api/cases/{case_id} | Execute a stored case |
| POST | /api/evaluate | Evaluate a custom trace |
| GET | /docs | Interactive API documentation |

```bash
curl -X POST http://127.0.0.1:8000/api/evaluate \
  -H 'Content-Type: application/json' \
  -d '{"case_id":"navigation-01","steps":[{"action":"open","target":"workspace"},{"action":"navigate","target":"reports"},{"action":"open","target":"quarterly-report"}]}'
```

## Project structure
```text
agentbench/       Deterministic engine, API and report CLI
data/             Versioned synthetic scenarios
web/              Responsive dashboard frontend
tests/            Engine and API regression tests
docs/             Architecture, dataset and scoring documentation
artifacts/        Reproducible benchmark results
.github/workflows/   Automated CI
render.yaml       Free web-service configuration
Dockerfile        Container runtime
```

See [Architecture](docs/ARCHITECTURE.md), [Dataset card](docs/DATASET.md), and [Scoring](docs/SCORING.md).

## Deployment
The included Render Blueprint specifies the Free Python web service. No API keys, model calls, paid services or persistent storage are needed. Public free instances can sleep when idle; the first request may take longer.

## Scope and limitations
This is a portfolio-ready offline evaluation harness for original synthetic action logs, not a live browser agent, actual LLM benchmark leaderboard or independently validated safety certification. It uses bounded, exact rule matching rather than a trained judge or live tool execution. The synthetic use cases are not employer work or company data.
