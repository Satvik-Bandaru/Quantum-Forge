import itertools
import pytest
from backend.symbolic import Inputs, PRESETS, run, encode, verify
from backend.workbench import catalog
from test_api import client, wait_for


@pytest.mark.parametrize('preset',PRESETS)
def test_penalty(preset):
    c=Inputs(**PRESETS[preset])
    keys,q,offset,penalty=encode(c)
    candidates=[]
    for b in itertools.product([0,1],repeat=len(q)):
        valid,cost=verify(c,dict(zip(keys,b)))
        encoded=b@q@b+offset
        assert valid or encoded>=cost+penalty
        candidates.append((encoded,cost,valid))
    assert min(candidates)[0]==min(cost for _,cost,valid in candidates if valid)


def test_larger_classical_model():
    result=run(Inputs(objective={f'x{i}':-1 for i in range(20)},constraints=[]))
    assert result['metrics']['optimum']==-20
    assert {r['solver'] for r in result['tables']['Solver comparison']}=={'Annealing','CP-SAT'}


def test_real_assignment(client):
    lab=next(x for x in catalog() if x['id']=='symbolic')
    config={'lab':'symbolic','inputs':lab['presets']['Assignment']}
    resp=client.post('/api/jobs',json=dict(kind='lab',config=config))
    job=wait_for(client,resp.json()['id'])
    assert job['status']=='completed',job['error']
    assert job['result']['metrics']['optimum']==3
    assert len(job['result']['tables']['Original constraint checks'])==8
    assert 'QAOA' in client.get('/api/history/'+job['id']+'/export?format=csv').text
