#!/usr/bin/env bash
# Seed demo predictions for viva/presentation
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"

SAMPLES=(
  '{"text":"Best machine learning project ever, absolutely love it!","source":"custom_text"}'
  '{"text":"Worst experience, completely disappointed and angry.","source":"custom_text"}'
  '{"text":"The weather is normal today, nothing special happening.","source":"custom_text"}'
  '{"text":"Reddit discussion about Python programming languages.","source":"custom_text"}'
  '{"text":"Social media is full of amazing positive energy today!","source":"custom_text"}'
)

echo "==> Seeding demo predictions at $BASE_URL"

for sample in "${SAMPLES[@]}"; do
  result=$(curl -s -X POST "$BASE_URL/predict" \
    -H "Content-Type: application/json" \
    -d "$sample")
  prediction=$(echo "$result" | python3 -c "import sys,json; print(json.load(sys.stdin).get('prediction','?'))" 2>/dev/null || echo "?")
  echo "    → $prediction"
done

echo ""
echo "==> Done. Open http://localhost:5173/dashboard to view charts."
