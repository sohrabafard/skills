#!/bin/sh
# Preserve the portable entrypoint; evaluate structured evidence in Python.
set -eu

script_dir=$(CDPATH='' cd -P -- "$(dirname -- "$0")" && pwd)
if ! command -v python3 >/dev/null 2>&1; then
    printf '%s\n' 'check-consumer-bounds: Python 3 is required; run C1–C3 manually.' >&2
    exit 2
fi
exec python3 "$script_dir/check_consumer_bounds.py" "$@"
