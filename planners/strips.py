from pathlib import Path
from planners.pddl_loader import load_dp2 as load_dp
from planners.core_strips import search

def run(domain_path: Path, problem_path: Path):
    _, init, goals, ground_actions_fn = load_dp(domain_path, problem_path)
    plan = search(init, goals, ground_actions_fn)
    if not plan:
        print("[STRIPS] Nenhum plano encontrado.")
        return
    print("\n[STRIPS] PLANO ENCONTRADO:")
    for i, step in enumerate(plan, 1):
        print(f"{i:02d}. {step}")
    out = Path("outputs") / f"plan_{problem_path.stem}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    header = [
        "planner: STRIPS",
        f"cost: {len(plan)}",
        "",
    ]
    out.write_text("\n".join(header + plan), encoding="utf-8")
    print(f"\nPlano salvo em: {out.resolve()}")
