output "enforced_policies" {
  description = "Folder-level Org Policies enforced by this module (empty in lean single-project mode)."
  value = local.enable_folder_policies ? [
    google_org_policy_policy.disable_search_grounding[0].name,
    google_org_policy_policy.disable_sa_key_creation[0].name,
    google_org_policy_policy.restrict_locations_us[0].name,
    google_org_policy_policy.deny_maps_grounding_api[0].name,
  ] : []
}

output "budget_name" {
  description = "Created billing budget resource name."
  value       = google_billing_budget.project_budget.name
}
