variable "folder_id" {
  description = "Optional numeric GCP folder ID (without 'folders/' prefix) for folder-level Org Policies. Leave empty for a lean single-project landing zone ($0 idle)."
  type        = string
  default     = ""
}

variable "project_id" {
  description = "Target Google Cloud project ID."
  type        = string
}

variable "billing_account" {
  description = "Billing account ID (XXXXXX-XXXXXX-XXXXXX) for the monthly budget alert."
  type        = string
}

variable "monthly_budget_usd" {
  description = "Monthly budget threshold in USD (alerts at 50%, 90%, 100%)."
  type        = number
  default     = 20
}

variable "allowed_locations" {
  description = "Allowed GCP resource locations when folder_id is set (US-only for FedRAMP Moderate / High)."
  type        = list(string)
  default     = ["in:us-locations"]
}
