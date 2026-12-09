# Optional folder-level v2 Org Policies (free; enabled whenever var.folder_id is set).
# Works with a normal GCP folder OR an Assured Workloads folder — no Assured Workloads required.

locals {
  enable_folder_policies = var.folder_id != ""
}

resource "google_org_policy_policy" "disable_search_grounding" {
  count  = local.enable_folder_policies ? 1 : 0
  name   = "folders/${var.folder_id}/policies/vertexai.disableGenAIGoogleSearchGrounding"
  parent = "folders/${var.folder_id}"

  spec {
    rules {
      enforce = "TRUE"
    }
  }
}

resource "google_org_policy_policy" "disable_sa_key_creation" {
  count  = local.enable_folder_policies ? 1 : 0
  name   = "folders/${var.folder_id}/policies/iam.disableServiceAccountKeyCreation"
  parent = "folders/${var.folder_id}"

  spec {
    rules {
      enforce = "TRUE"
    }
  }
}

resource "google_org_policy_policy" "restrict_locations_us" {
  count  = local.enable_folder_policies ? 1 : 0
  name   = "folders/${var.folder_id}/policies/gcp.resourceLocations"
  parent = "folders/${var.folder_id}"

  spec {
    rules {
      values {
        allowed_values = var.allowed_locations
      }
    }
  }
}

resource "google_org_policy_policy" "deny_maps_grounding_api" {
  count  = local.enable_folder_policies ? 1 : 0
  name   = "folders/${var.folder_id}/policies/gcp.restrictServiceUsage"
  parent = "folders/${var.folder_id}"

  spec {
    inherit_from_parent = true
    rules {
      values {
        denied_values = ["mapsgrounding.googleapis.com"]
      }
    }
  }
}

# Monthly Billing Budget Alert (free; alerts warn, they do not stop spending)
resource "google_billing_budget" "project_budget" {
  billing_account = var.billing_account
  display_name    = "agent-platform-${var.project_id}"

  budget_filter {
    projects = ["projects/${var.project_id}"]
  }

  amount {
    specified_amount {
      currency_code = "USD"
      units         = tostring(var.monthly_budget_usd)
    }
  }

  threshold_rules {
    threshold_percent = 0.5
  }
  threshold_rules {
    threshold_percent = 0.9
  }
  threshold_rules {
    threshold_percent = 1.0
  }
}
