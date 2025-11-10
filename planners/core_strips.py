from typing import List, Set, Tuple, Dict
from dataclasses import dataclass
from heapq import heappush, heappop

@dataclass(frozen=True)
class Literal:
    pred: str
    args: Tuple[str, ...]

Action = Tuple[str, Set[Literal], Set[Literal], Set[Literal], Set[Literal]]  # name, pre+, pre-, add, del

def applicable(act: Action, state: Set[Literal]) -> bool:
    _, pre_pos, pre_neg, _, _ = act
    return pre_pos.issubset(state) and state.isdisjoint(pre_neg)

def apply(act: Action, state: Set[Literal]) -> Set[Literal]:
    name, _, _, add, dele = act
    new_state = set(state)
    new_state.difference_update(dele)
    new_state.update(add)
    return frozenset(new_state)  # imutável p/ visited

def heuristic(state: Set[Literal], goals: Set[Literal]) -> int:
    # nº de metas ainda não satisfeitas
    return len(goals - state)

def astar(initial: Set[Literal], goals: Set[Literal], grounded_actions: List[Action]) -> List[str]:
    start = frozenset(initial)
    pq: List[Tuple[int, int, Set[Literal], List[str]]] = []
    heappush(pq, (heuristic(start, goals), 0, start, []))
    visited: Dict[Set[Literal], int] = {start: 0}
    stepid = 0

    while pq:
        h, g, state, plan = heappop(pq)
        if goals.issubset(state):
            return plan
        for act in grounded_actions:
            if not applicable(act, state): 
                continue
            ns = apply(act, state)
            ng = g + 1
            if ns not in visited or ng < visited[ns]:
                visited[ns] = ng
                name = act[0]
                heappush(pq, (ng + heuristic(ns, goals), ng, ns, plan + [name]))
                stepid += 1
    return []

def search(initial: Set[Literal], goals: Set[Literal], ground_actions_fn):
    grounded = ground_actions_fn()
    plan = astar(initial, goals, grounded)
    return plan
