variable "folder_id" {
  description = "Numeric Assured Workloads folder ID (without 'folders/' prefix)."
  type        = string
}

variable "project_id" {
  description = "Target Google Cloud project ID inside the Assured Workloads folder."
  type        = string
}

variable "billing_account" {
  description = "Billing account ID (XXXXXX-XXXXXX-XXXXXX) for the monthly budget alert."
  type        = string
}

variable "monthly_budget_usd" {
  description = "Monthly budget threshold in USD (alerts at 50%, 90%, 100%)."
  type        = number
  default     = 500
}

variable "allowed_locations" {
  description = "Allowed GCP resource locations (US-only for FedRAMP Moderate / High)."
  type        = list(string)
  default     = ["in:us-locations"]
}
