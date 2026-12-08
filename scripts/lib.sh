# Shared helpers. Source this from other scripts; don't run it directly.
# shellcheck shell=bash

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG_FILE="${CONFIG_FILE:-$REPO_ROOT/config/lab.env}"

# Dry run is the default: commands are printed, not run. Only DRY_RUN=0 applies changes;
# any other value (unset, 1, "no", a typo) stays a dry run.
DRY_RUN="${DRY_RUN:-1}"
is_live() { [[ "$DRY_RUN" == "0" ]]; }

log()  { printf '\033[1;34m▸\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!\033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31m✗\033[0m %s\n' "$*" >&2; exit 1; }

run() {
  if is_live; then
    "$@"
  else
    printf '  [dry-run]'
    printf ' %q' "$@"
    printf '\n'
  fi
}

load_config() {
  if [[ -f "$CONFIG_FILE" ]]; then
    # shellcheck source=/dev/null
    source "$CONFIG_FILE"
  fi
  # In Antigravity, fall back to Settings > Environment values and gcloud config.
  local project_source="config/lab.env"
  if [[ -z "${PROJECT_ID:-}" && -n "${LAB_PROJECT_ID:-}" ]]; then
    PROJECT_ID="$LAB_PROJECT_ID"; project_source="LAB_PROJECT_ID (Settings > Environment)"
  elif [[ -z "${PROJECT_ID:-}" && -n "${GCP_PROJECT_ID:-}" ]]; then
    PROJECT_ID="$GCP_PROJECT_ID"; project_source="GCP_PROJECT_ID (Settings > Environment)"
  elif [[ -z "${PROJECT_ID:-}" ]]; then
    PROJECT_ID="$(gcloud config get-value project 2>/dev/null || true)"; project_source="gcloud config"
  fi
  REGION="${REGION:-${GCP_REGION:-us-central1}}"
  [[ -n "$PROJECT_ID" ]] || die "No project. Set LAB_PROJECT_ID in Settings > Environment, or copy config/lab.env.example to config/lab.env."
  log "Project: $PROJECT_ID (from $project_source), region: $REGION"
  if ! is_live; then
    warn "DRY RUN: nothing will change. Re-run with DRY_RUN=0 to apply."
  else
    command -v gcloud >/dev/null || die "gcloud not found"
    gcloud auth print-access-token >/dev/null 2>&1 \
      || die "gcloud isn't signed in. Run 'gcloud-status' and see README.md (Cloud setup)."
  fi
}

# Space- or comma-separated list → one item per line.
split_list() { tr ',' ' ' <<<"${1:-}" | tr -s ' ' '\n' | sed '/^$/d'; }
