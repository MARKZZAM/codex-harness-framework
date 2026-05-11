#!/usr/bin/env bash

set -u

INPUT=$(cat)

if [ -z "$INPUT" ]; then
    exit 0
fi

deny() {
    local reason="$1"

    python3 - "$reason" <<'PY'
import json
import sys

print(json.dumps({
    "hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": sys.argv[1],
    }
}, ensure_ascii=False))
PY
}

COMMAND=$(python3 - "$INPUT" <<'PY'
import json
import sys

try:
    payload = json.loads(sys.argv[1])
except Exception:
    sys.exit(0)

tool_input = payload.get("tool_input") or {}
command = tool_input.get("command") or tool_input.get("cmd") or ""

if isinstance(command, str):
    print(command)
PY
)

if [ -z "$COMMAND" ]; then
    exit 0
fi

if ! printf '%s' "$COMMAND" | grep -Eq '(^|[;&|][[:space:]]*)git[[:space:]]+commit([[:space:]]|$)'; then
    exit 0
fi

# --- Node.js (package.json) ---
if [ -f "package.json" ]; then
    MISSING=$(python3 <<'PY'
import json
from pathlib import Path

package = json.loads(Path("package.json").read_text())
scripts = package.get("scripts") or {}
required = [name for name in ("lint", "build", "test") if name not in scripts]
print(", ".join(required))
PY
    )

    if [ -n "$MISSING" ]; then
        deny "COMMIT CHECK: package.json scripts가 부족합니다. 다음 스크립트를 추가하세요: $MISSING"
        exit 0
    fi

    run_npm_check() {
        local step="$1"

        if ! npm run "$step"; then
            deny "COMMIT CHECK: 'npm run $step' 실패. 커밋 전에 lint/build/test를 모두 통과시켜야 합니다."
            exit 0
        fi
    }

    run_npm_check lint
    run_npm_check build
    run_npm_check test
fi

# --- Python (pyproject.toml / setup.py) ---
if [ -f "pyproject.toml" ] || [ -f "setup.py" ]; then
    if command -v ruff >/dev/null 2>&1; then
        if ! ruff check .; then
            deny "COMMIT CHECK: 'ruff check .' 실패. 커밋 전에 린트를 통과시켜야 합니다."
            exit 0
        fi
    fi

    if command -v pytest >/dev/null 2>&1; then
        if ! pytest; then
            deny "COMMIT CHECK: 'pytest' 실패. 커밋 전에 테스트를 통과시켜야 합니다."
            exit 0
        fi
    fi
fi

# --- Go (go.mod) ---
if [ -f "go.mod" ]; then
    if ! go vet ./...; then
        deny "COMMIT CHECK: 'go vet ./...' 실패. 커밋 전에 정적 분석을 통과시켜야 합니다."
        exit 0
    fi

    if ! go build ./...; then
        deny "COMMIT CHECK: 'go build ./...' 실패. 커밋 전에 빌드를 통과시켜야 합니다."
        exit 0
    fi

    if ! go test ./...; then
        deny "COMMIT CHECK: 'go test ./...' 실패. 커밋 전에 테스트를 통과시켜야 합니다."
        exit 0
    fi
fi

exit 0
