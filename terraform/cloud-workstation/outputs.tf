output "workstation_service_account" {
  description = "Least-privilege Zone-0 runtime service account attached to workstation VMs."
  value       = google_service_account.workstation.email
}

output "workstation_cluster_name" {
  description = "Full resource name of the Cloud Workstations cluster."
  value       = google_workstations_workstation_cluster.dev_cluster.name
}

output "workstation_config_name" {
  description = "Full resource name of the Cloud Workstations configuration."
  value       = google_workstations_workstation_config.dev_config.name
}
