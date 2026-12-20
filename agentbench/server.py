"""FastAPI public demo: bounded, stateless and synthetic."""
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from agentbench.engine import ROOT, DATA, CASES, Evaluation, evaluate, run_all

def create_app():
    app = FastAPI(title="AgentBench Studio API",version="1.0.0",description="Offline synthetic agent trajectory replay and evaluation.")
    @app.middleware("http")
    async def limit_body(request, call_next):
        if request.method == "POST":
            body = await request.body()
            if len(body) > 65536:
                return JSONResponse({"detail":"Request exceeds 64 KiB."},status_code=413)
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response
    @app.get("/api/health")
    def health(): return {"status":"ok","mode":"offline-synthetic","version":"1.0.0"}
    @app.get("/api/benchmarks")
    def benchmarks(): return DATA
    @app.get("/api/results")
    def results(): return run_all()
    @app.get("/api/cases/{case_id}")
    def case(case_id: str):
        if case_id not in CASES: raise HTTPException(404,"Unknown case")
        return evaluate(case_id)
    @app.post("/api/evaluate")
    def custom(req: Evaluation):
        if req.case_id not in CASES: raise HTTPException(404,"Unknown case")
        return evaluate(req.case_id,req.steps)
    app.mount("/assets",StaticFiles(directory=ROOT/"web"),name="assets")
    @app.get("/",include_in_schema=False)
    def index(): return FileResponse(ROOT/"web/index.html")
    return app

app = create_app()
