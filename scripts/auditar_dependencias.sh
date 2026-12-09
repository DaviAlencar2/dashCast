#!/bin/sh
set -eu

auditoria_dir=$(mktemp -d "${TMPDIR:-/tmp}/dashcast-auditoria.XXXXXX")
trap 'rm -rf "$auditoria_dir"' EXIT
trap 'exit 1' HUP INT TERM

uv export --locked --format requirements.txt --no-emit-project \
    --output-file "$auditoria_dir/requirements.txt" > /dev/null

pip-audit --require-hashes --disable-pip -r "$auditoria_dir/requirements.txt"
