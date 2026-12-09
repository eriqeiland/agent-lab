#!/usr/bin/env bash
# Step 3 (optional — state-agency FedRAMP Moderate baseline, ADR-003 / WBS T-1.2 & T-3.3).
# Prints (dry run) or applies the baseline Org Policies (folder-scoped v2 YAML) and
# project-level API disables. DRY_RUN=1 by default; only DRY_RUN=0 applies changes.
source "$(dirname "$0")/lib.sh"
load_config

FOLDER_ID="${FOLDER_ID:-${GCP_FOLDER_ID:-}}"
FOLDER_ID="${FOLDER_ID#folders/}"

TMP_DIR="$(mktemp -d)"
trap 'rm -rf -- "$TMP_DIR"' EXIT

# Note: Org Policy API v2 `gcloud org-policies set-policy <yaml>` determines the
# target folder from the YAML `name: folders/<FOLDER_ID>/policies/<constraint>`
# field (it does not accept a `--folder` CLI flag).
apply_bool_policy() {
  local constraint="$1"
  local policy_file="$TMP_DIR/${constraint}.yaml"
  cat >"$policy_file" <<EOF
name: folders/${FOLDER_ID}/policies/${constraint}
spec:
  rules:
    - enforce: true
EOF
  log "Folder $FOLDER_ID: enforce constraints/$constraint"
  run gcloud org-policies set-policy "$policy_file"
}

apply_deny_service_policy() {
  local constraint="$1"
  local denied_service="$2"
  local policy_file="$TMP_DIR/${constraint}.yaml"
  cat >"$policy_file" <<EOF
name: folders/${FOLDER_ID}/policies/${constraint}
spec:
  inheritFromParent: true
  rules:
    - values:
        deniedValues:
          - ${denied_service}
EOF
  log "Folder $FOLDER_ID: denylist $denied_service via constraints/$constraint"
  run gcloud org-policies set-policy "$policy_file"
}

log "Enforcing FedRAMP Moderate / ADR-003 baseline (project=$PROJECT_ID, folder=${FOLDER_ID:-<unset>})"

if [[ -z "$FOLDER_ID" ]]; then
  if is_live; then
    die "FOLDER_ID (or GCP_FOLDER_ID) is required in live mode (DRY_RUN=0) for folder-scoped Org Policies."
  else
    warn "FOLDER_ID (or GCP_FOLDER_ID) is unset; skipping folder-scoped Org Policy steps in dry-run mode."
  fi
else
  # 1. Disable Google Search grounding (keeps CMEK / VPC-SC / DRZ intact)
  apply_bool_policy "vertexai.disableGenAIGoogleSearchGrounding"

  # 2. Disable service-account JSON key creation (force Workload Identity / attached SAs)
  apply_bool_policy "iam.disableServiceAccountKeyCreation"

  # 3. Preventively denylist Google Maps grounding API at the folder level (out of FedRAMP boundary)
  apply_deny_service_policy "gcp.restrictServiceUsage" "mapsgrounding.googleapis.com"
fi

# 4. Disable Google Maps grounding API on the project (complements folder-level restrictServiceUsage)
log "Project $PROJECT_ID: disable mapsgrounding.googleapis.com"
run gcloud services disable mapsgrounding.googleapis.com \
  --project="$PROJECT_ID" --quiet

log "Done. Also pin gcp.resourceLocations to US regions at the Assured Workloads folder level"
log "and disable NotebookLM / Personalization / Prompt Gallery / Knowledge Graph / Imagen & Veo in Gemini Enterprise (WBS T-3.3)."
