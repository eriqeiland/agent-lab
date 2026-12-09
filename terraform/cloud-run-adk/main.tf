# Dedicated least-privilege runtime service account (one SA per agent/MCP service)
resource "google_service_account" "runtime" {
  project      = var.project_id
  account_id   = "${var.service_name}-sa"
  display_name = "Runtime SA for ${var.service_name} (least privilege)"
}

locals {
  use_vpc = var.vpc_network != "" && var.vpc_subnetwork != ""
}

# Cloud Run v2 service supporting two cost profiles:
#   - Lean mode (default, ~$0 idle): private via IAM auth, Google-managed encryption, scale to zero.
#   - Regulated mode (opt-in): set vpc_network/vpc_subnetwork + regional_cmek_key_id for
#     internal-ALB-only ingress, ALL_TRAFFIC Direct VPC egress, and CMEK.
resource "google_cloud_run_v2_service" "agent" {
  project  = var.project_id
  name     = var.service_name
  location = var.region
  ingress  = local.use_vpc ? "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER" : "INGRESS_TRAFFIC_ALL"
  # Optional hardening: disable *.run.app default URL via google-beta or `gcloud run services update --no-default-url`.

  template {
    service_account = google_service_account.runtime.email
    encryption_key  = var.regional_cmek_key_id

    scaling {
      min_instance_count = 0
      max_instance_count = var.max_instance_count
    }

    dynamic "vpc_access" {
      for_each = local.use_vpc ? [1] : []
      content {
        egress = "ALL_TRAFFIC"
        network_interfaces {
          network    = var.vpc_network
          subnetwork = var.vpc_subnetwork
        }
      }
    }

    containers {
      image = var.image_uri

      env {
        name  = "GOOGLE_GENAI_USE_VERTEXAI"
        value = "TRUE"
      }
      env {
        name  = "GOOGLE_CLOUD_PROJECT"
        value = var.project_id
      }
      env {
        name  = "GOOGLE_CLOUD_LOCATION"
        value = var.region
      }
      env {
        name  = "MCP_INTERNAL_URL"
        value = var.mcp_internal_url
      }
      env {
        name  = "MODEL_ARMOR_FAIL_CLOSED"
        value = "true"
      }
    }
  }
}
