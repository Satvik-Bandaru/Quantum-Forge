#!/bin/zsh
set -e
cd "${0:A:h}"

setup_help() {
  print -u2 'To complete or retry setup from this folder, run:'
  print -u2 '  .venv/bin/python -m pip install -r requirements.lock.txt'
  print -u2 'The documented compatibility fallback uses requirements.txt instead; it is never selected automatically.'
}

if [[ ! -x .venv/bin/python ]]; then
  if [[ ! -f requirements.lock.txt ]]; then
    print -u2 'Missing requirements.lock.txt; restore the complete download before automatic setup.'
    print -u2 'See README.md for the explicit requirements.txt compatibility fallback.'
    exit 1
  fi
  if ! command -v python3.12 >/dev/null 2>&1; then
    print -u2 'Automatic setup requires python3.12. Install Python 3.12, then run this launcher again.'
    print -u2 'For the documented compatibility fallback, manually run:'
    print -u2 '  python3 -m venv .venv'
    print -u2 '  .venv/bin/python -m pip install -r requirements.txt'
    exit 1
  fi
  python3.12 -m venv .venv
  if ! .venv/bin/python -m pip install -r requirements.lock.txt; then
    setup_help
    exit 1
  fi
fi

# An interrupted install can leave a runnable interpreter without dependencies.
# Check availability, not exact versions, to preserve manually provisioned venvs.
if ! .venv/bin/python - <<'PY'
from importlib.metadata import PackageNotFoundError, distribution
from pathlib import Path
import re
import sys

missing = []
for raw in Path('requirements.txt').read_text().splitlines():
    line = raw.strip()
    if not line or line.startswith('#'):
        continue
    name = re.split(r'[<>=!~;\[]', line, maxsplit=1)[0].strip()
    try:
        distribution(name)
    except PackageNotFoundError:
        missing.append(name)
if missing:
    print('Missing Python packages: ' + ', '.join(missing), file=sys.stderr)
    raise SystemExit(1)
PY
then
  setup_help
  exit 1
fi

if [[ ! -f frontend/dist/index.html ]]; then
  npm --prefix frontend ci
  npm --prefix frontend run build
fi
exec .venv/bin/python launch.py
