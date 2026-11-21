#!/usr/bin/env bash
# One-command localhost demo after a trusted GGUF model is on the phone.
# No network inference, no AWS, no downloads, no cloud model endpoint.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODEL="${1:-${LASTSIGNAL_MODEL_PATH:-$HOME/lastsignal/models/lastsignal-v2-q4_k_m.gguf}}"
SERVER="${LLAMA_SERVER_PATH:-$HOME/llama.cpp/build/bin/llama-server}"
ALIAS="lastsignal-qwen3-0.6b"

if [ ! -f "$MODEL" ]; then
  printf 'Missing GGUF model at: %s\n' "$MODEL" >&2
  printf 'Copy the private research GGUF file to this path first.\n' >&2
  exit 2
fi
if [ ! -x "$SERVER" ]; then
  printf 'Missing llama-server executable at: %s\n' "$SERVER" >&2
  exit 2
fi
for command in curl python seq; do
  if ! command -v "$command" >/dev/null; then
    printf 'Missing runtime command: %s\n' "$command" >&2
    exit 2
  fi
done

LOG="${TMPDIR:-/tmp}/lastsignal-llama-server-$$.log"
"$SERVER" --model "$MODEL" --alias "$ALIAS" \
  --ctx-size 2048 --host 127.0.0.1 --port 8080 \
  >"$LOG" 2>&1 &
MODEL_PID=$!

cleanup() {
  kill "$MODEL_PID" 2>/dev/null || true
  wait "$MODEL_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

ready=0
for _ in $(seq 1 90); do
  if curl --max-time 2 -fsS http://127.0.0.1:8080/health >/dev/null 2>&1; then
    ready=1
    break
  fi
  if ! kill -0 "$MODEL_PID" 2>/dev/null; then
    printf 'llama-server exited. Inspect %s\n' "$LOG" >&2
    exit 1
  fi
  sleep 1
done
if [ "$ready" -ne 1 ]; then
  printf 'Local model did not become ready. Inspect %s\n' "$LOG" >&2
  exit 1
fi

printf 'LastSignal runs locally. Open http://127.0.0.1:8000 on this phone.\n'
printf 'Ctrl+C stops the model and bridge. Server log: %s\n' "$LOG"
cd "$ROOT"
python android/bridge.py
