import io
import json
from unittest.mock import Mock
import pytest
from backend.provider import ACTION,BELL,Command,perform
from test_api import client


def test_off(client,monkeypatch):
    monkeypatch.delenv('QF_BRAKET',raising=False)
    assert client.post('/api/provider',json={'operation':'discover'}).status_code==403
    headers={'Origin':'http://localhost','Host':'localhost','X-QF-Provider':'braket'}
    assert 'disabled' in client.post('/api/provider',headers=headers,json={'operation':'discover'}).text
    monkeypatch.setenv('QF_BRAKET','1')
    monkeypatch.setattr('backend.provider.perform',Mock(side_effect=RuntimeError('sensitive detail')))
    response=client.post('/api/provider',headers=headers,json={'operation':'discover'})
    assert response.status_code==502 and 'sensitive' not in response.text
    headers['Origin']='http://localhost:9000'
    assert client.post('/api/provider',headers=headers,json={'operation':'discover'}).status_code==403


def test_provider_mock(monkeypatch):
    device='arn:aws:braket:region::device/test'
    task='arn:aws:braket:region:example:quantum-task/test'
    mock=Mock()
    mock.search_devices.return_value=dict(devices=[dict(deviceArn=device,deviceName='test',deviceType='QPU',deviceStatus='ONLINE')])
    mock.get_device.return_value=dict(deviceName='test',deviceType='QPU',deviceStatus='ONLINE',
        deviceCapabilities=json.dumps(dict(paradigm={'qubitCount':2},service={'shotsRange':[1,2000]},
                                            action={ACTION:{'version':['1']}})))
    mock.create_quantum_task.return_value=dict(quantumTaskArn=task)
    def call(op,**kw):
        return perform(Command(operation=op,device=device,shots=2,**kw),lambda _:mock)
    assert call('discover')['devices'][0]['arn']==device
    assert call('inspect')['qubits']==2
    monkeypatch.setenv('QF_BRAKET_BUCKET','test')
    monkeypatch.setenv('QF_BRAKET_SUBMIT','1')
    with pytest.raises(ValueError):
        call('submit')
    mock.create_quantum_task.assert_not_called()
    assert call('submit',approval='PAY 2 '+device)['task']==task
    mock.get_quantum_task.return_value=dict(status='RUNNING',deviceArn=device)
    assert call('track',task=task)['status']=='RUNNING'
    mock.get_quantum_task.return_value.update(status='COMPLETED',shots=2,outputS3Bucket='test',
                                              outputS3Directory='quantum-forge/bell/test')
    mock.get_object.return_value={'Body':io.BytesIO(json.dumps(dict(measurements=[[0,0],[1,1]],
        additionalMetadata={'action':{'source':BELL}},taskMetadata={'id':task})).encode())}
    assert call('track',task=task)['total_variation']==pytest.approx(0)
