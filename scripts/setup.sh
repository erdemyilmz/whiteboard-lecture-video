#!/usr/bin/env bash
# Kept for convenience; the real (cross-platform) setup is setup.py.
exec python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/setup.py" "$@"
