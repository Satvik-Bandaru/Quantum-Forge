"""Validated plug-in boundary for local scientific workbenches."""
import csv
import io
import json
import time
from fastapi import Response
from pydantic import model_validator
from .models import StrictModel
from .science import versions
from . import symbolic, space, academy, molecules, network, business, hardware, fock, dynamic, correction, learning

MODULES = [symbolic, space, academy, molecules, network, business, hardware, fock, dynamic, correction, learning]
LABS = {m.__name__.split('.')[-1]:m for m in MODULES}


class Lab(StrictModel):
    lab: str
    inputs: dict

    @model_validator(mode='after')
    def validate_inputs(self):
        if self.lab not in LABS:
            raise ValueError('Unknown local laboratory.')
        self.inputs = LABS[self.lab].Inputs(**self.inputs).model_dump(mode='json')
        return self


def catalog():
    return [dict(id=k, title=m.TITLE, lessons=getattr(m,"LESSONS",None), description=m.DESCRIPTION, presets={
        label:m.Inputs(**preset).model_dump(mode='json') for label, preset in m.PRESETS.items()
    }, fields=m.Inputs.model_json_schema()['properties']) for k,m in LABS.items()]


def execute(config):
    module = LABS[config.lab]
    started = time.perf_counter()
    result = module.run(module.Inputs(**config.inputs))
    result.update(kind='lab', title=module.TITLE, backend='Local CPU', versions=versions(),
                  runtime_s=time.perf_counter()-started)
    json.dumps(result, allow_nan=False)
    return result


def lab_csv(run):
    result = run.get('result') or {}
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(['id','lab','table','row','values_json','inputs','versions'])
    tables = {'Metrics':[result.get('metrics',{})], **result.get('tables',{})}
    for name, rows in tables.items():
        for index,row in enumerate(rows):
            writer.writerow([run['id'], run['config']['lab'], name, index, json.dumps(row),
                             json.dumps(run['config']['inputs']) if index==0 else '',
                             json.dumps(result.get('versions')) if index==0 else ''])
    return Response(out.getvalue(),media_type='text/csv',headers={
        'Content-Disposition':f'attachment; filename="lab-{run["id"]}.csv"'})
