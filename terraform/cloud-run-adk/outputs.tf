output "service_uri" {
  description = "Internal Cloud Run service URI."
  value       = google_cloud_run_v2_service.agent.uri
}

output "runtime_service_account_email" {
  description = "Dedicated runtime service account email (grant only dataset/secret roles needed)."
  value       = google_service_account.runtime.email
}
