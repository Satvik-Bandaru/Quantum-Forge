"""Small HTTP boundary probes without DB, lifespan, worker, or live port access."""
import asyncio
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
os.environ.pop('QF_ALLOW_ORIGINLESS', None)
from fastapi.testclient import TestClient
from backend.app import create_app
from backend.http_limits import RequestBodyLimit

app = create_app('/private/tmp/quantum-forge-http-review-unused.sqlite3')
client = TestClient(app, base_url='http://localhost:8777', raise_server_exceptions=False)
for host, expected in [('localhost:8777', 200), ('127.0.0.1:8777', 200), ('[::1]:8777', 200), ('evil.example:8777', 403), ('testserver', 403)]:
    response = client.get('/api/health', headers={'host': host})
    print(f'Host={host!r}: {response.status_code}')
    assert response.status_code == expected

for origin, expected in [(None, 403), ('http://localhost:8777', 200), ('http://localhost:3000', 403), ('http://127.0.0.1:8777', 403), ('https://localhost:8777', 403), ('null', 403), ('http://localhost:8777/path', 403)]:
    headers = {} if origin is None else {'origin': origin}
    response = client.post('/api/apparatus/inspect', headers=headers, json={})
    print(f'Origin={origin!r}: {response.status_code}')
    assert response.status_code == expected

response = client.post('/api/apparatus/inspect', json={}, headers=[('origin', 'http://localhost:8777'), ('origin', 'http://evil.example')])
print(f'duplicate Origin: {response.status_code}')
assert response.status_code == 403

async def check_stream(label, chunks, headers, expected):
    messages = iter({'type': 'http.request', 'body': chunk, 'more_body': index < len(chunks) - 1}
                    for index, chunk in enumerate(chunks))
    sent = []
    delivered = []

    async def receive():
        return next(messages)

    async def send(message):
        sent.append(message)

    async def downstream(scope, replay, send_response):
        message = await replay()
        delivered.append(len(message['body']))
        await send_response({'type': 'http.response.start', 'status': 204, 'headers': []})
        await send_response({'type': 'http.response.body', 'body': b''})

    await RequestBodyLimit(downstream)({'type': 'http', 'headers': headers}, receive, send)
    status = next(message['status'] for message in sent if message['type'] == 'http.response.start')
    print(f'{label}: status={status}, delivered_body_sizes={delivered}')
    assert status == expected
    assert bool(delivered) == (expected == 204)

async def body_checks():
    await check_stream('true ASGI stream at 256000 bytes', [b'x' * 128000, b'x' * 128000], [], 204)
    await check_stream('true ASGI stream at 256001 bytes', [b'x' * 128000, b'x' * 128001], [], 413)
    await check_stream('underdeclared stream', [b'x' * 128000, b'x' * 128001], [(b'content-length', b'1')], 413)
    await check_stream('duplicate Content-Length', [b'{}'], [(b'content-length', b'2'), (b'content-length', b'2')], 400)
    await check_stream('invalid Content-Length', [b'{}'], [(b'content-length', b'-1')], 400)

asyncio.run(body_checks())
print('lifespan/store started:', hasattr(app.state, 'store'))
assert not hasattr(app.state, 'store')
