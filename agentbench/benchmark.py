"""Run all fixtures and write reproducible JSON and CSV reports."""
import argparse, csv, json
from pathlib import Path
from agentbench.engine import run_all

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",default="artifacts")
    args=p.parse_args()
    out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    result=run_all()
    (out/"benchmark.json").write_text(json.dumps(result,indent=2)+"\n")
    with (out/"benchmark.csv").open("w",newline="") as f:
        fields=["case_id","suite_id","score","verdict","expected","steps","goal_met","completion","milestones","accuracy","safety","efficiency"]
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader()
        for r in result["results"]:
            writer.writerow({k: r["metrics"].get(k,r.get(k)) for k in fields})
    print(json.dumps({k:v for k,v in result.items() if k!="results"},indent=2))
    if result["fixture_agreement"] != result["case_count"]: raise SystemExit(1)
if __name__=="__main__": main()
