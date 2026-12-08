#!/usr/bin/env bash
# Step 1: turn on the APIs the labs use. Enabling APIs is free.
source "$(dirname "$0")/lib.sh"
load_config

APIS=(
  run.googleapis.com              # Lab 7: agents on Cloud Run
  cloudbuild.googleapis.com       # builds containers for Cloud Run
  artifactregistry.googleapis.com # stores container images
  secretmanager.googleapis.com    # keys stay out of code
  bigquery.googleapis.com         # Labs 5-6: memory and eval results
  logging.googleapis.com          # Lab 7: logs
  cloudtrace.googleapis.com       # Lab 3, 7: traces of each agent hop
  billingbudgets.googleapis.com   # budget alerts
)

log "Enabling ${#APIS[@]} APIs on $PROJECT_ID"
run gcloud services enable "${APIS[@]}" --project="$PROJECT_ID"
log "Done."
