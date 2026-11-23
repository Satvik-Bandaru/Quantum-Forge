"""Run the macOS launcher in disposable folders, without installs or a server."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import venv

import pytest


ROOT = Path(__file__).resolve().parents[1]

# These shims replace only operations that would install packages or build assets.
# Virtual environments and the launcher's dependency inspection use real Python.
DRIVER = '''import json, os, sys, venv
from pathlib import Path
name, *args = sys.argv[1:]
with open(os.environ["LAUNCHER_TEST_LOG"], "a") as log:
    log.write(json.dumps([name, *args]) + "\\n")
if name in ("python3.12", "python3"):
    assert args == ["-m", "venv", ".venv"], args
    venv.EnvBuilder(with_pip=False, symlinks=True).create(".venv")
elif name == "npm":
    assert args in (["--prefix", "frontend", "ci"],
                    ["--prefix", "frontend", "run", "build"]), args
    if os.environ.get("LAUNCHER_TEST_NPM_FAIL") == "1":
        sys.exit(42)
    if args[-1] == "build":
        Path("frontend/dist").mkdir(parents=True, exist_ok=True)
        Path("frontend/dist/index.html").write_text("fixture frontend")
else:
    raise AssertionError(name)
'''

PIP = '''import json, os, sys, sysconfig
from pathlib import Path
args = sys.argv[1:]
with open(os.environ["LAUNCHER_TEST_LOG"], "a") as log:
    log.write(json.dumps(["pip", *args]) + "\\n")
assert args in (["install", "-r", "requirements.lock.txt"],
                ["install", "-r", "requirements.txt"]), args
if os.environ.get("LAUNCHER_TEST_PIP_FAIL") == "1":
    sys.exit(41)
for name, version in (("fastapi", "0.162.0"), ("uvicorn", "0.54.0")):
    info = Path(sysconfig.get_path("purelib")) / (name + "-" + version + ".dist-info")
    info.mkdir(exist_ok=True)
    (info / "METADATA").write_text("Metadata-Version: 2.1\\nName: " + name +
                                 "\\nVersion: " + version + "\\n")
'''


class LauncherFixture:
    def __init__(self, tmp_path):
        self.zsh = shutil.which('zsh')
        assert self.zsh is not None, 'Launcher regression tests require zsh; no install is attempted.'
        self.root = tmp_path / 'extracted lab'
        self.root.mkdir()
        self.bin = tmp_path / 'bin'
        self.bin.mkdir()
        self.modules = tmp_path / 'modules'
        self.modules.mkdir()
        self.log = tmp_path / 'commands.jsonl'
        self.driver = tmp_path / 'driver.py'
        self.driver.write_text(DRIVER)
        (self.modules / 'pip.py').write_text(PIP)
        shutil.copyfile(ROOT / 'start.command', self.root / 'start.command')
        (self.root / 'requirements.txt').write_text('fastapi>=0.115,<1\nuvicorn>=0.34,<1\n')
        (self.root / 'requirements.lock.txt').write_text('fastapi==0.162.0\nuvicorn==0.54.0\n')
        (self.root / 'launch.py').write_text(
            'import json, sys\nfrom pathlib import Path\n'
            'Path("launched.json").write_text(json.dumps({"prefix": sys.prefix}))\n'
        )
        (self.root / 'frontend' / 'dist').mkdir(parents=True)
        (self.root / 'frontend' / 'dist' / 'index.html').write_text('fixture frontend')
        self.env = {
            **os.environ,
            'PATH': str(self.bin),
            'PYTHONPATH': str(self.modules),
            'LAUNCHER_TEST_PYTHON': sys.executable,
            'LAUNCHER_TEST_DRIVER': str(self.driver),
            'LAUNCHER_TEST_LOG': str(self.log),
        }
        for name in ('python3.12', 'python3', 'npm'):
            shim = self.bin / name
            shim.write_text('#!/bin/sh\nexec "$LAUNCHER_TEST_PYTHON" '
                            f'"$LAUNCHER_TEST_DRIVER" "{name}" "$@"\n')
            shim.chmod(0o755)

    def run(self, **environment):
        return subprocess.run(
            [self.zsh, '-df', str(self.root / 'start.command')],
            cwd=self.root.parent, env={**self.env, **environment},
            capture_output=True, text=True, timeout=20,
        )

    def commands(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []

    def existing_environment(self, ready=True):
        venv.EnvBuilder(with_pip=False, symlinks=True).create(self.root / '.venv')
        if ready:
            self.repair()
            self.log.write_text('')

    def repair(self):
        # Explicit fixture install uses the fake pip module, never real pip/network.
        subprocess.run(
            [str(self.root / '.venv/bin/python'), '-m', 'pip', 'install', '-r', 'requirements.lock.txt'],
            cwd=self.root, env=self.env, capture_output=True, text=True, check=True, timeout=20,
        )

    def assert_launched(self):
        assert json.loads((self.root / 'launched.json').read_text()) == {
            'prefix': str(self.root / '.venv'),
        }


@pytest.fixture
def launcher(tmp_path):
    return LauncherFixture(tmp_path)


def test_fresh_setup_uses_python312_and_locked_dependencies(launcher):
    result = launcher.run()
    assert result.returncode == 0, result.stderr
    assert launcher.commands() == [
        ['python3.12', '-m', 'venv', '.venv'],
        ['pip', 'install', '-r', 'requirements.lock.txt'],
    ]
    launcher.assert_launched()


def test_missing_python312_does_not_silently_use_python3(launcher):
    (launcher.bin / 'python3.12').unlink()
    result = launcher.run()
    assert result.returncode != 0
    assert 'python3.12' in result.stderr
    assert 'requirements.txt' in result.stderr
    assert launcher.commands() == []
    assert not (launcher.root / '.venv').exists()


def test_missing_lock_does_not_silently_install_ranged_dependencies(launcher):
    (launcher.root / 'requirements.lock.txt').unlink()
    result = launcher.run()
    assert result.returncode != 0
    assert 'requirements.lock.txt' in result.stderr
    assert launcher.commands() == []
    assert not (launcher.root / '.venv').exists()


def test_existing_environment_is_reused_without_python312_lock_or_node(launcher):
    launcher.existing_environment()
    marker = launcher.root / '.venv' / 'preserve-existing-environment'
    marker.write_text('existing environment')
    before = marker.stat().st_mtime_ns
    for path in (launcher.bin / 'python3.12', launcher.bin / 'python3', launcher.bin / 'npm',
                 launcher.root / 'requirements.lock.txt'):
        path.unlink()
    result = launcher.run()
    assert result.returncode == 0, result.stderr
    assert launcher.commands() == []
    assert marker.read_text() == 'existing environment'
    assert marker.stat().st_mtime_ns == before
    launcher.assert_launched()


def test_failed_install_requires_explicit_repair_before_next_launch(launcher):
    failed = launcher.run(LAUNCHER_TEST_PIP_FAIL='1')
    assert failed.returncode != 0
    assert 'pip install -r requirements.lock.txt' in failed.stderr
    assert not (launcher.root / 'launched.json').exists()
    first_commands = launcher.commands()
    assert first_commands == [
        ['python3.12', '-m', 'venv', '.venv'],
        ['pip', 'install', '-r', 'requirements.lock.txt'],
    ]

    incomplete = launcher.run()
    assert incomplete.returncode != 0
    assert 'fastapi' in incomplete.stderr
    assert 'pip install -r requirements.lock.txt' in incomplete.stderr
    assert launcher.commands() == first_commands
    assert not (launcher.root / 'launched.json').exists()

    launcher.repair()
    repaired = launcher.run()
    assert repaired.returncode == 0, repaired.stderr
    assert launcher.commands() == first_commands + [['pip', 'install', '-r', 'requirements.lock.txt']]
    launcher.assert_launched()


def test_incomplete_existing_environment_stops_before_build_or_launch(launcher):
    launcher.existing_environment(ready=False)
    (launcher.root / 'frontend/dist/index.html').unlink()
    result = launcher.run()
    assert result.returncode != 0
    assert 'fastapi' in result.stderr
    assert 'uvicorn' in result.stderr
    assert launcher.commands() == []
    assert not (launcher.root / 'launched.json').exists()


def test_missing_frontend_is_built_before_launch(launcher):
    launcher.existing_environment()
    (launcher.root / 'frontend/dist/index.html').unlink()
    result = launcher.run()
    assert result.returncode == 0, result.stderr
    assert launcher.commands() == [
        ['npm', '--prefix', 'frontend', 'ci'],
        ['npm', '--prefix', 'frontend', 'run', 'build'],
    ]
    assert (launcher.root / 'frontend/dist/index.html').is_file()
    launcher.assert_launched()


def test_failed_frontend_install_stops_before_launch(launcher):
    launcher.existing_environment()
    (launcher.root / 'frontend/dist/index.html').unlink()
    result = launcher.run(LAUNCHER_TEST_NPM_FAIL='1')
    assert result.returncode != 0
    assert launcher.commands() == [['npm', '--prefix', 'frontend', 'ci']]
    assert not (launcher.root / 'launched.json').exists()
