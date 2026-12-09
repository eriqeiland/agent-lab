# Two-tier Cloud KMS CMEK layout (ADR-003 / WBS T-1.3):
#   1. locations/us       -> Gemini Enterprise (discoveryengine), US multi-region GCS & BigQuery
#   2. single US region   -> Vertex AI, Cloud SQL, Artifact Registry / Cloud Run, future Agent Engine

resource "google_kms_key_ring" "us_multi_region" {
  project  = var.project_id
  name     = "agent-platform-us-keyring"
  location = "us"
}

resource "google_kms_crypto_key" "us_multi_region_key" {
  name                       = "agent-platform-us-cmek"
  key_ring                   = google_kms_key_ring.us_multi_region.id
  rotation_period            = var.rotation_period
  destroy_scheduled_duration = "2592000s" # 30 days minimum retention

  lifecycle {
    prevent_destroy = true
  }
}

resource "google_kms_key_ring" "regional" {
  project  = var.project_id
  name     = "agent-platform-${var.region}-keyring"
  location = var.region
}

resource "google_kms_crypto_key" "regional_key" {
  name                       = "agent-platform-${var.region}-cmek"
  key_ring                   = google_kms_key_ring.regional.id
  rotation_period            = var.rotation_period
  destroy_scheduled_duration = "2592000s" # 30 days minimum retention

  lifecycle {
    prevent_destroy = true
  }
}
