#!/usr/bin/env bash
# Step 2: budget alert. Run this BEFORE deploying anything.
# Alerts send email; they do NOT stop spending.
source "$(dirname "$0")/lib.sh"
load_config
BILLING_ACCOUNT="${BILLING_ACCOUNT:-${GCP_BILLING_ACCOUNT:-}}"
BUDGET_AMOUNT="${BUDGET_AMOUNT:-20}"
NAME="agent-lab-${PROJECT_ID}"

if [[ -z "$BILLING_ACCOUNT" ]]; then
  warn "BUDGET_VIA_CONSOLE: no billing account set (GCP_BILLING_ACCOUNT or BILLING_ACCOUNT)."
  warn "Create it by hand: Cloud Console > Billing > Budgets & alerts > Create budget"
  warn "  (name '$NAME', $BUDGET_AMOUNT/month, alerts at 50/90/100%). Skipping this step."
  exit 0
fi

existing=""
if is_live; then
  existing="$(gcloud billing budgets list --billing-account="$BILLING_ACCOUNT" \
    --filter="displayName=\"$NAME\"" --format='value(name)' 2>/dev/null || true)"
fi
if [[ -n "$existing" ]]; then
  log "Budget '$NAME' already exists; leaving it alone."
  exit 0
fi

log "Creating budget '$NAME': $BUDGET_AMOUNT per month, alerts at 50/90/100%"
run gcloud billing budgets create \
  --billing-account="$BILLING_ACCOUNT" \
  --display-name="$NAME" \
  --budget-amount="$BUDGET_AMOUNT" \
  --filter-projects="projects/$PROJECT_ID" \
  --threshold-rule=percent=0.5 \
  --threshold-rule=percent=0.9 \
  --threshold-rule=percent=1.0
log "Done."
