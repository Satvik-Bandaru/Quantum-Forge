"""Run browser tests on a temporary DB without touching the user's service."""
import os
import shutil
import socket
import subprocess
import tempfile
import threading
import time
from pathlib import Path

import uvicorn


def main():
    from backend.app import create_app
    with tempfile.TemporaryDirectory() as tmp, socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        server = uvicorn.Server(uvicorn.Config(create_app(Path(tmp)/'test.sqlite3'), log_level='warning'))
        thread = threading.Thread(target=server.run, kwargs={'sockets':[sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(200):
                if server.started:
                    break
                time.sleep(.05)
            else:
                raise RuntimeError('Test service failed to start')
            url = f'http://127.0.0.1:{sock.getsockname()[1]}'
            subprocess.run([shutil.which('npm'), '--prefix', 'frontend', 'run', 'test:ui',
                            '--', '--config', 'playwright.portable.config.ts'],
                           check=True, env={**os.environ,'QF_TEST_URL':url})
        finally:
            server.should_exit = True
            thread.join(timeout=10)


if __name__ == '__main__':
    main()
