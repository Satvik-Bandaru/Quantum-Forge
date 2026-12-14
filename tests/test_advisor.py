import pytest
from test_api import client, wait_for
from backend.advisor import retrieve
from backend.studies import Study


def test_evidence_and_replay(client):
    j=client.post('/api/jobs',json=dict(kind='photons',config={'experiment':'hom','contrast':.75})).json()
    wait_for(client,j['id'])
    a=client.post('/api/advisor',json=dict(question='Explain HOM overlap interference',run=j['id'])).json()
    assert 'coincidence' in a['note'] and 'visibility = 0.75' in a['evidence']
    assert Study(**a['design']).base['contrast']==.75
    assert a['generated'] is None and len(client.get('/api/history').json())==1
    assert client.post('/api/advisor',json=dict(question='debug',run='missing')).status_code==404


def test_reference(client,monkeypatch):
    assert 'QAOA' in retrieve('explain qaoa')
    monkeypatch.delenv('QF_LOCAL_MODEL',raising=False)
    req=dict(question='Bell',language_model=True)
    assert client.post('/api/advisor',json=req).status_code==409
    monkeypatch.setattr('backend.advisor.explain',lambda q,notes: 'model '+q)
    assert client.post('/api/advisor',json=req).json()['generated']=='model Bell'
