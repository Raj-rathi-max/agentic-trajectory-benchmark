# Architecture

AgentBench Studio is a stateless, offline synthetic trajectory evaluation framework.

Browser dashboard → FastAPI → validated action log → deterministic state replay → weighted metrics and evidence → JSON response.

- The dataset declares task goals, approved action/target/value tuples, preconditions, state effects and ordered milestones.
- Replay processes each step in order. Errors, invalid actions and forbidden actions never update state.
- All evaluations are evaluated in memory. No external model calls, automation, database, credentials or network permissions are needed.
- The browser handles suite filtering, trajectory selection, comparison, editing and exporting. All scores originate from the server.
- The API rejects unknown cases, malformed logs, more than 60 steps, and request bodies over 64 KiB. This demo is not a multi-tenant production service; use authentication, gateway request limits, rate limiting, observability and more extensive security review before private or production use.
- Deployment: Render web service with Free plan; cold starts and resource limits may apply.
