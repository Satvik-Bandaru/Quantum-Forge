import csv
import io
import math

import pytest

from backend.studies import Study, run_study, summarize
from test_api import client, wait_for

DESIGN = dict(project='Visibility', title='Coupler scan', methodology='Check <script> & noise',
              engine='photons', base={'experiment':'hom'}, axes={'contrast':[0,1], 'transmission':[.5,1]},
              seeds=[42,100], repeats=2)


def test_factorial_reference():
    rows = run_study(Study(**DESIGN),lambda *_: None)['rows']
    assert len(rows) == 16
    assert [r['seed'] for r in rows[:4]] == [42,43,100,101]
    for row in rows:
        t = row['point']['transmission']
        target = (2*t-1)**2 if row['point']['contrast'] else t*t+(1-t)**2
        assert row['values']['minimum'] == pytest.approx(target)
    sample = summarize([{'point':{}, 'values':{'m':v}} for v in [1,3]])[0]
    assert sample['sd'] == pytest.approx(math.sqrt(2))
    assert sample['sem'] == pytest.approx(1)
    assert summarize(rows[:1])[0]['sem'] is None


@pytest.mark.parametrize('bad',[dict(seeds=[1,2]),dict(axes={'seed':[0]}),dict(axes={'contrast':[1.1]}),
                               dict(axes={'contrast':[1,1]}),dict(repeats=8,seeds=[1,10,20,30])])
def test_reject_grid(client,bad):
    assert client.post('/api/jobs',json={'kind':'study','config':{**DESIGN,**bad}}).status_code==422


def test_study_resume_and_reports(client):
    design = Study(**DESIGN)
    prefix = run_study(design,lambda *_: None)['rows'][:3]
    store = client.app.state.store
    store.insert(dict(id='partial',kind='study',status='interrupted',config=DESIGN,
                      result={'kind':'study','rows':prefix}))
    response = client.post('/api/studies/partial/resume')
    job = wait_for(client,response.json()['id'])
    assert job['status']=='completed', job['error']
    assert job['result']['rows'][:3]==prefix
    assert len(job['result']['rows'])==16
    assert store.get('partial')['status']=='interrupted'
    url='/api/history/'+job['id']+'/export?format='
    assert client.get(url+'json').json()==job
    assert '<script>' not in client.get(url+'html').text
    assert 'Coupler scan' in client.get(url+'md').text
    rows=list(csv.DictReader(io.StringIO(client.get(url+'csv').text)))
    assert len([r for r in rows if r['metric']=='center_frequency'])==16
    assert client.post('/api/studies/'+job['id']+'/resume').status_code==409


@pytest.mark.parametrize('engine,base', [('physics',{}), ('photonics',{}), ('circuit',{}),
    ('machine',{}), ('experiment',{}), ('optimization',{'iterations':8}), ('qubo',{'matrix':[[1,0],[0,1]],'iterations':6})])
def test_scalar_results(engine,base):
    config=Study(**{**DESIGN,'base':base,'axes':{},'seeds':[12],'repeats':1,'engine':engine})
    assert len(run_study(config,lambda *_:None)['summary'])>1


def test_real_cancel_resume_from_worker(client):
    import time
    design={**DESIGN,'seeds':list(range(12)),'repeats':1}
    job=client.post('/api/jobs',json=dict(kind='study',config=design)).json()
    deadline=time.monotonic()+25
    while time.monotonic()<deadline:
        progress=client.get('/api/jobs/'+job['id']).json()
        if progress['result']:
            break
        time.sleep(.05)
    assert progress['status']=='running'
    partial=client.delete('/api/jobs/'+job['id']).json()
    assert partial['status']=='cancelled'
    saved=partial['result']['rows']
    assert 0<len(saved)<48
    assert client.get('/api/history').status_code==200
    resumed=client.post('/api/studies/'+job['id']+'/resume').json()
    complete=wait_for(client,resumed['id'])
    assert complete['result']['rows'][:len(saved)]==saved
    assert len(complete['result']['rows'])==48
    assert complete['resumed_from']==job['id']
    assert client.get('/api/jobs/'+job['id']).json()==partial


def test_portable_design_validation(client):
    checked=client.post('/api/studies/validate',json=DESIGN).json()
    assert 'shots' in checked['base']
    assert client.post('/api/studies/validate',json=checked).json()==checked
    assert client.get('/api/history').json()==[]
