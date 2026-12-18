#!/usr/bin/env bash
set -euo pipefail
python -m pytest
python -m compileall -q src
