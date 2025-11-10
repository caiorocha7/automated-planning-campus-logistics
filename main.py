import argparse
from pathlib import Path

from planners.strips import run as run_strips
from planners.graphplan import run as run_graphplan
from planners.sat import run as run_sat

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('planner', choices=['strips', 'graphplan', 'sat'])
    parser.add_argument('domain')
    parser.add_argument('problem')
    args = parser.parse_args()

    dom = Path(args.domain)
    prob = Path(args.problem)

    if not dom.exists():
        print(f"Domain não encontrado: {args.domain}")
        return
    if not prob.exists():
        print(f"Problem não encontrado: {args.problem}")
        return

    if args.planner == 'strips':
        run_strips(dom, prob)
    elif args.planner == 'graphplan':
        run_graphplan(dom, prob)
    else:
        run_sat(dom, prob)

if __name__ == '__main__':
    main()
