# Zone-0 Cloud Workstations pattern for multi-developer agentic engineering (ADR-008).
# Supports Lean mode (default, 30-min idle shutdown, no public VM IPs) and Regulated mode
# (enable_private_endpoint = true, regional CMEK encryption on persistent home disks).

resource "google_service_account" "workstation" {
  project      = var.project_id
  account_id   = "ws-agent-dev-sa"
  display_name = "Zone-0 Cloud Workstation SA (least privilege, no prod deploy)"
}

locals {
  workstation_sa_member = "serviceAccount:${google_service_account.workstation.email}"
  # Strictly Zone-0 dev roles: zero IAM-admin, zero prod Cloud Run deploy permissions.
  workstation_roles = toset([
    "roles/aiplatform.user",
    "roles/artifactregistry.reader",
    "roles/logging.logWriter",
  ])
}

resource "google_project_iam_member" "workstation_least_privilege" {
  for_each = local.workstation_roles
  project  = var.project_id
  role     = each.value
  member   = local.workstation_sa_member
}

resource "google_workstations_workstation_cluster" "dev_cluster" {
  provider               = google-beta
  project                = var.project_id
  workstation_cluster_id = var.cluster_id
  location               = var.region
  network                = var.network
  subnetwork             = var.subnetwork

  private_cluster_config {
    enable_private_endpoint = var.enable_private_endpoint
  }
}

resource "google_workstations_workstation_config" "dev_config" {
  provider               = google-beta
  project                = var.project_id
  workstation_config_id  = var.config_id
  workstation_cluster_id = google_workstations_workstation_cluster.dev_cluster.workstation_cluster_id
  location               = var.region

  idle_timeout    = var.idle_timeout
  running_timeout = var.running_timeout

  host {
    gce_instance {
      machine_type                = var.machine_type
      service_account             = google_service_account.workstation.email
      disable_public_ip_addresses = var.disable_public_ip_addresses
      shielded_instance_config {
        enable_secure_boot          = true
        enable_vtpm                 = true
        enable_integrity_monitoring = true
      }
    }
  }

  container {
    image = var.container_image
  }

  persistent_directories {
    mount_path = "/home"
    gce_pd {
      size_gb        = 50
      fs_type        = "ext4"
      disk_type      = "pd-balanced"
      reclaim_policy = "DELETE"
    }
  }

  dynamic "encryption_key" {
    for_each = var.regional_cmek_key_id != null ? [1] : []
    content {
      kms_key                 = var.regional_cmek_key_id
      kms_key_service_account = google_service_account.workstation.email
    }
  }
}

resource "google_workstations_workstation_config_iam_member" "developers" {
  provider               = google-beta
  for_each               = toset(var.developer_members)
  project                = var.project_id
  location               = var.region
  workstation_cluster_id = google_workstations_workstation_cluster.dev_cluster.workstation_cluster_id
  workstation_config_id  = google_workstations_workstation_config.dev_config.workstation_config_id
  role                   = "roles/workstations.user"
  member                 = each.value
}
