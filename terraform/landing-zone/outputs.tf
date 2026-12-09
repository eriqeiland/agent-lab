output "enforced_policies" {
  description = "Folder-level Org Policies enforced by this module."
  value = [
    google_org_policy_policy.disable_search_grounding.name,
    google_org_policy_policy.disable_sa_key_creation.name,
    google_org_policy_policy.restrict_locations_us.name,
    google_org_policy_policy.deny_maps_grounding_api.name,
  ]
}

output "budget_name" {
  description = "Created billing budget resource name."
  value       = google_billing_budget.project_budget.name
}
