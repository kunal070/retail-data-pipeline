"""
Unit 9: Master Orchestration
Runs the full pipeline: Ingest → Transform → AI Enrich → Refresh → Test

Run: python orchestrate.py
(from the retail-data-pipeline root folder)
"""

import os
import sys
import time
import subprocess
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_GEN_DIR = os.path.join(PROJECT_ROOT, "data-generator")
DBT_DIR = os.path.join(PROJECT_ROOT, "dbt_retail")
AI_DIR = os.path.join(PROJECT_ROOT, "ai-enrichment")


def run_step(name, command, cwd):
    print(f"\n{'━' * 60}")
    print(f"  STAGE: {name}")
    print(f"{'━' * 60}")
    start = time.time()
    result = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True)
    duration = int(time.time() - start)

    if result.returncode == 0:
        print(f"  ✅ {name} — {duration}s")
        for line in result.stdout.strip().split("\n")[-3:]:
            print(f"    {line}")
        return True
    else:
        print(f"  ❌ {name} FAILED — {duration}s")
        print(f"    {result.stderr[-300:]}")
        return False


def main():
    print("=" * 60)
    print("  RETAIL DATA PIPELINE — FULL RUN")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    start = time.time()
    stages = {}

    stages["Ingest"] = run_step("Ingest API → Snowflake", "python ingest.py", DATA_GEN_DIR)
    if not stages["Ingest"]:
        print("\n🛑 Pipeline stopped: ingestion failed"); return

    stages["dbt Run"] = run_step("dbt run (all models)", "dbt run", DBT_DIR)
    if not stages["dbt Run"]:
        print("\n🛑 Pipeline stopped: dbt failed"); return

    stages["AI Enrich"] = run_step("AI classify returns", "python classify_returns.py", AI_DIR)

    stages["Refresh"] = run_step("Refresh enriched mart", "dbt run --select fact_returns_classified", DBT_DIR)

    stages["dbt Test"] = run_step("dbt test (all)", "dbt test", DBT_DIR)

    total = int(time.time() - start)
    print(f"\n{'═' * 60}")
    print(f"  PIPELINE SUMMARY")
    for name, ok in stages.items():
        print(f"  {'✅' if ok else '❌'} {name}")
    print(f"  Total: {total//60}m {total%60}s")
    print(f"  {'✅ ALL PASSED' if all(stages.values()) else '⚠️ SOME FAILURES'}")
    print(f"{'═' * 60}")


if __name__ == "__main__":
    main()
