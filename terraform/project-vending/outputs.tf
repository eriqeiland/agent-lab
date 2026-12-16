output "projects" {
  description = "Vended projects keyed by vend key."
  value = {
    for k, p in google_project.this : k => {
      project_id                  = p.project_id
      project_number              = p.number
      runtime_service_account     = google_service_account.runtime[k].email
      workstation_service_account = module.workstation[k].workstation_service_account
      workstation_cluster_name    = module.workstation[k].workstation_cluster_name
      workstation_config_name     = module.workstation[k].workstation_config_name
      network                     = google_compute_network.vpc[k].id
      subnetwork                  = google_compute_subnetwork.private[k].id
    }
  }
}
