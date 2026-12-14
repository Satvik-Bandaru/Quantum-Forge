"""Independent checks for the classical business demos.

Hand optima below were derived outside the solver implementations. Dynamic
programs and exhaustive searches in this file are separate from backend.business.
"""
import csv
import io
import itertools

import pytest

from backend.business import PROBLEMS, BusinessRequest, run_business
from test_api import client, wait_for


def _solve(problem, instance, seed=1, shots=50):
    return run_business(BusinessRequest(problem=problem, seed=seed, shots=shots, instance=instance))


def _method(result, algorithm):
    return next(row for row in result['solvers'] if row['algorithm'] == algorithm)


def _gaps_match(result):
    exact = result['exact_optimum']
    for row in result['solvers']:
        absolute = row['objective'] - exact
        assert absolute >= -1e-9
        assert row['absolute_gap'] == pytest.approx(max(0.0, absolute), abs=1e-6)
        assert row['relative_gap'] == pytest.approx(row['absolute_gap'] / max(abs(exact), 1.0), abs=1e-6)
        assert row['feasible'] is True
        assert row['family'] in ('exact', 'exact cross-check', 'classical heuristic')
    assert result['qubits'] == 0
    assert result['schema_version'] == 'business.v1'
    assert result['classical_agreement']['certified'] is True
    assert 'quantum processor' in ' '.join(result['limitations']).lower() or any(
        'not a quantum processor' in text or 'No quantum processor' in text for text in result['limitations']
    )
    assert result['integration']['coupling'].startswith('JSON job interface only')


def test_product_mix_profit_and_greedy_gap():
    result = _solve('cost', {'profit': [5, 4], 'usage': [[1, 1], [2, 1]], 'limits': [6, 8]})
    assert result['exact_optimum'] == -26
    assert result['natural_objective'] == {'name': 'profit', 'sense': 'maximize', 'value': 26}
    greedy = _method(result, 'Unit-profit greedy')
    assert greedy['solution'] == [4, 0]
    assert greedy['objective'] == -20
    assert greedy['absolute_gap'] == pytest.approx(6)
    _gaps_match(result)


def test_supplier_selection_fixed_cost_gap():
    result = _solve('supply', {
        'capacities': [4, 6, 8], 'fixed_costs': [10, 20, 15], 'unit_costs': [5, 3, 4], 'demand': 10,
    })
    # Eight units from the cap-8 supplier plus two from the cap-4 supplier: 15+10+32+10 = 67.
    assert result['exact_optimum'] == 67
    assert _method(result, 'Cheapest-unit supplier fill')['objective'] == 69
    assert _method(result, 'Cheapest-unit supplier fill')['absolute_gap'] == pytest.approx(2)
    _gaps_match(result)


def test_inventory_lot_for_lot_is_not_always_optimal():
    # Order 2 then 0 costs 5 + 2 + 1 holding = 8. Ordering each period costs 12.
    result = _solve('inventory', {'demand': [1, 1], 'setup': 5, 'unit': 1, 'holding': 1})
    assert result['exact_optimum'] == 8
    assert result['solvers'][0]['solution'] == [2, 0]
    lot = _method(result, 'Lot-for-lot')
    assert lot['solution'] == [1, 1]
    assert lot['objective'] == 12
    assert lot['absolute_gap'] == pytest.approx(4)
    _gaps_match(result)


def _brute_transport(supply, demand, cost):
    best = None
    for x00 in range(supply[0] + 1):
        for x01 in range(supply[0] - x00 + 1):
            x02 = supply[0] - x00 - x01 if len(demand) == 3 else None
            if len(demand) == 2:
                table = [[x00, supply[0] - x00], [demand[0] - x00, demand[1] - (supply[0] - x00)]]
                if any(value < 0 for row in table for value in row):
                    continue
                if sum(table[1]) != supply[1]:
                    continue
                total = sum(table[i][j] * cost[i][j] for i in range(2) for j in range(2))
            else:
                if x02 < 0:
                    continue
                # Second source fills the residual demand.
                residual = [demand[0] - x00, demand[1] - x01, demand[2] - x02]
                if any(value < 0 for value in residual) or sum(residual) != supply[1]:
                    continue
                table = [[x00, x01, x02], residual]
                total = sum(table[i][j] * cost[i][j] for i in range(2) for j in range(3))
            if best is None or total < best:
                best = total
    return best


def test_transportation_matches_independent_enumeration():
    instance = {'supply': [5, 4], 'demand': [3, 6], 'cost': [[2, 3], [4, 1]]}
    result = _solve('transportation', instance)
    assert result['exact_optimum'] == 16
    assert result['exact_optimum'] == _brute_transport(instance['supply'], instance['demand'], instance['cost'])
    assert _method(result, 'HiGHS LP')['solution'] == [3, 2, 0, 4]
    _gaps_match(result)


def test_two_dock_lpt_gap():
    processing = [6, 6, 5, 4, 3]
    result = _solve('warehouse', {'processing': processing})
    # Partition {6,6} and {5,4,3} has makespan 12.
    # LPT ties go to dock 0, then the lighter dock: loads end at 11 and 13.
    assert result['exact_optimum'] == 12
    assert _method(result, 'Longest-processing-time list')['objective'] == 13
    assert _method(result, 'Longest-processing-time list')['absolute_gap'] == pytest.approx(1)
    _gaps_match(result)


def test_single_machine_weighted_tardiness():
    # Hand enumeration: sequence 1,0,2 finishes at 2,3,5 and costs 0 + 1 + 1 = 2.
    result = _solve('production', {'jobs': [[1, 2, 1], [2, 2, 4], [2, 4, 1]]})
    assert result['exact_optimum'] == 2
    assert _method(result, 'Exhaustive permutation search')['solution'] == [1, 0, 2]
    assert _method(result, 'Earliest due date')['solution'] == [0, 1, 2]
    assert _method(result, 'Earliest due date')['objective'] == 5
    _gaps_match(result)


def test_knapsack_density_gap_and_classical_qubo():
    result = _solve('allocation', {'weights': [2, 3, 3], 'values': [3, 4, 4], 'capacity': 6})
    assert result['exact_optimum'] == -8
    assert result['natural_objective']['value'] == 8
    greedy = _method(result, 'Value-density greedy')
    assert greedy['solution'] == [1, 1, 0]
    assert greedy['objective'] == -7
    quantum = result['quantum_formulation']
    assert quantum['available'] is True
    assert quantum['matches_exact_cost'] is True
    assert quantum['decoded_cost'] == -8
    assert quantum['variables'] == 6
    assert quantum['execution'] == 'exhaustive classical evaluation, not a quantum processor'
    _gaps_match(result)


def test_portfolio_risk_penalty_is_not_financial_advice():
    result = _solve('finance', {
        'costs': [1, 1], 'returns': [5, 5], 'budget': 2, 'risk': [[0, 5], [5, 0]],
    })
    assert result['exact_optimum'] == -5
    assert _method(result, 'Return-per-cost greedy')['objective'] == 0
    assert _method(result, 'Return-per-cost greedy')['absolute_gap'] == pytest.approx(5)
    assert result['quantum_formulation']['matches_exact_cost'] is True
    assert any('not investment advice' in item for item in result['limitations'])
    _gaps_match(result)


def test_min_cost_flow_fewest_hop_gap():
    result = _solve('network', {
        'balance': [5, 0, -5],
        'arcs': [[0, 1, 5, 1], [1, 2, 5, 1], [0, 2, 5, 10]],
    })
    assert result['exact_optimum'] == 10
    assert _method(result, 'Successive shortest paths')['objective'] == 10
    assert _method(result, 'HiGHS LP')['objective'] == 10
    fewest = _method(result, 'Fewest-hop augmentation')
    assert fewest['objective'] == 50
    assert fewest['absolute_gap'] == pytest.approx(40)
    _gaps_match(result)


def test_tsp_held_karp_matches_tour_enumeration():
    distance = [[0, 1, 2, 1], [1, 0, 1, 2], [2, 1, 0, 1], [1, 2, 1, 0]]
    result = _solve('routing', {'distance': distance})
    best = min(
        sum(distance[tour[i]][tour[i + 1]] for i in range(3)) + distance[tour[3]][tour[0]]
        for tour in ((0,) + perm for perm in itertools.permutations(range(1, 4)))
    )
    assert result['exact_optimum'] == 4
    assert result['exact_optimum'] == best
    assert _method(result, 'Held-Karp')['solution'][0] == 0
    _gaps_match(result)


@pytest.mark.parametrize('problem', PROBLEMS)
def test_generated_instances_are_certified_and_reproducible(problem):
    first = run_business(BusinessRequest(problem=problem, seed=42, shots=50))
    second = run_business(BusinessRequest(problem=problem, seed=42, shots=50))
    assert first['exact_optimum'] == second['exact_optimum']
    assert [row['objective'] for row in first['solvers']] == [row['objective'] for row in second['solvers']]
    assert first['instance'] == second['instance']
    _gaps_match(first)
    if problem == 'network':
        assert first['exact_optimum'] == 8
        assert _method(first, 'Fewest-hop augmentation')['objective'] == 40


def test_generated_transport_matches_brute_force():
    result = run_business(BusinessRequest(problem='transportation', seed=3, shots=50))
    instance = result['instance']
    assert result['exact_optimum'] == _brute_transport(instance['supply'], instance['demand'], instance['cost'])


def test_invalid_instances_are_rejected_before_a_result():
    with pytest.raises(ValueError):
        BusinessRequest(problem='transportation', instance={
            'supply': [1, 1], 'demand': [1, 2], 'cost': [[1, 1], [1, 1]],
        })
    with pytest.raises(ValueError):
        BusinessRequest(problem='supply', instance={
            'capacities': [1, 1], 'fixed_costs': [0, 0], 'unit_costs': [1, 1], 'demand': 5,
        })
    with pytest.raises(ValueError):
        BusinessRequest(problem='network', instance={'balance': [1, -1], 'arcs': [[0, 0, 1, 1]]})
    with pytest.raises(ValueError):
        BusinessRequest(problem='cost', instance={'profit': [1, True], 'usage': [[1, 1]], 'limits': [2]})
    with pytest.raises(ValueError):
        BusinessRequest(problem='routing', instance={'distance': [[0, 1], [1, 0]], 'code': 'import os'})


def test_business_job_history_and_csv_keep_the_certificate(client):
    instance = {'supply': [5, 4], 'demand': [3, 6], 'cost': [[2, 3], [4, 1]]}
    started = client.post('/api/jobs', json={
        'kind': 'business', 'config': {'problem': 'transportation', 'seed': 5, 'shots': 50, 'instance': instance},
    })
    assert started.status_code == 202, started.text
    run = wait_for(client, started.json()['id'])
    assert run['status'] == 'completed', run
    assert run['result']['exact_optimum'] == 16
    assert client.get('/api/history').json()[0]['summary']['exact_optimum'] == 16
    loaded = client.get('/api/history/' + run['id'])
    assert loaded.status_code == 200
    assert loaded.json()['result']['solvers'][0]['objective'] == 16
    rows = list(csv.DictReader(io.StringIO(client.get(f"/api/history/{run['id']}/export?format=csv").text)))
    assert {row['algorithm'] for row in rows} == {solver['algorithm'] for solver in run['result']['solvers']}
    exact = next(row for row in rows if row['family'] == 'exact')
    assert float(exact['objective']) == 16
    assert float(exact['absolute_gap']) == 0
    rejected = client.post('/api/jobs', json={'kind': 'business', 'config': {'problem': 'not-a-problem'}})
    assert rejected.status_code == 422
    assert [item['id'] for item in client.get('/api/history').json()] == [run['id']]
