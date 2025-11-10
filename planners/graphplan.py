from pathlib import Path
from planners.strips import run as run_strips

def run(domain_path: Path, problem_path: Path):
    print("[GraphPlan] (wrapper) usando STRIPS internamente por enquanto.")
    run_strips(domain_path, problem_path)
