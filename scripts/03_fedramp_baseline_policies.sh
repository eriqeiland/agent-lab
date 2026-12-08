#!/usr/bin/env bash
# Step 3 (optional — state-agency FedRAMP Moderate baseline, ADR-003 / WBS T-1.2 & T-3.3).
# Prints (dry run) or applies the baseline Org Policies and API disables on a project/folder.
# DRY_RUN=1 by default; only DRY_RUN=0 applies changes.
source "$(dirname "$0")/lib.sh"
load_config

log "Enforcing FedRAMP Moderate / ADR-003 baseline on project $PROJECT_ID"

# 1. Disable Google Search grounding (keeps CMEK / VPC-SC / DRZ intact)
run gcloud org-policies enable-enforce \
  constraints/vertexai.disableGenAIGoogleSearchGrounding \
  --project="$PROJECT_ID"

# 2. Disable service-account JSON key creation (force Workload Identity / attached SAs)
run gcloud org-policies enable-enforce \
  constraints/iam.disableServiceAccountKeyCreation \
  --project="$PROJECT_ID"

# 3. Disable Google Maps grounding API (out of FedRAMP boundary)
run gcloud services disable mapsgrounding.googleapis.com \
  --project="$PROJECT_ID" --quiet

log "Done. Also pin gcp.resourceLocations to US regions at the Assured Workloads folder level"
log "and disable NotebookLM / Personalization in Gemini Enterprise Feature Management (WBS T-3.3)."
