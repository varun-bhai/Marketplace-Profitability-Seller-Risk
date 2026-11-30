"""Rebuild the marketplace analysis, local reports and verification evidence."""
from __future__ import annotations

import argparse
import os
from pathlib import Path

ROOT=Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR",str(ROOT/".work/matplotlib"))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regenerate",action="store_true",help="Regenerate seeded synthetic source CSVs")
    parser.add_argument("--notebook",action="store_true",help="Also rebuild and execute the analytical notebook")
    args=parser.parse_args()
    os.chdir(ROOT)
    (ROOT/".work").mkdir(exist_ok=True)
    from src.pipeline.run_full_pipeline import build_parser,build_pipeline_steps,_run
    raw_required=("buyers","sellers","products","orders","order_items","payments","refunds","disputes","logistics_events")
    reuse=not args.regenerate and all((ROOT/"data/raw"/f"{name}.csv").is_file() for name in raw_required)
    for step in build_pipeline_steps(build_parser().parse_args([])):
        if reuse and step.name=="generate synthetic data":
            print("[project] Using the bundled synthetic source snapshot",flush=True)
            continue
        print(f"[project] {step.name}",flush=True)
        _run(step.name,step.command)
    from scripts.verify_project import verify_project
    verify_project()
    if args.notebook:
        from scripts.make_notebook import make_notebook
        make_notebook()
    print("Ready: outputs/dashboard/executive-marketplace-command-center.html")
    print("PDF: outputs/reports/marketplace-command-center-report.pdf")


if __name__=="__main__":
    main()
