import argparse
from pathlib import Path

def parse_args():
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument('domain')
    p.add_argument('problem')
    ns = p.parse_args()
    # Retornamos Path prontos
    return Path(ns.domain), Path(ns.problem)
