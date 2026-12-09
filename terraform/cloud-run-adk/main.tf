# Dedicated least-privilege runtime service account (one SA per agent/MCP service)
resource "google_service_account" "runtime" {
  project      = var.project_id
  account_id   = "${var.service_name}-sa"
  display_name = "Runtime SA for ${var.service_name} (least privilege)"
}

# Internal-only Cloud Run v2 service (ADR-003 / WBS T-4.2)
# - Private ingress only (behind Internal ALB + IAP + Cloud Armor; blocks direct *.run.app)
# - ALL_TRAFFIC routed via Direct VPC egress (zero public internet egress under PGA)
# - Dedicated runtime SA, regional CMEK, and hard max_instance_count cost cap
resource "google_cloud_run_v2_service" "agent" {
  project  = var.project_id
  name     = var.service_name
  location = var.region
  ingress  = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"
  # Optional hardening: also disable *.run.app default URL via google-beta or `gcloud run services update --no-default-url`.

  template {
    service_account = google_service_account.runtime.email
    encryption_key  = var.regional_cmek_key_id

    scaling {
      min_instance_count = 0
      max_instance_count = var.max_instance_count
    }

    vpc_access {
      egress = "ALL_TRAFFIC"
      network_interfaces {
        network    = var.vpc_network
        subnetwork = var.vpc_subnetwork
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
