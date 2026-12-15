"""Small factorial designs over existing simulator inputs, with resumable trials."""
import csv
import hashlib
import html
import io
import itertools
import json
import math
import statistics
import time
import sys
import numpy as np
from typing import Annotated

from pydantic import Field, model_validator

from .models import StrictModel, CircuitRequest, OptimizationRequest, MAX_SHOTS
from .experiments import ExperimentRequest, run_experiment
from .physics import PhysicsRequest, run_physics
from .photonics import PhotonicsRequest, run_photonics
from .photons import PhotonRequest, run_photons
from .qubo import QuboRequest, run_qubo
from .science import run_circuit, run_optimization
from .machine import MachineRequest, run_machine


def provenance(result):
    return {**result['versions'], 'python':sys.version.split()[0],
            'numpy':np.__version__, 'study_schema':'1'}

ENGINES = {
    'photons': (PhotonRequest, run_photons),
    'physics': (PhysicsRequest, run_physics),
    'photonics': (PhotonicsRequest, run_photonics),
    'experiment': (ExperimentRequest, run_experiment),
    'circuit': (CircuitRequest, run_circuit),
    'machine': (MachineRequest, run_machine),
    'optimization': (OptimizationRequest, run_optimization),
    'qubo': (QuboRequest, run_qubo),
}
Seed = Annotated[int, Field(strict=True, ge=0, lt=2**31)]
Axis = Annotated[list[float | int], Field(min_length=1, max_length=24)]
Name = Annotated[str, Field(min_length=1, max_length=80, pattern=r'^[\p{L}\p{N}][\p{L}\p{N} ._()−-]*$')]


class Study(StrictModel):
    project: Name
    title: Name
    methodology: str = Field(min_length=1, max_length=1200)
    engine: str
    base: dict = Field(default_factory=dict)
    axes: dict[str, Axis] = Field(max_length=4)
    seeds: list[Seed] = Field(min_length=1, max_length=16)
    repeats: int = Field(default=1, ge=1, le=8, strict=True)

    def design(self):
        schema = ENGINES[self.engine][0]
        for values in itertools.product(*self.axes.values()):
            point = dict(zip(self.axes, values))
            for seed in self.seeds:
                for repeat in range(self.repeats):
                    inputs = schema(**{**self.base, **point, 'seed': seed + repeat})
                    yield point, seed, repeat, inputs

    @model_validator(mode='after')
    def check_grid(self):
        if self.engine not in ENGINES or not self.methodology.strip():
            raise ValueError('Select an existing engine and describe the method.')
        n = len(self.seeds) * self.repeats
        if n * math.prod(map(len, self.axes.values())) > 96:
            raise ValueError('Use at most 96 trials including all repeats.')
        effective = {s + r for s in self.seeds for r in range(self.repeats)}
        if len(effective) != n or max(effective) >= 2**31:
            raise ValueError('Seed ranges must be disjoint and fit 31 bits.')
        for field, values in self.axes.items():
            if field == 'seed' or len(set(values)) != len(values):
                raise ValueError('Use distinct axis values. Enter seeds separately.')
        first = None
        for _, _, _, inputs in self.design():
            if first is None:
                first = inputs
            if inputs.shots > MAX_SHOTS:
                raise ValueError('Configured shot limit exceeded.')
            if any(type(getattr(inputs, key, None)) not in (int, float) for key in self.axes):
                raise ValueError('Axes must correspond to numeric inputs.')
        # Persist simulator defaults as well as explicit inputs for portable replay.
        self.base=first.model_dump(mode='json',exclude={'seed',*self.axes})
        return self


def measures(result):
    """Keep scalar outcomes only. Never replace missing objectives with zero."""
    values = {k: v for k, v in result.get('metrics', {}).items() if type(v) in (float, int)}
    kind = result['kind']
    if kind == 'photons':
        values['center_frequency'] = result['series'][40]['frequency']
    elif kind == 'physics':
        values['final_sampled_p1'] = result['series'][-1]['sampled_p1']
    elif kind in ('circuit', 'experiment', 'machine'):
        values['all_zero_frequency'] = result['counts'].get('0'*result['qubits'], 0)/result['shots']
        values['ideal_all_zero'] = result['probabilities'][0]
    elif kind in ('optimization', 'qubo'):
        for solver in result['solvers']:
            label = solver['algorithm'] + ' #' + str(solver.get('repetition', 1))
            for field in ['objective', 'gap', 'quality', 'energy', 'runtime_s']:
                if solver.get(field) is not None:
                    values[label + ' ' + field] = solver[field]
    values['runtime_s'] = result['runtime_s']
    return values


def summarize(rows):
    groups = {}
    for row in rows:
        key = tuple(row['point'].items())
        group = groups.setdefault(key, {})
        for name, value in row['values'].items():
            group.setdefault(name, []).append(value)
    summary = []
    for point, group in groups.items():
        for metric, values in group.items():
            n = len(values)
            sd = statistics.stdev(values) if n > 1 else None
            summary.append(dict(point=dict(point), metric=metric, n=n,
                                mean=statistics.fmean(values), sd=sd,
                                sem=sd/math.sqrt(n) if n > 1 else None))
    return summary


def run_study(config, checkpoint, previous=None):
    started = time.perf_counter()
    rows = list(previous or [])
    trials = list(config.design())
    if len(rows)>len(trials):
        raise ValueError("Checkpoint exceeds the current design.")
    runner = ENGINES[config.engine][1]
    for index, (point, seed, repeat, inputs) in enumerate(trials):
        actual = inputs.model_dump()
        digest = hashlib.sha256(json.dumps(actual, sort_keys=True).encode()).hexdigest()
        if index < len(rows):
            if rows[index]['sha256'] != digest:
                raise ValueError('Saved trial configuration has changed. Start a fresh study.')
            continue
        result = runner(inputs)
        rows.append(dict(point=point, base_seed=seed, repeat=repeat+1, seed=inputs.seed,
                         values=measures(result), versions=provenance(result), sha256=digest))
        checkpoint(rows, len(trials))
    return dict(kind='study', backend='Local factorial sweep', rows=rows,
                summary=summarize(rows), runtime_s=time.perf_counter()-started,
                normalized_base=trials[0][-1].model_dump(),
                versions=rows[-1]['versions'], limitations=[
                    'SD and SEM describe variation across distinct seeds at each point. Missing values are excluded.',
                    'Points share random seeds. Comparisons are descriptive, not independent significance tests.',
                    'Runtime includes current worker computation and checkpoint overhead. No hardware is used.'])


def report(run, fmt):
    from fastapi.responses import Response
    result = run.get('result') or {}
    rows = result.get('rows', [])
    config = run['config']
    if fmt == 'csv':
        stream = io.StringIO()
        writer = csv.writer(stream)
        writer.writerow(['id','project','title','point','seed','repeat','metric','value',
                         'n','mean','sd','sem','versions','sha256','design'])
        stats = {(tuple(s['point'].items()), s['metric']):s for s in summarize(rows)}
        for row in rows:
            for name, value in row['values'].items():
                stat = stats[tuple(row['point'].items()), name]
                writer.writerow([run['id'], config['project'], config['title'], json.dumps(row['point']),
                                 row['seed'], row['repeat'], name, value, stat['n'], stat['mean'],
                                 stat['sd'], stat['sem'], json.dumps(row['versions']), row['sha256'],
                                 json.dumps(config)])
        text, mime = stream.getvalue(), 'text/csv'
    else:
        title = config['project'] + ' / ' + config['title']
        body = [run['status'] + ' · ' + run['created_at'] + ' · ' + run['id'],
                'Design and methodology', json.dumps(config, indent=2, ensure_ascii=False),
                'Across-seed estimates (sample SD, SEM = SD / sqrt(n), null when n < 2)',
                'Point | Measure | n | Mean | SD | SEM']
        body.extend(' | '.join(str(s[k]) for k in ('point','metric','n','mean','sd','sem'))
                    for s in summarize(rows))
        body.extend(result.get('limitations', []))
        body.extend(['Trial evidence and software versions', json.dumps(rows, indent=2)])
        content = '\n'.join(body)
        if fmt == 'html':
            text = ('<!doctype html><meta charset="utf-8"><title>Experiment report</title>'
                    '<style>body{font:16px system-ui;margin:4%}pre{white-space:pre-wrap}</style>'
                    '<h1>'+html.escape(title)+'</h1><pre>'+html.escape(content)+'</pre>')
            mime = 'text/html'
        else:
            text = '# '+title+'\n\n'+'\n'.join('    '+line for line in content.splitlines())
            mime = 'text/markdown'
    return Response(text, media_type=mime, headers={
        'Content-Disposition': f'attachment; filename="study-{run["id"]}.{fmt}"'})
