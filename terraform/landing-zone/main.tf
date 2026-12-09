# Folder-level v2 Org Policies (ADR-003 / WBS T-1.2)

resource "google_org_policy_policy" "disable_search_grounding" {
  name   = "folders/${var.folder_id}/policies/vertexai.disableGenAIGoogleSearchGrounding"
  parent = "folders/${var.folder_id}"

  spec {
    rules {
      enforce = "TRUE"
    }
  }
}

resource "google_org_policy_policy" "disable_sa_key_creation" {
  name   = "folders/${var.folder_id}/policies/iam.disableServiceAccountKeyCreation"
  parent = "folders/${var.folder_id}"

  spec {
    rules {
      enforce = "TRUE"
    }
  }
}

resource "google_org_policy_policy" "restrict_locations_us" {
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

# Monthly Billing Budget Alert (alerts warn; they do not stop spending)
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
