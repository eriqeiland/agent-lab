locals {
  required_apis = [
    "workstations.googleapis.com",
    "compute.googleapis.com",
    "artifactregistry.googleapis.com",
    "aiplatform.googleapis.com",
    "secretmanager.googleapis.com",
    "logging.googleapis.com",
    "monitoring.googleapis.com",
    "billingbudgets.googleapis.com",
  ]

  # Baseline least-privilege roles for the per-project agent runtime SA.
  runtime_base_roles = [
    "roles/aiplatform.user",
    "roles/secretmanager.secretAccessor",
    "roles/logging.logWriter",
    "roles/monitoring.metricWriter",
    "roles/artifactregistry.reader",
  ]

  project_apis = {
    for pair in setproduct(keys(var.projects), local.required_apis) :
    "${pair[0]}/${pair[1]}" => { key = pair[0], api = pair[1] }
  }

  runtime_roles = {
    for pair in flatten([
      for k, p in var.projects : [
        for r in distinct(concat(local.runtime_base_roles, p.extra_runtime_roles)) : { key = k, role = r }
      ]
    ]) : "${pair.key}/${pair.role}" => pair
  }

  regions = { for k, p in var.projects : k => coalesce(p.region, var.default_region) }
}

resource "google_project" "this" {
  for_each = var.projects

  project_id      = each.value.project_id
  name            = each.value.project_id
  folder_id       = each.value.folder_id
  billing_account = var.billing_account

  auto_create_network = false
  deletion_policy     = "PREVENT"

  labels = {
    owner           = each.value.owner
    cost_center     = each.value.cost_center
    env             = each.value.env
    vend_request_id = each.value.vend_request_id
  }
}

resource "google_project_service" "apis" {
  for_each = local.project_apis

  project            = google_project.this[each.value.key].project_id
  service            = each.value.api
  disable_on_destroy = false
}

resource "google_service_account" "runtime" {
  for_each = var.projects

  project      = google_project.this[each.key].project_id
  account_id   = "agent-runtime"
  display_name = "Agent runtime (least privilege)"

  depends_on = [google_project_service.apis]
}

resource "google_project_iam_member" "runtime" {
  for_each = local.runtime_roles

  project = google_project.this[each.value.key].project_id
  role    = each.value.role
  member  = "serviceAccount:${google_service_account.runtime[each.value.key].email}"
}

resource "google_billing_budget" "this" {
  for_each = var.projects

  billing_account = var.billing_account
  display_name    = "${each.value.project_id}-budget"

  budget_filter {
    projects = ["projects/${google_project.this[each.key].number}"]
  }

  amount {
    specified_amount {
      currency_code = var.billing_budget_currency
      units         = tostring(floor(each.value.budget_cap))
    }
  }

  dynamic "threshold_rules" {
    for_each = [0.5, 0.9, 1.0]
    content {
      threshold_percent = threshold_rules.value
      spend_basis       = "CURRENT_SPEND"
    }
  }

  dynamic "all_updates_rule" {
    for_each = length(each.value.notification_channels) > 0 ? [1] : []
    content {
      monitoring_notification_channels = each.value.notification_channels
      disable_default_iam_recipients   = false
    }
  }

  depends_on = [google_project_service.apis]
}

resource "google_compute_network" "vpc" {
  for_each = var.projects

  project                 = google_project.this[each.key].project_id
  name                    = "agent-vpc"
  auto_create_subnetworks = false

  depends_on = [google_project_service.apis]
}

resource "google_compute_subnetwork" "private" {
  for_each = var.projects

  project                  = google_project.this[each.key].project_id
  name                     = "agent-private"
  region                   = local.regions[each.key]
  network                  = google_compute_network.vpc[each.key].id
  ip_cidr_range            = var.subnet_cidr
  private_ip_google_access = true
}

resource "google_compute_router" "nat" {
  for_each = var.projects

  project = google_project.this[each.key].project_id
  name    = "agent-router"
  region  = local.regions[each.key]
  network = google_compute_network.vpc[each.key].id
}

resource "google_compute_router_nat" "nat" {
  for_each = var.projects

  project                            = google_project.this[each.key].project_id
  name                               = "agent-nat"
  region                             = local.regions[each.key]
  router                             = google_compute_router.nat[each.key].name
  nat_ip_allocate_option             = "AUTO_ONLY"
  source_subnetwork_ip_ranges_to_nat = "ALL_SUBNETWORKS_ALL_IP_RANGES"

  log_config {
    enable = true
    filter = "ERRORS_ONLY"
  }
}

module "workstation" {
  source   = "../cloud-workstation"
  for_each = var.projects

  project_id                  = google_project.this[each.key].project_id
  region                      = local.regions[each.key]
  network                     = google_compute_network.vpc[each.key].id
  subnetwork                  = google_compute_subnetwork.private[each.key].id
  container_image             = var.container_image
  machine_type                = each.value.machine_type
  developer_members           = each.value.developer_members
  disable_public_ip_addresses = true

  depends_on = [google_project_service.apis, google_compute_router_nat.nat]
}
