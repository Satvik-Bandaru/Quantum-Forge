"""Optional Amazon Braket adapter. No client is created on startup."""
import json
import os
from collections import Counter
from typing import Literal
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi import HTTPException, Request
from pydantic import Field
from .models import StrictModel, MAX_SHOTS

ACTION = 'braket.ir.openqasm.program'
BELL = """OPENQASM 3.0;
qubit[2] q;
bit[2] c;
h q[0];
cnot q[0], q[1];
c = measure q;
"""


class Command(StrictModel):
    operation: Literal['discover','inspect','submit','track']
    device: str = Field(default='',max_length=300,pattern=r'^([a-zA-Z0-9:/_.-]+)?$')
    task: str = Field(default='',max_length=300,pattern=r'^([a-zA-Z0-9:/_.-]+)?$')
    shots: int = Field(default=min(MAX_SHOTS,256),ge=1,le=min(MAX_SHOTS,2048))
    approval: str = Field(default='',max_length=400)


def client(service):
    import boto3
    from botocore.config import Config
    return boto3.client(service,region_name=os.environ['QF_BRAKET_REGION'],
                        config=Config(connect_timeout=4,read_timeout=10,retries={'max_attempts':1}))


def capabilities(braket,arn):
    if not arn.startswith('arn:aws:braket:') or ':device/' not in arn:
        raise ValueError('Choose an Amazon Braket device ARN.')
    item=braket.get_device(deviceArn=arn)
    caps=json.loads(item['deviceCapabilities'])
    return dict(device=arn,name=item['deviceName'],status=item['deviceStatus'],type=item['deviceType'],
                qubits=caps.get('paradigm',{}).get('qubitCount'),
                shots=caps['service']['shotsRange'],openqasm=caps.get('action',{}).get(ACTION))


def perform(cmd,connect=client):
    api=connect('braket')
    if cmd.operation=='discover':
        devices=[]
        token={}
        for _ in range(5):
            page=api.search_devices(filters=[],maxResults=100,**token)
            devices.extend(dict(name=d['deviceName'],arn=d['deviceArn'],type=d['deviceType'],
                                status=d['deviceStatus']) for d in page.get('devices',[]))
            if not page.get('nextToken'):
                break
            token={'nextToken':page['nextToken']}
        return {'devices':devices,'truncated':bool(page.get('nextToken'))}
    if cmd.operation in ('inspect','submit'):
        caps=capabilities(api,cmd.device)
        if cmd.operation=='inspect':
            return caps
        if os.getenv('QF_BRAKET_SUBMIT')!='1' or cmd.approval!=f'PAY {cmd.shots} {cmd.device}':
            raise ValueError('Explicit paid-task approval and operator enablement required.')
        if (not caps['openqasm'] or caps['status']!='ONLINE' or (caps['qubits'] or 0)<2
                or not caps['shots'][0]<=cmd.shots<=caps['shots'][1]):
            raise ValueError('Device unavailable or incompatible with the Bell experiment.')
        action={'braketSchemaHeader':{'name':ACTION,'version':'1'},'source':BELL,'inputs':{}}
        task=api.create_quantum_task(deviceArn=cmd.device,shots=cmd.shots,action=json.dumps(action),
             clientToken=str(uuid4()),outputS3Bucket=os.environ['QF_BRAKET_BUCKET'],
             outputS3KeyPrefix='quantum-forge/bell')
        return {'task':task['quantumTaskArn']}
    if not cmd.task.startswith('arn:aws:braket:') or ':quantum-task/' not in cmd.task:
        raise ValueError('Enter a Braket task ARN.')
    task=api.get_quantum_task(quantumTaskArn=cmd.task)
    result=dict(status=task['status'],task=cmd.task,device=task['deviceArn'])
    if result['status']=='COMPLETED':
        key=task['outputS3Directory'].rstrip('/')+'/results.json'
        if (task['outputS3Bucket']!=os.environ['QF_BRAKET_BUCKET'] or
                not key.startswith('quantum-forge/bell/')):
            raise ValueError('Only configured Quantum Forge results may be retrieved.')
        body=connect('s3').get_object(Bucket=task['outputS3Bucket'],Key=key)['Body']
        try:
            raw=json.loads(body.read(2_000_000))
        finally:
            body.close()
        samples=raw['measurements']
        if (raw['taskMetadata']['id']!=cmd.task or len(samples)!=task['shots'] or
                not samples or raw.get('additionalMetadata',{}).get('action',{}).get('source','').strip()!=BELL.strip()
                or any(row not in [[0,0],[0,1],[1,0],[1,1]] for row in samples)):
            raise ValueError('Cannot verify this Bell task result.')
        counts=Counter(''.join(map(str,row)) for row in samples)
        from .quantum import circuit_from_config
        from .models import CircuitRequest
        from qiskit.quantum_info import Statevector
        ref=Statevector.from_instruction(circuit_from_config(CircuitRequest(gates=[
            dict(name='H',target=0),dict(name='CNOT',control=0,target=1)]))).probabilities()
        result.update(counts=dict(counts),simulator_probabilities=ref.tolist(),total_variation=.5*sum(
            abs(counts[f'{i:02b}']/len(samples)-p) for i,p in enumerate(ref)))
    return result


def install(app):
    @app.post('/api/provider')
    def provider(cmd:Command,request:Request):
        origin=urlsplit(request.headers.get('origin',''))
        if (origin.netloc!=request.headers.get('host') or origin.scheme!=request.url.scheme
                or request.headers.get('x-qf-provider')!='braket'):
            raise HTTPException(403,'Use the local production app to access the adapter.')
        if os.getenv('QF_BRAKET')!='1':
            raise HTTPException(403,'Braket disabled. See docs/provider.md to opt in.')
        try:
            return perform(cmd)
        except Exception:
            # SDK exceptions may contain account details, paths or signed URLs.
            raise HTTPException(502,'Provider request failed. Check settings and task status before retrying.') from None
