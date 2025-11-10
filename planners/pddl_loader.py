from dataclasses import dataclass
from itertools import product
from pathlib import Path
from typing import Dict, Iterable, List, Set, Tuple, Callable
from pddlpy import DomainProblem

# Representações internas simples
@dataclass(frozen=True)
class Literal:
    pred: str
    args: Tuple[str, ...]

@dataclass
class ActionSchema:
    name: str
    params: Tuple[str, ...]               # ex.: ('?x','?y')
    pre_pos: Set[Literal]
    pre_neg: Set[Literal]
    eff_add: Set[Literal]
    eff_del: Set[Literal]

def _to_tuple(seq) -> Tuple[str, ...]:
    if isinstance(seq, (list, tuple)):
        return tuple(seq)
    return (seq,)

def _norm_atom(atom) -> Tuple[str, Tuple[str, ...]]:
    """
    Converte atom vindo do pddlpy em ('pred', ('a','b',...)).
    atom pode ser ['at','a','b'] ou objeto com .predicate/.args
    """
    if isinstance(atom, (list, tuple)):
        pred = str(atom[0])
        args = tuple(str(x) for x in atom[1:])
        return pred, args
    # objetos mais ricos
    pred_attr = getattr(atom, 'predicate', None) or getattr(atom, 'name', None)
    args_attr = getattr(atom, 'args', None) or getattr(atom, 'arguments', None)
    if isinstance(pred_attr, (list, tuple)):
        pred = str(pred_attr[0])
        args = tuple(str(x) for x in pred_attr[1:])
        return pred, args
    if pred_attr is None:
        pred = str(atom)
    else:
        pred = str(pred_attr)
    if args_attr is None:
        args = ()
    else:
        try:
            args = tuple(str(x) for x in args_attr)
        except TypeError:
            args = (str(args_attr),)
    return pred, args

def _lit(atom) -> Literal:
    p, a = _norm_atom(atom)
    return Literal(p, a)

def _flatten_goal(g) -> Iterable:
    """
    pddlpy pode retornar coisas como:
      [{'and': [[pred,a,b], ['not',[p,a]]]}]  ou apenas listas simples.
    Tentamos extrair todos os átomos positivos.
    """
    if isinstance(g, dict):
        if 'and' in g:
            for it in g['and']:
                yield from _flatten_goal(it)
        elif 'not' in g:
            # meta negativa ignorada no heurístico simples; pode-se modelar em pre_neg
            pass
    elif isinstance(g, (list, tuple)):
        if len(g) > 0 and g[0] == 'and':
            for it in g[1:]:
                yield from _flatten_goal(it)
        elif len(g) > 0 and g[0] == 'not':
            pass
        else:
            yield g
    else:
        yield g

def load_dp(domain_path: Path, problem_path: Path):
    dp = DomainProblem(str(domain_path), str(problem_path))

    # Objetos: se a API não expuser, inferimos do init/goal
    objects: Set[str] = set()
    try:
        # versões que expõem iteráveis
        for o in getattr(dp, 'objects', lambda: [])():
            # alguns retornam ('obj','type') outros 'obj' puro
            if isinstance(o, (list, tuple)) and len(o) >= 1:
                objects.add(str(o[0]))
            else:
                objects.add(str(o))
    except Exception:
        pass

    # Estado inicial
    init_atoms = getattr(dp, 'initialstate', lambda: [])()
    init: Set[Literal] = set()
    for a in init_atoms:
        lit = _lit(a)
        init.add(lit)
        objects.update(lit.args)

    # Metas
    raw_goal = getattr(dp, 'goals', lambda: [])()
    goal_set: Set[Literal] = set()
    # algumas versões retornam lista plana; outras, dicionários aninhados
    items = list(_flatten_goal(raw_goal)) if raw_goal else []
    if not items and isinstance(raw_goal, (list, tuple)):
        items = list(raw_goal)
    for g in items:
        goal_set.add(_lit(g))

    # Ações (schemas)
    schemas: List[ActionSchema] = []
    for op in getattr(dp, 'operators', lambda: [])():
        # nome
        name = getattr(op, 'name', None) or getattr(op, 'operator', None) or str(op)
        # parâmetros (somente nomes, ex.: ?x ?y)
        params = tuple(str(p) for p in getattr(op, 'parameters', lambda: [])())
        # precondições/effects podem vir em formatos variados
        pre_pos = set()
        pre_neg = set()
        eff_add = set()
        eff_del = set()

        pre = getattr(op, 'precondition_pos', None) or getattr(op, 'precondition', None)
        if pre:
            try:
                for a in pre():
                    pre_pos.add(_lit(a))
            except TypeError:
                # pode já ser iterável
                for a in pre:
                    pre_pos.add(_lit(a))

        pre_not = getattr(op, 'precondition_neg', None)
        if pre_not:
            try:
                for a in pre_not():
                    pre_neg.add(_lit(a))
            except TypeError:
                for a in pre_not:
                    pre_neg.add(_lit(a))

        add = getattr(op, 'effect_add', None) or getattr(op, 'effects', None)
        if add:
            try:
                for a in add():
                    eff_add.add(_lit(a))
            except TypeError:
                for a in add:
                    eff_add.add(_lit(a))

        dele = getattr(op, 'effect_del', None)
        if dele:
            try:
                for a in dele():
                    eff_del.add(_lit(a))
            except TypeError:
                for a in dele:
                    eff_del.add(_lit(a))

        schemas.append(ActionSchema(str(name), params, pre_pos, pre_neg, eff_add, eff_del))

    # grounder: combinações toscas usando os objetos inferidos
    def ground_actions() -> List[Tuple[str, Set[Literal], Set[Literal], Set[Literal], Set[Literal]]]:
        all_objs = sorted(objects)
        grounded = []
        for sc in schemas:
            if not sc.params:
                grounded.append((sc.name, sc.pre_pos, sc.pre_neg, sc.eff_add, sc.eff_del))
                continue
            # Build a robust parameter index ignoring leading '?' and any trailing typing text
            def _norm_var(s: str) -> str:
                # take first whitespace-separated token and strip leading '?'
                return s.split()[0].lstrip('?')

            param_names = tuple(_norm_var(str(p)) for p in sc.params)
            pos_by_name: Dict[str, int] = {name: i for i, name in enumerate(param_names)}

            for combo in product(all_objs, repeat=len(sc.params)):
                def sub(l: Literal) -> Literal:
                    new_args = []
                    for a in l.args:
                        key = _norm_var(str(a))
                        if key in pos_by_name:
                            new_args.append(combo[pos_by_name[key]])
                        else:
                            new_args.append(a)
                    return Literal(l.pred, tuple(new_args))
                action_name = f"{sc.name}({','.join(combo)})"
                grounded.append((
                    action_name,
                    set(sub(x) for x in sc.pre_pos),
                    set(sub(x) for x in sc.pre_neg),
                    set(sub(x) for x in sc.eff_add),
                    set(sub(x) for x in sc.eff_del),
                ))
        return grounded

    return objects, init, goal_set, ground_actions

def load_dp2(domain_path: Path, problem_path: Path):
    dp = DomainProblem(str(domain_path), str(problem_path))

    objects: Set[str] = set()
    try:
        for o in dp.worldobjects():
            objects.add(str(o))
    except Exception:
        pass

    init: Set[Literal] = set(_lit(a) for a in dp.initialstate())
    for lit in init:
        objects.update(lit.args)

    raw_goal = dp.goals()
    goal_set: Set[Literal] = set(_lit(g) for g in raw_goal) if raw_goal else set()

    def ground_actions() -> List[Tuple[str, Set[Literal], Set[Literal], Set[Literal], Set[Literal]]]:
        grounded: List[Tuple[str, Set[Literal], Set[Literal], Set[Literal], Set[Literal]]] = []
        for op_name in dp.operators():
            # Use parameter order from domain schema if available
            try:
                schema = dp.domain.operators[op_name]
                param_order = list(getattr(schema, 'variable_list', {}).keys())
            except Exception:
                param_order = []
            for gop in dp.ground_operator(op_name):
                pre_pos = set(_lit(a) for a in getattr(gop, 'precondition_pos', set()))
                pre_neg = set(_lit(a) for a in getattr(gop, 'precondition_neg', set()))
                eff_add = set(_lit(a) for a in getattr(gop, 'effect_pos', set()))
                eff_del = set(_lit(a) for a in getattr(gop, 'effect_neg', set()))
                var_map = getattr(gop, 'variable_list', {})
                name = str(op_name)
                if isinstance(var_map, dict) and var_map:
                    try:
                        if param_order:
                            ordered_vals = [var_map.get(k) for k in param_order]
                        else:
                            ordered_vals = list(var_map.values())
                        name = f"{op_name}({','.join(str(v) for v in ordered_vals)})"
                    except Exception:
                        pass
                grounded.append((name, pre_pos, pre_neg, eff_add, eff_del))
        return grounded

    return objects, init, goal_set, ground_actions
