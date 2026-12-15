# Least-privilege IAM bindings for the dedicated per-service runtime SA (Audit F2.3).

locals {
  runtime_sa_member = "serviceAccount:${google_service_account.runtime.email}"
  runtime_roles = toset([
    "roles/aiplatform.user",
    "roles/cloudtrace.agent",
    "roles/monitoring.metricWriter",
    "roles/logging.logWriter",
  ])
}

resource "google_project_iam_member" "runtime_least_privilege" {
  for_each = local.runtime_roles
  project  = var.project_id
  role     = each.value
  member   = local.runtime_sa_member
}

resource "google_secret_manager_secret_iam_member" "runtime_secret_accessor" {
  count     = var.secret_id != "" ? 1 : 0
  project   = var.project_id
  secret_id = var.secret_id
  role      = "roles/secretmanager.secretAccessor"
  member    = local.runtime_sa_member
}

resource "google_cloud_run_v2_service_iam_member" "explicit_invokers" {
  for_each = toset(var.invoker_members)
  project  = var.project_id
  location = var.region
  name     = google_cloud_run_v2_service.agent.name
  role     = "roles/run.invoker"
  member   = each.value
}
