#!/usr/bin/env bash
# End-to-end API smoke tests (requires running backend at BASE_URL)
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"
PASS=0
FAIL=0

check() {
  local name="$1"
  local method="$2"
  local url="$3"
  local data="${4:-}"
  local expect="${5:-200}"

  echo -n "  [$method] $name ... "

  if [ -n "$data" ]; then
    status=$(curl -s -o /tmp/e2e_response.json -w "%{http_code}" \
      -X "$method" "$BASE_URL$url" \
      -H "Content-Type: application/json" \
      -d "$data")
  else
    status=$(curl -s -o /tmp/e2e_response.json -w "%{http_code}" \
      -X "$method" "$BASE_URL$url")
  fi

  if [ "$status" = "$expect" ]; then
    echo "PASS ($status)"
    PASS=$((PASS + 1))
  else
    echo "FAIL (expected $expect, got $status)"
    cat /tmp/e2e_response.json 2>/dev/null || true
    echo ""
    FAIL=$((FAIL + 1))
  fi
}

echo "==> E2E API Tests"
echo "    Target: $BASE_URL"
echo ""

check "Health check"          GET  "/"
check "Dashboard stats"       GET  "/dashboard"
check "Analytics data"        GET  "/analytics"
check "Model info"            GET  "/model-info"
check "History list"          GET  "/history?page=1&page_size=5"
check "Predict positive"      POST "/predict" '{"text":"I love this amazing project!","source":"custom_text"}'
check "Predict negative"      POST "/predict" '{"text":"This is terrible and awful","source":"custom_text"}'
check "Contact form"          POST "/contact" '{"name":"Demo User","email":"demo@test.com","subject":"Test","message":"This is an end-to-end test message."}'

echo ""
echo "==> Results: $PASS passed, $FAIL failed"

if [ "$FAIL" -gt 0 ]; then
  exit 1
fi

echo "    All tests passed."
