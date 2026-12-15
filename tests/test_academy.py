import pytest
from backend.academy import Inputs,LESSONS,run
from test_api import client,wait_for


@pytest.mark.parametrize('i,answer',list(enumerate([.25,.5,2,.5,9,.25,'H q0\nCX q0,q1','H q0\nZ q0\nH q0'])))
def test_grade(i,answer):
    args=dict(prediction=answer) if i<6 else dict(assembly=answer)
    c=Inputs(lesson=list(LESSONS)[i],**args)
    assert run(c)['metrics']['grade']=='Passed'
    assert run(Inputs(lesson=c.lesson))['metrics']['grade']=='Try again'


def test_saved_progress(client):
    j=client.post('/api/jobs',json=dict(kind='lab',config=dict(lab='academy',inputs=dict(prediction=.25)))).json()
    assert wait_for(client,j['id'])['status']=='completed'
    assert client.get('/api/academy').json()==[next(iter(LESSONS))]
