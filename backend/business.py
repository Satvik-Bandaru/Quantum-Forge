"""Bounded classical operations-research demos with certified optima and gaps.

Every problem is minimized on the local CPU. HiGHS (through SciPy), OR-Tools
CP-SAT, dynamic programming or exhaustive search certifies the optimum when the
instance is inside the declared bounds. Simulated annealing and a named greedy
rule are heuristics: their optimality gaps are measured against that certificate
and are never replaced by the optimal solution. Nothing here is a quantum
processor, a ChainMind database, or financial advice.
"""
import importlib.metadata
import math
import time
from typing import Literal

import numpy as np
from ortools.sat.python import cp_model
from pydantic import Field, model_validator
from scipy.optimize import Bounds, LinearConstraint, linprog, milp

from .models import StrictModel

PROBLEMS = (
    'cost', 'supply', 'inventory', 'transportation', 'warehouse',
    'production', 'allocation', 'finance', 'network', 'routing',
)
SCHEMA_VERSION = 'business.v1'
QUBO_VARIABLE_CAP = 12
_INF = 10**15


def _int(value, lo, hi, name):
    if type(value) is not int or isinstance(value, bool) or not lo <= value <= hi:
        raise ValueError(f'{name} must be an integer from {lo} to {hi}.')
    return value


def _int_list(values, nmin, nmax, lo, hi, name):
    if not isinstance(values, list) or not nmin <= len(values) <= nmax:
        raise ValueError(f'{name} must be a list of length {nmin} to {nmax}.')
    return [_int(value, lo, hi, name) for value in values]


def _exact_fields(raw, fields):
    if not isinstance(raw, dict) or set(raw) != set(fields):
        raise ValueError(f'Instance must contain exactly these fields: {", ".join(fields)}.')


def _gap(cost, exact):
    absolute = float(cost) - float(exact)
    if absolute < -1e-6:
        raise RuntimeError('A heuristic undercut the certified optimum; the result was rejected.')
    if abs(absolute) <= 1e-6:
        absolute = 0.0
    return absolute, absolute / max(abs(float(exact)), 1.0)


def _row(algorithm, family, cost, exact, solution, runtime):
    absolute, relative = _gap(cost, exact)
    return {
        'algorithm': algorithm,
        'family': family,
        'runtime_s': float(runtime),
        'objective': int(cost) if float(cost).is_integer() else float(cost),
        'quality': None,
        'feasible': True,
        'solution': [int(value) for value in solution],
        'absolute_gap': absolute,
        'relative_gap': relative,
    }


def _timed(fn):
    started = time.perf_counter()
    value = fn()
    return value, time.perf_counter() - started


def _anneal(start, evaluate, neighbor, steps, seed):
    """Classical Metropolis annealing. Infeasible neighbors are rejected."""
    rng = np.random.default_rng(seed)
    current = list(start)
    current_cost = evaluate(current)
    if current_cost is None:
        raise RuntimeError('Simulated annealing was started from an infeasible state.')
    best, best_cost = list(current), current_cost
    t0 = max(1.0, abs(float(current_cost)))
    t1 = 0.01
    for step in range(steps):
        temperature = t0 * ((t1 / t0) ** (step / max(steps - 1, 1)))
        candidate = neighbor(list(current), rng)
        cost = evaluate(candidate)
        if cost is None:
            continue
        delta = cost - current_cost
        if delta <= 0 or rng.random() < math.exp(-delta / temperature):
            current, current_cost = list(candidate), cost
            if current_cost < best_cost:
                best, best_cost = list(current), current_cost
    return best, best_cost


def _cp_sat_optimal(build):
    model = cp_model.CpModel()
    context = build(model)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 5
    solver.parameters.num_search_workers = 1
    status = solver.solve(model)
    if status != cp_model.OPTIMAL:
        raise RuntimeError(f'OR-Tools CP-SAT did not certify optimality ({solver.status_name(status)}).')
    return context(solver), int(round(solver.objective_value))


def _highs_milp(cost, integrality, lower, upper, constraints):
    result = milp(
        np.asarray(cost, dtype=float),
        integrality=np.asarray(integrality, dtype=int),
        bounds=Bounds(np.asarray(lower, dtype=float), np.asarray(upper, dtype=float)),
        constraints=constraints,
        options={'time_limit': 5},
    )
    if not result.success:
        raise RuntimeError(f'HiGHS MILP did not return an optimum ({result.message}).')
    solution = []
    for value in result.x:
        rounded = int(round(float(value)))
        if abs(float(value) - rounded) > 1e-5:
            raise RuntimeError('HiGHS returned a non-integer value for an integer model.')
        solution.append(rounded)
    return solution, float(result.fun)


def _highs_lp(cost, lower, upper, equalities):
    bounds = list(zip(lower, upper))
    a_eq = np.asarray([row for row, _ in equalities], dtype=float) if equalities else None
    b_eq = np.asarray([rhs for _, rhs in equalities], dtype=float) if equalities else None
    result = linprog(np.asarray(cost, dtype=float), A_eq=a_eq, b_eq=b_eq, bounds=bounds, method='highs')
    if not result.success:
        raise RuntimeError(f'HiGHS LP did not return an optimum ({result.message}).')
    return [float(value) for value in result.x], float(result.fun)


def _require_close(left, right, label):
    if abs(float(left) - float(right)) > 1e-5:
        raise RuntimeError(f'{label} disagreed: {left} versus {right}.')


# --- instances -----------------------------------------------------------------

def normalize_instance(problem, raw):
    if problem == 'cost':
        _exact_fields(raw, ('profit', 'usage', 'limits'))
        profit = _int_list(raw['profit'], 2, 4, 0, 50, 'profit')
        n = len(profit)
        if not isinstance(raw['usage'], list) or not 1 <= len(raw['usage']) <= 4:
            raise ValueError('usage must contain 1 to 4 resource rows.')
        usage = [_int_list(row, n, n, 0, 20, 'usage') for row in raw['usage']]
        limits = _int_list(raw['limits'], len(usage), len(usage), 0, 200, 'limits')
        if any(sum(row[i] for row in usage) <= 0 for i in range(n)):
            raise ValueError('Each product must consume a positive amount of some resource.')
        return {'profit': profit, 'usage': usage, 'limits': limits}
    if problem == 'supply':
        _exact_fields(raw, ('capacities', 'fixed_costs', 'unit_costs', 'demand'))
        capacities = _int_list(raw['capacities'], 2, 6, 0, 40, 'capacities')
        n = len(capacities)
        fixed = _int_list(raw['fixed_costs'], n, n, 0, 200, 'fixed_costs')
        unit = _int_list(raw['unit_costs'], n, n, 0, 50, 'unit_costs')
        demand = _int(raw['demand'], 0, 80, 'demand')
        if demand > sum(capacities):
            raise ValueError('Demand exceeds total supplier capacity.')
        return {'capacities': capacities, 'fixed_costs': fixed, 'unit_costs': unit, 'demand': demand}
    if problem == 'inventory':
        _exact_fields(raw, ('demand', 'setup', 'unit', 'holding'))
        demand = _int_list(raw['demand'], 2, 6, 0, 8, 'demand')
        return {
            'demand': demand,
            'setup': _int(raw['setup'], 0, 40, 'setup'),
            'unit': _int(raw['unit'], 0, 20, 'unit'),
            'holding': _int(raw['holding'], 0, 20, 'holding'),
        }
    if problem == 'transportation':
        _exact_fields(raw, ('supply', 'demand', 'cost'))
        supply = _int_list(raw['supply'], 2, 4, 0, 30, 'supply')
        demand = _int_list(raw['demand'], 2, 4, 0, 30, 'demand')
        if sum(supply) != sum(demand):
            raise ValueError('Transportation supply and demand must balance.')
        cost = [_int_list(row, len(demand), len(demand), 0, 50, 'cost') for row in raw['cost']]
        if len(cost) != len(supply):
            raise ValueError('Transportation cost must have one row per source.')
        return {'supply': supply, 'demand': demand, 'cost': cost}
    if problem == 'warehouse':
        _exact_fields(raw, ('processing',))
        return {'processing': _int_list(raw['processing'], 2, 12, 1, 30, 'processing')}
    if problem == 'production':
        _exact_fields(raw, ('jobs',))
        if not isinstance(raw['jobs'], list) or not 2 <= len(raw['jobs']) <= 7:
            raise ValueError('jobs must contain 2 to 7 jobs.')
        jobs = []
        for job in raw['jobs']:
            triple = _int_list(job, 3, 3, 0, 30, 'job')
            if triple[0] < 1:
                raise ValueError('Each processing time must be at least 1.')
            jobs.append(triple)
        return {'jobs': jobs}
    if problem == 'allocation':
        _exact_fields(raw, ('weights', 'values', 'capacity'))
        weights = _int_list(raw['weights'], 2, 8, 1, 20, 'weights')
        values = _int_list(raw['values'], len(weights), len(weights), 0, 40, 'values')
        capacity = _int(raw['capacity'], 0, 40, 'capacity')
        return {'weights': weights, 'values': values, 'capacity': capacity}
    if problem == 'finance':
        _exact_fields(raw, ('costs', 'returns', 'budget', 'risk'))
        costs = _int_list(raw['costs'], 2, 8, 1, 20, 'costs')
        n = len(costs)
        returns = _int_list(raw['returns'], n, n, 0, 40, 'returns')
        budget = _int(raw['budget'], 0, 40, 'budget')
        risk = [_int_list(row, n, n, 0, 40, 'risk') for row in raw['risk']]
        if len(risk) != n or any(risk[i][j] != risk[j][i] for i in range(n) for j in range(n)):
            raise ValueError('risk must be a symmetric square matrix.')
        return {'costs': costs, 'returns': returns, 'budget': budget, 'risk': risk}
    if problem == 'network':
        _exact_fields(raw, ('balance', 'arcs'))
        balance = _int_list(raw['balance'], 2, 6, -30, 30, 'balance')
        if sum(balance) != 0:
            raise ValueError('Network balance must sum to zero.')
        sources = [i for i, value in enumerate(balance) if value > 0]
        sinks = [i for i, value in enumerate(balance) if value < 0]
        if len(sources) != 1 or len(sinks) != 1:
            raise ValueError('Network demos use one supply node and one demand node.')
        if not isinstance(raw['arcs'], list) or not 1 <= len(raw['arcs']) <= 20:
            raise ValueError('arcs must contain 1 to 20 arcs.')
        arcs = []
        for arc in raw['arcs']:
            values = _int_list(arc, 4, 4, 0, 30, 'arc')
            u, v, cap, cost = values
            if u >= len(balance) or v >= len(balance) or u == v or cap < 1:
                raise ValueError('Each arc needs distinct in-range endpoints and positive capacity.')
            arcs.append(values)
        normalized = {'balance': balance, 'arcs': arcs}
        _simple_paths(arcs, sources[0], sinks[0], len(balance))
        return normalized
    if problem == 'routing':
        _exact_fields(raw, ('distance',))
        distance = raw['distance']
        if not isinstance(distance, list) or not 3 <= len(distance) <= 8:
            raise ValueError('distance must be a 3 to 8 city matrix.')
        n = len(distance)
        matrix = [_int_list(row, n, n, 0, 100, 'distance') for row in distance]
        for i in range(n):
            if matrix[i][i] != 0 or any(matrix[i][j] != matrix[j][i] for j in range(n)):
                raise ValueError('distance must be symmetric with a zero diagonal.')
        return {'distance': matrix}
    raise ValueError('Unknown business problem.')


def generate_instance(problem, seed):
    rng = np.random.default_rng(seed)
    if problem == 'cost':
        profit = [int(v) for v in rng.integers(1, 10, size=2)]
        usage = [[int(v) for v in row] for row in rng.integers(1, 5, size=(2, 2))]
        limits = [int(v) for v in (np.asarray(usage) @ np.array([2, 2]) + rng.integers(0, 3, size=2))]
        return {'profit': profit, 'usage': usage, 'limits': limits}
    if problem == 'supply':
        return {
            'capacities': [4, 6, 8],
            'fixed_costs': [int(v) for v in rng.integers(0, 25, size=3)],
            'unit_costs': [int(v) for v in rng.integers(1, 8, size=3)],
            'demand': 10,
        }
    if problem == 'inventory':
        return {
            'demand': [int(v) for v in rng.integers(1, 4, size=4)],
            'setup': int(rng.integers(0, 8)),
            'unit': int(rng.integers(1, 5)),
            'holding': int(rng.integers(1, 4)),
        }
    if problem == 'transportation':
        supply = [3, 5]
        demand = [2, 4, 2]
        cost = [[int(v) for v in row] for row in rng.integers(1, 10, size=(2, 3))]
        return {'supply': supply, 'demand': demand, 'cost': cost}
    if problem == 'warehouse':
        return {'processing': [int(v) for v in rng.integers(1, 8, size=5)]}
    if problem == 'production':
        jobs = []
        for _ in range(4):
            processing = int(rng.integers(1, 5))
            jobs.append([processing, int(rng.integers(0, 9)), int(rng.integers(1, 6))])
        return {'jobs': jobs}
    if problem == 'allocation':
        return {
            'weights': [int(v) for v in rng.integers(1, 5, size=5)],
            'values': [int(v) for v in rng.integers(1, 8, size=5)],
            'capacity': 8,
        }
    if problem == 'finance':
        n = 5
        costs = [int(v) for v in rng.integers(1, 5, size=n)]
        factor = rng.integers(0, 4, size=n)
        risk = [[int(factor[i] * factor[j]) for j in range(n)] for i in range(n)]
        for i in range(n):
            risk[i][i] += 1
        budget = max(min(costs), sum(costs) // 2)
        return {
            'costs': costs,
            'returns': [int(v) for v in rng.integers(1, 9, size=n)],
            'budget': int(budget),
            'risk': risk,
        }
    if problem == 'network':
        direct = 8 + int(seed % 5)
        return {
            'balance': [4, 0, 0, -4],
            'arcs': [[0, 1, 4, 1], [1, 3, 4, 1], [0, 2, 4, 2], [2, 3, 4, 1], [0, 3, 4, direct]],
        }
    cities = 5
    distance = [[0] * cities for _ in range(cities)]
    for i in range(cities):
        for j in range(i + 1, cities):
            distance[i][j] = distance[j][i] = int(rng.integers(1, 10))
    return {'distance': distance}


class BusinessRequest(StrictModel):
    problem: Literal[
        'cost', 'supply', 'inventory', 'transportation', 'warehouse',
        'production', 'allocation', 'finance', 'network', 'routing',
    ] = 'transportation'
    seed: int = Field(default=42, ge=0, le=2**31 - 1)
    # shots counts simulated-annealing proposals so saved history stays openable.
    shots: int = Field(default=400, ge=50, le=2000)
    instance: dict = Field(default_factory=dict)

    @model_validator(mode='after')
    def resolved_instance(self):
        raw = self.instance or generate_instance(self.problem, self.seed)
        self.instance = normalize_instance(self.problem, raw)
        return self


# --- shared search -------------------------------------------------------------

def _simple_paths(arcs, source, sink, nodes):
    adjacent = [[] for _ in range(nodes)]
    for index, (u, v, cap, _cost) in enumerate(arcs):
        if cap > 0:
            adjacent[u].append((v, index))
    paths = []

    def walk(node, seen, acc):
        if len(paths) > 32:
            return
        if node == sink and acc:
            paths.append(list(acc))
            return
        for nxt, index in adjacent[node]:
            if nxt in seen:
                continue
            seen.add(nxt)
            acc.append(index)
            walk(nxt, seen, acc)
            acc.pop()
            seen.remove(nxt)

    walk(source, {source}, [])
    if len(paths) > 32:
        raise ValueError('Network has more than 32 simple paths; submit a smaller graph.')
    if not paths:
        raise ValueError('Network has no path from supply to demand.')
    return paths


def _path_cost(arcs, path):
    return sum(arcs[index][3] for index in path)


def _knapsack_dp(weights, values, capacity):
    n = len(weights)
    best = [-1] * (capacity + 1)
    take = [[False] * (capacity + 1) for _ in range(n)]
    best[0] = 0
    for item, (weight, value) in enumerate(zip(weights, values)):
        for cap in range(capacity, weight - 1, -1):
            if best[cap - weight] >= 0 and best[cap - weight] + value > best[cap]:
                best[cap] = best[cap - weight] + value
                take[item][cap] = True
    cap = max(range(capacity + 1), key=lambda c: best[c])
    chosen = [0] * n
    for item in range(n - 1, -1, -1):
        if take[item][cap]:
            chosen[item] = 1
            cap -= weights[item]
    return max(best), chosen


def _quadratic_form(bits, matrix):
    total = 0
    for i, left in enumerate(bits):
        for j, right in enumerate(bits):
            total += left * matrix[i][j] * right
    return total


def _enumerate_penalty(diagonal, coupling, offset, closed_form):
    n = len(diagonal)
    if n > QUBO_VARIABLE_CAP:
        raise RuntimeError('Refusing a QUBO above the exhaustive 12-variable cap.')
    best_bits, best_energy = None, None
    for mask in range(1 << n):
        bits = [(mask >> i) & 1 for i in range(n)]
        energy = offset
        for i, bit in enumerate(bits):
            energy += diagonal[i] * bit
            for j in range(i + 1, n):
                energy += coupling[(i, j)] * bit * bits[j]
        if energy != closed_form(bits):
            raise RuntimeError('QUBO expansion does not match the declared polynomial.')
        if best_energy is None or energy < best_energy:
            best_bits, best_energy = bits, energy
    return best_bits, int(best_energy)


def _penalty_qubo(coefficients, constant, linear_extra, penalty):
    width = len(coefficients)
    diagonal = []
    coupling = {}
    offset = penalty * constant * constant
    for i in range(width):
        linear = penalty * (coefficients[i] ** 2 - 2 * constant * coefficients[i]) + linear_extra[i]
        diagonal.append(int(linear))
        for j in range(i + 1, width):
            coupling[(i, j)] = int(2 * penalty * coefficients[i] * coefficients[j])
    return diagonal, coupling, int(offset)


# --- problems ------------------------------------------------------------------

def solve_cost(instance, seed, steps):
    profit, usage, limits = instance['profit'], instance['usage'], instance['limits']
    n, m = len(profit), len(limits)
    usage_m = np.asarray(usage, dtype=int)

    def feasible(x):
        return bool(np.all(usage_m @ np.asarray(x) <= np.asarray(limits)))

    def minimized(x):
        return -int(np.dot(profit, x))

    upper = []
    for i in range(n):
        caps = [limits[r] // usage[r][i] for r in range(m) if usage[r][i] > 0]
        upper.append(max(caps))

    def highs():
        rows = []
        for r in range(m):
            row = np.zeros(n)
            row[:] = usage[r]
            rows.append(row)
        solution, fun = _highs_milp(
            [-p for p in profit], [1] * n, [0] * n, upper,
            [LinearConstraint(np.vstack(rows), -np.inf, limits)],
        )
        _require_close(fun, minimized(solution), 'HiGHS product-mix objective')
        if not feasible(solution):
            raise RuntimeError('HiGHS product-mix solution violates a resource limit.')
        return solution

    def cpsat():
        def build(model):
            xs = [model.new_int_var(0, upper[i], f'x{i}') for i in range(n)]
            for row, limit in zip(usage, limits):
                model.add(sum(coeff * var for coeff, var in zip(row, xs)) <= limit)
            model.maximize(sum(p * var for p, var in zip(profit, xs)))
            return lambda solver: [solver.value(var) for var in xs]
        solution, profit_value = _cp_sat_optimal(build)
        _require_close(-profit_value, minimized(solution), 'CP-SAT product-mix objective')
        return solution, -profit_value

    exact, exact_runtime = _timed(highs)
    cross, cross_runtime = _timed(cpsat)
    _require_close(minimized(exact), cross[1], 'Product-mix certificates')

    def greedy():
        x = [0] * n
        while True:
            choice = None
            for i in range(n):
                trial = x[:]
                trial[i] += 1
                if trial[i] <= upper[i] and feasible(trial) and (choice is None or (profit[i], -i) > choice[0]):
                    choice = ((profit[i], -i), i)
            if choice is None:
                return x
            x[choice[1]] += 1

    greedy_solution, greedy_runtime = _timed(greedy)

    def neighbor(x, rng):
        trial = x[:]
        index = int(rng.integers(0, n))
        trial[index] = int(np.clip(trial[index] + int(rng.choice([-1, 1])), 0, upper[index]))
        return trial

    annealed, anneal_runtime = _timed(lambda: _anneal(
        greedy_solution, lambda x: minimized(x) if feasible(x) else None, neighbor, steps, seed,
    ))
    return _package(
        'cost', minimized(exact), {'name': 'profit', 'sense': 'maximize', 'value': int(np.dot(profit, exact))},
        [
            ('HiGHS MILP', 'exact', minimized(exact), exact, exact_runtime),
            ('OR-Tools CP-SAT', 'exact cross-check', cross[1], cross[0], cross_runtime),
            ('Unit-profit greedy', 'classical heuristic', minimized(greedy_solution), greedy_solution, greedy_runtime),
            ('Simulated annealing', 'classical heuristic', annealed[1], annealed[0], anneal_runtime),
        ],
        ['HiGHS MILP', 'OR-Tools CP-SAT'],
        'Each product consumes declared resources. The solver minimizes negative profit, so a profit of 26 is stored as objective −26.',
        ['Greedy repeatedly adds one unit of the highest unit-profit product that still fits.',
         'Simulated annealing changes one product quantity by one unit and rejects resource violations.'],
        None,
    )


def solve_supply(instance, seed, steps):
    caps, fixed, unit, demand = (
        instance['capacities'], instance['fixed_costs'], instance['unit_costs'], instance['demand'],
    )
    n = len(caps)

    def cost_of(q):
        return sum(fixed[i] * (q[i] > 0) + unit[i] * q[i] for i in range(n))

    def feasible(q):
        return sum(q) == demand and all(0 <= q[i] <= caps[i] for i in range(n))

    def highs():
        c = list(fixed) + list(unit)
        lower = [0] * (2 * n)
        upper = [1] * n + caps
        rows, rhs = [], []
        for i in range(n):
            row = [0] * (2 * n)
            row[i] = -caps[i]
            row[n + i] = 1
            rows.append(row)
            rhs.append(0)
        equal = [0] * n + [1] * n
        solution, fun = _highs_milp(
            c, [1] * (2 * n), lower, upper,
            [
                LinearConstraint(np.asarray(rows, dtype=float), -np.inf, rhs),
                LinearConstraint(np.asarray([equal], dtype=float), [demand], [demand]),
            ],
        )
        quantities = solution[n:]
        _require_close(fun, cost_of(quantities), 'HiGHS supplier objective')
        if not feasible(quantities):
            raise RuntimeError('HiGHS supplier solution is infeasible.')
        return quantities

    def cpsat():
        def build(model):
            opened = [model.new_bool_var(f'y{i}') for i in range(n)]
            quantities = [model.new_int_var(0, caps[i], f'q{i}') for i in range(n)]
            for i in range(n):
                model.add(quantities[i] <= caps[i] * opened[i])
            model.add(sum(quantities) == demand)
            model.minimize(sum(fixed[i] * opened[i] + unit[i] * quantities[i] for i in range(n)))
            return lambda solver: [solver.value(var) for var in quantities]
        return _cp_sat_optimal(build)

    exact, exact_runtime = _timed(highs)
    cross, cross_runtime = _timed(cpsat)
    _require_close(cost_of(exact), cross[1], 'Supplier certificates')

    def greedy():
        remaining, quantities = demand, [0] * n
        for i in sorted(range(n), key=lambda i: (unit[i], fixed[i], i)):
            take = min(caps[i], remaining)
            quantities[i] = take
            remaining -= take
        if remaining:
            raise RuntimeError('Cheapest-unit fill could not meet demand.')
        return quantities

    greedy_solution, greedy_runtime = _timed(greedy)

    def neighbor(q, rng):
        donors = [i for i in range(n) if q[i] > 0]
        receivers = [i for i in range(n) if q[i] < caps[i]]
        if not donors or not receivers:
            return q
        src, dst = int(rng.choice(donors)), int(rng.choice(receivers))
        if src == dst:
            return q
        trial = q[:]
        trial[src] -= 1
        trial[dst] += 1
        return trial

    annealed, anneal_runtime = _timed(lambda: _anneal(
        greedy_solution, lambda q: cost_of(q) if feasible(q) else None, neighbor, steps, seed,
    ))
    return _package(
        'supply', cost_of(exact), {'name': 'procurement cost', 'sense': 'minimize', 'value': cost_of(exact)},
        [
            ('HiGHS MILP', 'exact', cost_of(exact), exact, exact_runtime),
            ('OR-Tools CP-SAT', 'exact cross-check', cross[1], cross[0], cross_runtime),
            ('Cheapest-unit supplier fill', 'classical heuristic', cost_of(greedy_solution), greedy_solution, greedy_runtime),
            ('Simulated annealing', 'classical heuristic', annealed[1], annealed[0], anneal_runtime),
        ],
        ['HiGHS MILP', 'OR-Tools CP-SAT'],
        'Binary supplier opening costs plus linear unit costs. Demand is met exactly and no supplier exceeds capacity.',
        ['Greedy fills cheapest unit cost first and ignores the fixed-cost tradeoff until a supplier is used.',
         'Simulated annealing moves one demanded unit to another supplier with residual capacity.'],
        None,
    )


def solve_inventory(instance, seed, steps):
    demand, setup, unit, holding = instance['demand'], instance['setup'], instance['unit'], instance['holding']
    horizon = len(demand)
    limit = sum(demand)

    def cost_of(orders):
        inventory = 0
        total = 0
        for t, order in enumerate(orders):
            if order < 0 or order > limit:
                return None
            inventory += order
            if inventory < demand[t]:
                return None
            inventory -= demand[t]
            total += (setup if order else 0) + unit * order + holding * inventory
        return total

    def dynamic():
        best = [[_INF] * (limit + 1) for _ in range(horizon + 1)]
        choice = [[0] * (limit + 1) for _ in range(horizon)]
        best[horizon] = [0] * (limit + 1)
        for t in range(horizon - 1, -1, -1):
            for inventory in range(limit + 1):
                for order in range(limit - inventory + 1):
                    ending = inventory + order - demand[t]
                    if ending < 0:
                        continue
                    total = (setup if order else 0) + unit * order + holding * ending + best[t + 1][ending]
                    if total < best[t][inventory]:
                        best[t][inventory] = total
                        choice[t][inventory] = order
        if best[0][0] >= _INF:
            raise RuntimeError('Inventory instance has no feasible plan.')
        orders, inventory = [], 0
        for t in range(horizon):
            order = choice[t][inventory]
            orders.append(order)
            inventory += order - demand[t]
        return orders, best[0][0]

    (exact, exact_cost), exact_runtime = _timed(dynamic)
    if cost_of(exact) != exact_cost:
        raise RuntimeError('Inventory DP cost does not match forward simulation.')

    def lot_for_lot():
        return list(demand)

    greedy_solution, greedy_runtime = _timed(lot_for_lot)

    def neighbor(orders, rng):
        trial = orders[:]
        index = int(rng.integers(0, horizon))
        trial[index] = max(0, trial[index] + int(rng.choice([-2, -1, 1, 2])))
        inventory = 0
        for t in range(horizon):
            if inventory + trial[t] < demand[t]:
                trial[t] = demand[t] - inventory
            inventory += trial[t] - demand[t]
        return trial

    annealed, anneal_runtime = _timed(lambda: _anneal(greedy_solution, cost_of, neighbor, steps, seed))
    return _package(
        'inventory', exact_cost, {'name': 'inventory cost', 'sense': 'minimize', 'value': exact_cost},
        [
            ('Finite-horizon inventory DP', 'exact', exact_cost, exact, exact_runtime),
            ('Lot-for-lot', 'classical heuristic', cost_of(greedy_solution), greedy_solution, greedy_runtime),
            ('Simulated annealing', 'classical heuristic', annealed[1], annealed[0], anneal_runtime),
        ],
        ['Finite-horizon inventory DP'],
        'Deterministic demand, no backorders and no salvage value. Holding is charged on ending inventory. Setup is paid in every period with a positive order.',
        ['Lot-for-lot orders exactly the period demand and carries nothing.',
         'The DP state is the period and the starting inventory. Annealing changes an order and repairs stockouts.'],
        None,
    )


def solve_transportation(instance, seed, steps):
    supply, demand, cost = instance['supply'], instance['demand'], instance['cost']
    sources, sinks = len(supply), len(demand)

    def flat(table):
        return [table[i][j] for i in range(sources) for j in range(sinks)]

    def cost_of(table):
        return sum(table[i][j] * cost[i][j] for i in range(sources) for j in range(sinks))

    def feasible(table):
        if any(table[i][j] < 0 for i in range(sources) for j in range(sinks)):
            return False
        return (
            [sum(row) for row in table] == list(supply)
            and [sum(table[i][j] for i in range(sources)) for j in range(sinks)] == list(demand)
        )

    def highs():
        c, equalities, lower, upper = [], [], [], []
        for i in range(sources):
            for j in range(sinks):
                c.append(cost[i][j])
                lower.append(0)
                upper.append(min(supply[i], demand[j]))
        for i in range(sources):
            row = [0] * (sources * sinks)
            for j in range(sinks):
                row[i * sinks + j] = 1
            equalities.append((row, supply[i]))
        for j in range(sinks):
            row = [0] * (sources * sinks)
            for i in range(sources):
                row[i * sinks + j] = 1
            equalities.append((row, demand[j]))
        values, fun = _highs_lp(c, lower, upper, equalities)
        table = []
        for i in range(sources):
            row = []
            for j in range(sinks):
                value = values[i * sinks + j]
                rounded = int(round(value))
                if abs(value - rounded) > 1e-5:
                    raise RuntimeError('HiGHS transportation solution was not integer.')
                row.append(rounded)
            table.append(row)
        if not feasible(table):
            raise RuntimeError('Rounded HiGHS shipments do not meet supply and demand.')
        _require_close(fun, cost_of(table), 'HiGHS transportation objective')
        return table

    def cpsat():
        def build(model):
            variables = []
            for i in range(sources):
                variables.append([
                    model.new_int_var(0, min(supply[i], demand[j]), f'x{i}{j}') for j in range(sinks)
                ])
            for i in range(sources):
                model.add(sum(variables[i]) == supply[i])
            for j in range(sinks):
                model.add(sum(variables[i][j] for i in range(sources)) == demand[j])
            model.minimize(sum(
                cost[i][j] * variables[i][j] for i in range(sources) for j in range(sinks)
            ))
            return lambda solver: [[solver.value(variables[i][j]) for j in range(sinks)] for i in range(sources)]
        return _cp_sat_optimal(build)

    exact, exact_runtime = _timed(highs)
    cross, cross_runtime = _timed(cpsat)
    _require_close(cost_of(exact), cross[1], 'Transportation certificates')

    def greedy():
        remaining_s, remaining_d = supply[:], demand[:]
        table = [[0] * sinks for _ in range(sources)]
        cells = sorted((cost[i][j], i, j) for i in range(sources) for j in range(sinks))
        for _cost, i, j in cells:
            qty = min(remaining_s[i], remaining_d[j])
            table[i][j] = qty
            remaining_s[i] -= qty
            remaining_d[j] -= qty
        return table

    greedy_solution, greedy_runtime = _timed(greedy)

    def neighbor(table, rng):
        trial = [row[:] for row in table]
        i1, i2 = (int(v) for v in rng.choice(sources, size=2, replace=False))
        j1, j2 = (int(v) for v in rng.choice(sinks, size=2, replace=False))
        forward = min(trial[i1][j2], trial[i2][j1])
        backward = min(trial[i1][j1], trial[i2][j2])
        if forward == backward == 0:
            return trial
        if forward >= backward and forward:
            step = int(rng.integers(1, forward + 1))
            trial[i1][j2] -= step
            trial[i2][j1] -= step
            trial[i1][j1] += step
            trial[i2][j2] += step
        else:
            step = int(rng.integers(1, backward + 1))
            trial[i1][j1] -= step
            trial[i2][j2] -= step
            trial[i1][j2] += step
            trial[i2][j1] += step
        return trial

    def evaluate(table):
        nested = [table[i * sinks:(i + 1) * sinks] for i in range(sources)] if table and isinstance(table[0], int) else table
        return cost_of(nested) if feasible(nested) else None

    annealed, anneal_runtime = _timed(lambda: _anneal(greedy_solution, evaluate, neighbor, steps, seed))
    return _package(
        'transportation', cost_of(exact), {'name': 'shipping cost', 'sense': 'minimize', 'value': cost_of(exact)},
        [
            ('HiGHS LP', 'exact', cost_of(exact), flat(exact), exact_runtime),
            ('OR-Tools CP-SAT', 'exact cross-check', cross[1], flat(cross[0]), cross_runtime),
            ('Cheapest-cell transportation', 'classical heuristic', cost_of(greedy_solution), flat(greedy_solution), greedy_runtime),
            ('Simulated annealing', 'classical heuristic', annealed[1], flat(annealed[0]), anneal_runtime),
        ],
        ['HiGHS LP', 'OR-Tools CP-SAT'],
        'Balanced transportation problem. The solution list is the shipment table in row-major order.',
        ['Greedy sends as much as possible through the cheapest remaining cell.',
         'Annealing adds or subtracts a feasible two-source, two-sink cycle.'],
        None,
    )


def solve_warehouse(instance, seed, steps):
    processing = instance['processing']
    n = len(processing)
    total = sum(processing)

    def makespan(assign):
        if len(assign) != n or any(bit not in (0, 1) for bit in assign):
            return None
        load = sum(processing[i] for i, bit in enumerate(assign) if bit == 0)
        return max(load, total - load)

    def dynamic():
        best_span, best_mask = total, 0
        for mask in range(1 << n):
            load = sum(processing[i] for i in range(n) if mask & (1 << i))
            span = max(load, total - load)
            if span < best_span:
                best_span, best_mask = span, mask
        return [1 if best_mask & (1 << i) else 0 for i in range(n)], best_span

    (exact, exact_cost), exact_runtime = _timed(dynamic)

    def lpt():
        assign, loads = [0] * n, [0, 0]
        for job in sorted(range(n), key=lambda i: (-processing[i], i)):
            dock = 0 if loads[0] <= loads[1] else 1
            assign[job] = dock
            loads[dock] += processing[job]
        return assign

    greedy_solution, greedy_runtime = _timed(lpt)

    def neighbor(assign, rng):
        trial = assign[:]
        trial[int(rng.integers(0, n))] ^= 1
        return trial

    annealed, anneal_runtime = _timed(lambda: _anneal(greedy_solution, makespan, neighbor, steps, seed))
    return _package(
        'warehouse', exact_cost, {'name': 'makespan', 'sense': 'minimize', 'value': exact_cost},
        [
            ('Two-dock partition DP', 'exact', exact_cost, exact, exact_runtime),
            ('Longest-processing-time list', 'classical heuristic', makespan(greedy_solution), greedy_solution, greedy_runtime),
            ('Simulated annealing', 'classical heuristic', annealed[1], annealed[0], anneal_runtime),
        ],
        ['Two-dock partition DP'],
        'Two identical docks, no release times and no travel. This is P2||Cmax, not a warehouse digital twin. The solution is the dock assigned to each job.',
        ['LPT assigns the next longest job to the currently lighter dock, breaking ties toward dock 0.',
         'Annealing flips one job to the other dock. The DP searches every partition.'],
        None,
    )


def solve_production(instance, seed, steps):
    jobs = instance['jobs']
    n = len(jobs)

    def tardiness(order):
        if sorted(order) != list(range(n)):
            return None
        clock = total = 0
        for job in order:
            clock += jobs[job][0]
            total += jobs[job][2] * max(0, clock - jobs[job][1])
        return total

    def exhaustive():
        import itertools
        best_order, best_cost = None, _INF
        for order in itertools.permutations(range(n)):
            cost = tardiness(order)
            if cost < best_cost:
                best_order, best_cost = order, cost
        return list(best_order), best_cost

    (exact, exact_cost), exact_runtime = _timed(exhaustive)

    def edd():
        return sorted(range(n), key=lambda job: (jobs[job][1], job))

    greedy_solution, greedy_runtime = _timed(edd)

    def neighbor(order, rng):
        trial = order[:]
        i, j = (int(v) for v in rng.choice(n, size=2, replace=False))
        trial[i], trial[j] = trial[j], trial[i]
        return trial

    annealed, anneal_runtime = _timed(lambda: _anneal(greedy_solution, tardiness, neighbor, steps, seed))
    return _package(
        'production', exact_cost, {'name': 'weighted tardiness', 'sense': 'minimize', 'value': exact_cost},
        [
            ('Exhaustive permutation search', 'exact', exact_cost, exact, exact_runtime),
            ('Earliest due date', 'classical heuristic', tardiness(greedy_solution), greedy_solution, greedy_runtime),
            ('Simulated annealing', 'classical heuristic', annealed[1], annealed[0], anneal_runtime),
        ],
        ['Exhaustive permutation search'],
        'Single machine, permutation schedule, objective Σ w_j T_j. Completion is the sum of processing times up to and including the job. This is not a job shop.',
        ['Earliest-due-date sorts by due date and then by job index.',
         'Annealing swaps two positions. Exact search evaluates every permutation; n is at most 7.'],
        None,
    )


def solve_allocation(instance, seed, steps):
    weights, values, capacity = instance['weights'], instance['values'], instance['capacity']
    n = len(weights)

    def value_of(bits):
        if len(bits) != n or any(bit not in (0, 1) for bit in bits):
            return None
        if sum(weight * bit for weight, bit in zip(weights, bits)) > capacity:
            return None
        return sum(value * bit for value, bit in zip(values, bits))

    def dynamic():
        best_value, chosen = _knapsack_dp(weights, values, capacity)
        return chosen, -best_value, best_value

    (exact, exact_cost, exact_value), exact_runtime = _timed(dynamic)

    def greedy():
        bits, used = [0] * n, 0
        order = sorted(range(n), key=lambda i: (-values[i] / weights[i], i))
        for item in order:
            if used + weights[item] <= capacity:
                bits[item] = 1
                used += weights[item]
        return bits

    greedy_solution, greedy_runtime = _timed(greedy)

    def neighbor(bits, rng):
        trial = bits[:]
        trial[int(rng.integers(0, n))] ^= 1
        if value_of(trial) is None:
            # Drop lowest-density selected items until the capacity holds.
            selected = [i for i in range(n) if trial[i]]
            for item in sorted(selected, key=lambda i: (values[i] / weights[i], -i)):
                if value_of(trial) is not None:
                    break
                trial[item] = 0
        return trial

    annealed, anneal_runtime = _timed(lambda: _anneal(
        greedy_solution, lambda bits: None if value_of(bits) is None else -value_of(bits), neighbor, steps, seed,
    ))
    quantum = _allocation_qubo(weights, values, capacity, exact_cost)
    return _package(
        'allocation', exact_cost, {'name': 'packed value', 'sense': 'maximize', 'value': exact_value},
        [
            ('Knapsack DP', 'exact', exact_cost, exact, exact_runtime),
            ('Value-density greedy', 'classical heuristic', -value_of(greedy_solution), greedy_solution, greedy_runtime),
            ('Simulated annealing', 'classical heuristic', annealed[1], annealed[0], anneal_runtime),
        ],
        ['Knapsack DP'],
        '0-1 knapsack. The minimized objective is negative packed value. A QUBO, when present, is enumerated classically.',
        ['Greedy adds items in value/weight order, breaking ties toward the lower index.',
         'Annealing flips one item and drops low-density items if the capacity is exceeded.'],
        quantum,
    )


def _allocation_qubo(weights, values, capacity, exact_cost):
    bits = 0 if capacity == 0 else capacity.bit_length()
    if len(weights) + bits > QUBO_VARIABLE_CAP:
        return {'available': False, 'reason': 'The binary encoding exceeds the exhaustive 12-variable cap.',
                'execution': 'not run'}
    coefficients = list(weights) + [1 << j for j in range(bits)]
    penalty = sum(values) + 1
    extra = [-value for value in values] + [0] * bits

    def closed(bits_):
        weight = sum(weights[i] * bits_[i] for i in range(len(weights)))
        slack = sum((1 << j) * bits_[len(weights) + j] for j in range(bits))
        packed = sum(values[i] * bits_[i] for i in range(len(weights)))
        return -packed + penalty * (weight + slack - capacity) ** 2

    diagonal, coupling, offset = _penalty_qubo(coefficients, capacity, extra, penalty)
    best, energy = _enumerate_penalty(diagonal, coupling, offset, closed)
    chosen = best[:len(weights)]
    weight = sum(w * bit for w, bit in zip(weights, chosen))
    if weight > capacity:
        raise RuntimeError('Knapsack QUBO minimizer is capacity-infeasible.')
    decoded = -sum(v * bit for v, bit in zip(values, chosen))
    if decoded != exact_cost:
        raise RuntimeError('Knapsack QUBO optimum does not match the DP optimum.')
    return {
        'available': True,
        'encoding': '0-1 knapsack with binary slack and a squared capacity penalty',
        'variables': len(coefficients),
        'penalty': penalty,
        'minimum_energy': energy,
        'decoded_cost': decoded,
        'matches_exact_cost': True,
        'solution': chosen,
        'execution': 'exhaustive classical evaluation, not a quantum processor',
    }


def solve_finance(instance, seed, steps):
    costs, returns, budget, risk = instance['costs'], instance['returns'], instance['budget'], instance['risk']
    n = len(costs)

    def objective(bits):
        if len(bits) != n or any(bit not in (0, 1) for bit in bits):
            return None
        if sum(cost * bit for cost, bit in zip(costs, bits)) > budget:
            return None
        packed_return = sum(ret * bit for ret, bit in zip(returns, bits))
        return -packed_return + _quadratic_form(bits, risk)

    def exhaustive():
        best_bits, best_cost = [0] * n, objective([0] * n)
        for mask in range(1 << n):
            bits = [(mask >> i) & 1 for i in range(n)]
            cost = objective(bits)
            if cost is not None and cost < best_cost:
                best_bits, best_cost = bits, cost
        return best_bits, best_cost

    (exact, exact_cost), exact_runtime = _timed(exhaustive)
    natural = sum(ret * bit for ret, bit in zip(returns, exact))

    def greedy():
        bits, spent = [0] * n, 0
        for item in sorted(range(n), key=lambda i: (-returns[i] / costs[i], i)):
            if spent + costs[item] <= budget:
                bits[item] = 1
                spent += costs[item]
        return bits

    greedy_solution, greedy_runtime = _timed(greedy)

    def neighbor(bits, rng):
        trial = bits[:]
        trial[int(rng.integers(0, n))] ^= 1
        if objective(trial) is None:
            # Drop the most expensive selected project until the budget holds.
            for item in sorted((i for i in range(n) if trial[i]), key=lambda i: (-costs[i], i)):
                if objective(trial) is not None:
                    break
                trial[item] = 0
        return trial

    annealed, anneal_runtime = _timed(lambda: _anneal(greedy_solution, objective, neighbor, steps, seed))
    quantum = _finance_qubo(costs, returns, budget, risk, exact_cost)
    return _package(
        'finance', exact_cost,
        {'name': 'expected return before risk penalty', 'sense': 'maximize', 'value': natural},
        [
            ('Exhaustive portfolio search', 'exact', exact_cost, exact, exact_runtime),
            ('Return-per-cost greedy', 'classical heuristic', objective(greedy_solution), greedy_solution, greedy_runtime),
            ('Simulated annealing', 'classical heuristic', annealed[1], annealed[0], anneal_runtime),
        ],
        ['Exhaustive portfolio search'],
        'Synthetic project portfolio. The minimized objective is −return + xᵀ R x. This is not investment advice, a market forecast, or a price.',
        ['Greedy ranks projects by return/cost and ignores risk.',
         'The generator builds R from a Gram matrix plus a positive diagonal. Submitted matrices need only be symmetric and nonnegative.'],
        quantum,
    )


def _finance_qubo(costs, returns, budget, risk, exact_cost):
    bits = 0 if budget == 0 else budget.bit_length()
    n = len(costs)
    if n + bits > QUBO_VARIABLE_CAP:
        return {'available': False, 'reason': 'The binary encoding exceeds the exhaustive 12-variable cap.',
                'execution': 'not run'}
    coefficients = list(costs) + [1 << j for j in range(bits)]
    penalty = sum(returns) + 1
    extra = [-value for value in returns] + [0] * bits
    # Fold the symmetric quadratic risk into the same polynomial. Risk does not involve slack bits.
    diagonal, coupling, offset = _penalty_qubo(coefficients, budget, extra, penalty)
    for i in range(n):
        diagonal[i] += risk[i][i]
        for j in range(i + 1, n):
            coupling[(i, j)] += 2 * risk[i][j]

    def closed(bits_):
        chosen = bits_[:n]
        spent = sum(costs[i] * chosen[i] for i in range(n))
        slack = sum((1 << j) * bits_[n + j] for j in range(bits))
        packed_return = sum(returns[i] * chosen[i] for i in range(n))
        return -packed_return + _quadratic_form(chosen, risk) + penalty * (spent + slack - budget) ** 2

    best, energy = _enumerate_penalty(diagonal, coupling, offset, closed)
    chosen = best[:n]
    if sum(cost * bit for cost, bit in zip(costs, chosen)) > budget:
        raise RuntimeError('Portfolio QUBO minimizer exceeds the budget.')
    decoded = -sum(ret * bit for ret, bit in zip(returns, chosen)) + _quadratic_form(chosen, risk)
    if decoded != exact_cost:
        raise RuntimeError('Portfolio QUBO optimum does not match exhaustive search.')
    return {
        'available': True,
        'encoding': 'binary project choice with binary budget slack and a squared penalty, plus the quadratic risk term',
        'variables': n + bits,
        'penalty': penalty,
        'minimum_energy': energy,
        'decoded_cost': decoded,
        'matches_exact_cost': True,
        'solution': chosen,
        'execution': 'exhaustive classical evaluation, not a quantum processor',
    }


def solve_network(instance, seed, steps):
    balance, arcs = instance['balance'], instance['arcs']
    nodes = len(balance)
    source = next(i for i, value in enumerate(balance) if value > 0)
    sink = next(i for i, value in enumerate(balance) if value < 0)
    amount = balance[source]
    paths = _simple_paths(arcs, source, sink, nodes)

    def flow_cost(flow):
        if len(flow) != len(arcs) or any(not 0 <= flow[i] <= arcs[i][2] for i in range(len(arcs))):
            return None
        # balance > 0 means supply, so outflow minus inflow must equal balance.
        conserved = [0] * nodes
        for (u, v, _cap, _cost), qty in zip(arcs, flow):
            conserved[u] += qty
            conserved[v] -= qty
        if conserved != list(balance):
            return None
        return sum(qty * arc[3] for qty, arc in zip(flow, arcs))

    def successive():
        residual = [[] for _ in range(nodes)]

        def add(u, v, cap, cost, arc_index, forward):
            residual[u].append([v, cap, cost, 0, arc_index, forward])
            residual[v].append([u, 0, -cost, 0, arc_index, not forward])
            residual[u][-1][3] = len(residual[v]) - 1
            residual[v][-1][3] = len(residual[u]) - 1

        for index, (u, v, cap, cost) in enumerate(arcs):
            add(u, v, cap, cost, index, True)
        remaining = balance[:]
        flow = [0] * len(arcs)
        shipped = 0
        while shipped < amount:
            dist = [_INF] * nodes
            parent = [None] * nodes
            for node, value in enumerate(remaining):
                if value > 0:
                    dist[node] = 0
            for _ in range(nodes - 1):
                updated = False
                for u in range(nodes):
                    if dist[u] >= _INF:
                        continue
                    for edge_index, edge in enumerate(residual[u]):
                        if edge[1] <= 0:
                            continue
                        proposal = dist[u] + edge[2]
                        if proposal < dist[edge[0]]:
                            dist[edge[0]] = proposal
                            parent[edge[0]] = (u, edge_index)
                            updated = True
                if not updated:
                    break
            else:
                for u in range(nodes):
                    if dist[u] >= _INF:
                        continue
                    for edge in residual[u]:
                        if edge[1] > 0 and dist[u] + edge[2] < dist[edge[0]]:
                            raise RuntimeError('Min-cost flow found a negative residual cycle.')
            sinks = [i for i, value in enumerate(remaining) if value < 0 and dist[i] < _INF]
            if not sinks:
                raise RuntimeError('Supply cannot reach demand within arc capacities.')
            dest = min(sinks, key=lambda i: dist[i])
            path, node = [], dest
            while parent[node] is not None:
                u, edge_index = parent[node]
                path.append((u, edge_index))
                node = u
                if len(path) > nodes + 1:
                    raise RuntimeError('Residual path did not terminate.')
            if remaining[node] <= 0:
                raise RuntimeError('Shortest path did not start at a supply node.')
            augment = min(remaining[node], -remaining[dest])
            for u, edge_index in path:
                augment = min(augment, residual[u][edge_index][1])
            if augment <= 0:
                raise RuntimeError('Min-cost flow produced a zero augmentation.')
            for u, edge_index in path:
                edge = residual[u][edge_index]
                edge[1] -= augment
                residual[edge[0]][edge[3]][1] += augment
                if edge[5]:
                    flow[edge[4]] += augment
                else:
                    flow[edge[4]] -= augment
            remaining[node] -= augment
            remaining[dest] += augment
            shipped += augment
        cost = flow_cost(flow)
        if cost is None:
            raise RuntimeError('Successive shortest paths returned an infeasible flow.')
        return flow, cost

    def highs():
        c, equalities, lower, upper = [], [], [], []
        for _u, _v, cap, cost in arcs:
            c.append(cost)
            lower.append(0)
            upper.append(cap)
        for node in range(nodes):
            row = [0] * len(arcs)
            for index, (u, v, _cap, _cost) in enumerate(arcs):
                if u == node:
                    row[index] += 1
                if v == node:
                    row[index] -= 1
            equalities.append((row, balance[node]))
        values, fun = _highs_lp(c, lower, upper, equalities)
        flow = []
        for value in values:
            rounded = int(round(value))
            if abs(value - rounded) > 1e-5:
                raise RuntimeError('HiGHS network flow was not integer.')
            flow.append(rounded)
        cost = flow_cost(flow)
        if cost is None:
            raise RuntimeError('HiGHS network flow is infeasible after rounding.')
        _require_close(fun, cost, 'HiGHS network objective')
        return flow, cost

    ssp, ssp_runtime = _timed(successive)
    lp, lp_runtime = _timed(highs)
    _require_close(ssp[1], lp[1], 'Network certificates')

    def fewest():
        # Repeatedly augment one unit along the current fewest-hop residual path.
        caps = [arc[2] for arc in arcs]
        flow = [0] * len(arcs)
        for _ in range(amount):
            available = [path for path in paths if all(flow[index] < caps[index] for index in path)]
            if not available:
                raise RuntimeError('Fewest-hop augmentation ran out of residual paths.')
            path = min(available, key=lambda item: (len(item), _path_cost(arcs, item), item))
            for index in path:
                flow[index] += 1
        return flow

    greedy_solution, greedy_runtime = _timed(fewest)

    def assignment_cost(assign):
        flow = [0] * len(arcs)
        for path_index in assign:
            for arc_index in paths[path_index]:
                flow[arc_index] += 1
        return flow_cost(flow)

    def assignment_flow(assign):
        flow = [0] * len(arcs)
        for path_index in assign:
            for arc_index in paths[path_index]:
                flow[arc_index] += 1
        return flow

    start_path = min(paths, key=lambda path: (len(path), _path_cost(arcs, path)))
    if amount > min(arcs[index][2] for index in start_path):
        # Fall back to a cheapest path that can carry the whole supply, if one exists.
        carriers = [path for path in paths if min(arcs[index][2] for index in path) >= amount]
        if not carriers:
            raise RuntimeError('No single path carries the supply; annealing needs a path start.')
        start_path = min(carriers, key=lambda path: _path_cost(arcs, path))
    start_index = paths.index(start_path)
    start_assign = [start_index] * amount

    def neighbor(assign, rng):
        trial = assign[:]
        trial[int(rng.integers(0, amount))] = int(rng.integers(0, len(paths)))
        return trial

    annealed, anneal_runtime = _timed(lambda: _anneal(start_assign, assignment_cost, neighbor, steps, seed))
    return _package(
        'network', ssp[1], {'name': 'flow cost', 'sense': 'minimize', 'value': ssp[1]},
        [
            ('Successive shortest paths', 'exact', ssp[1], ssp[0], ssp_runtime),
            ('HiGHS LP', 'exact cross-check', lp[1], lp[0], lp_runtime),
            ('Fewest-hop augmentation', 'classical heuristic', flow_cost(greedy_solution), greedy_solution, greedy_runtime),
            ('Simulated annealing', 'classical heuristic', annealed[1], assignment_flow(annealed[0]), anneal_runtime),
        ],
        ['Successive shortest paths', 'HiGHS LP'],
        'One supply node, one demand node, and transshipment nodes. Arc solution entries are integer flows. This is not a model of a physical plant.',
        ['Fewest-hop sends one unit at a time along the shortest remaining hop path, ignoring cost until hops tie.',
         'Annealing assigns each supply unit to a simple path and rejects arc-capacity violations.',
         'Successive shortest paths uses Bellman-Ford on the residual graph and is cross-checked with HiGHS.'],
        None,
    )


def solve_routing(instance, seed, steps):
    distance = instance['distance']
    n = len(distance)

    def tour_cost(tour):
        if tour[0] != 0 or sorted(tour) != list(range(n)):
            return None
        total = sum(distance[tour[i]][tour[i + 1]] for i in range(n - 1))
        return total + distance[tour[-1]][tour[0]]

    def held_karp():
        size = 1 << n
        dp = [[_INF] * n for _ in range(size)]
        prev = [[-1] * n for _ in range(size)]
        dp[1][0] = 0
        for mask in range(size):
            for city in range(n):
                if (mask & (1 << city)) == 0 or dp[mask][city] >= _INF:
                    continue
                for nxt in range(n):
                    if mask & (1 << nxt):
                        continue
                    candidate = dp[mask][city] + distance[city][nxt]
                    updated = mask | (1 << nxt)
                    if candidate < dp[updated][nxt]:
                        dp[updated][nxt] = candidate
                        prev[updated][nxt] = city
        full = size - 1
        end = min(range(1, n), key=lambda city: dp[full][city] + distance[city][0])
        best = dp[full][end] + distance[end][0]
        order, mask, node = [], full, end
        while True:
            order.append(node)
            if node == 0:
                break
            parent = prev[mask][node]
            mask &= ~(1 << node)
            node = parent
        order.reverse()
        if tour_cost(order) != best:
            raise RuntimeError('Held-Karp tour reconstruction does not match its length.')
        return order, best

    (exact, exact_cost), exact_runtime = _timed(held_karp)

    def nearest():
        seen, tour = {0}, [0]
        while len(tour) < n:
            city = tour[-1]
            nxt = min((j for j in range(n) if j not in seen), key=lambda j: (distance[city][j], j))
            tour.append(nxt)
            seen.add(nxt)
        return tour

    greedy_solution, greedy_runtime = _timed(nearest)

    def neighbor(tour, rng):
        i, k = sorted(int(v) for v in rng.choice(range(1, n), size=2, replace=False))
        return tour[:i] + tour[i:k + 1][::-1] + tour[k + 1:]

    annealed, anneal_runtime = _timed(lambda: _anneal(greedy_solution, tour_cost, neighbor, steps, seed))
    return _package(
        'routing', exact_cost, {'name': 'tour length', 'sense': 'minimize', 'value': exact_cost},
        [
            ('Held-Karp', 'exact', exact_cost, exact, exact_runtime),
            ('Nearest neighbor', 'classical heuristic', tour_cost(greedy_solution), greedy_solution, greedy_runtime),
            ('Simulated annealing', 'classical heuristic', annealed[1], annealed[0], anneal_runtime),
        ],
        ['Held-Karp'],
        'Symmetric TSP on at most 8 cities. The tour starts at city 0 and the length includes the return. This is not capacitated vehicle routing.',
        ['Nearest neighbor always extends to the closest unvisited city, breaking ties toward the lower index.',
         'Annealing proposes a 2-opt reversal. Held-Karp is an exhaustive DP over subsets.'],
        None,
    )


SOLVERS = {
    'cost': solve_cost,
    'supply': solve_supply,
    'inventory': solve_inventory,
    'transportation': solve_transportation,
    'warehouse': solve_warehouse,
    'production': solve_production,
    'allocation': solve_allocation,
    'finance': solve_finance,
    'network': solve_network,
    'routing': solve_routing,
}


def _package(problem, exact_cost, natural, rows, methods, objective, notes, quantum):
    solvers = [_row(algorithm, family, cost, exact_cost, solution, runtime)
               for algorithm, family, cost, solution, runtime in rows]
    difference = 0.0
    if len(methods) == 2:
        certified = [row for row in solvers if row['algorithm'] in methods]
        difference = abs(float(certified[0]['objective']) - float(certified[1]['objective']))
        if difference > 1e-5:
            raise RuntimeError('Certified methods did not agree.')
    return {
        'problem': problem,
        'exact_cost': int(exact_cost) if float(exact_cost).is_integer() else float(exact_cost),
        'natural_objective': natural,
        'solvers': solvers,
        'methods': methods,
        'max_abs_difference': difference,
        'objective': objective,
        'notes': notes,
        'quantum_formulation': quantum or {
            'available': False,
            'reason': 'This model stays an LP, MILP, DP or permutation problem. No compact QUBO is claimed.',
            'execution': 'not run',
        },
    }


def run_business(config: BusinessRequest) -> dict:
    started = time.perf_counter()
    config = BusinessRequest.model_validate(config.model_dump())
    solved = SOLVERS[config.problem](config.instance, config.seed, config.shots)
    limitations = [
        'Classical CPU optimization of a synthetic or caller-supplied instance. No quantum processor was used.',
        'Optimality gaps are heuristic minimized-cost minus the certified minimum, divided by max(|certified minimum|, 1) for the relative gap.',
        'A zero gap means that heuristic matched the certificate on this instance. It is not a general performance claim.',
        'shots counts simulated-annealing proposals, not quantum measurements.',
        'Quantum Cost Intelligence and ChainMind are not imported, queried, or shipped data. See docs/integrations/chainmind-qci.md.',
        'No quantum advantage is claimed or measured.',
        solved['objective'],
        *solved['notes'],
    ]
    if config.problem == 'finance':
        limitations.append('The portfolio demo is not investment advice and uses no market data.')
    return {
        'kind': 'business',
        'schema_version': SCHEMA_VERSION,
        'problem': config.problem,
        'objective_sense': 'minimize',
        'exact_optimum': solved['exact_cost'],
        'natural_objective': solved['natural_objective'],
        'qubits': 0,
        'shots': config.shots,
        'seed': config.seed,
        'instance': config.instance,
        'solvers': solved['solvers'],
        'classical_agreement': {
            'methods': solved['methods'],
            'certified': True,
            'max_abs_difference': solved['max_abs_difference'],
        },
        'quantum_formulation': solved['quantum_formulation'],
        'integration': {
            'schema': SCHEMA_VERSION,
            'consumers': ['Quantum Cost Intelligence', 'ChainMind'],
            'coupling': 'JSON job interface only. Those projects are not imported or contacted.',
        },
        'model': {
            'name': config.problem,
            'objective': solved['objective'],
            'references': [
                'Huangfu and Hall, Mathematical Programming Computation 10, 119–142 (2018), via SciPy HiGHS.',
                'Google OR-Tools CP-SAT, https://developers.google.com/optimization/cp/cp_solver.',
                'Kirkpatrick, Gelatt, and Vecchi, Science 220, 671–680 (1983).',
                'Held and Karp, Journal of the Society for Industrial and Applied Mathematics 10, 196–210 (1962).',
                'Wagner and Whitin, Management Science 5, 89–96 (1958), for the inventory recursion’s lot-sizing lineage.',
                'Ahuja, Magnanti, and Orlin, Network Flows (Prentice Hall, 1993), successive shortest paths.',
            ],
        },
        'versions': {
            'numpy': np.__version__,
            'scipy': importlib.metadata.version('scipy'),
            'ortools': importlib.metadata.version('ortools'),
        },
        'limitations': limitations,
        'runtime_s': time.perf_counter() - started,
    }
