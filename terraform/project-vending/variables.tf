variable "billing_account" {
  description = "Billing account ID to attach to vended projects (<BILLING_ACCOUNT>)."
  type        = string
}

variable "billing_budget_currency" {
  description = "Currency code for budgets."
  type        = string
  default     = "USD"
}

variable "max_budget_cap" {
  description = "Organization-wide ceiling for any single project's monthly budget cap."
  type        = number
  default     = 500
}

variable "default_region" {
  description = "Default US region for vended resources."
  type        = string
  default     = "us-central1"
}

variable "subnet_cidr" {
  description = "Default private subnet CIDR (per-project VPC, so overlap is not an issue)."
  type        = string
  default     = "10.10.0.0/20"
}

variable "container_image" {
  description = "Golden Artifact Registry image for workstations (pin by digest)."
  type        = string
  default     = "us-central1-docker.pkg.dev/cloud-workstations-images/predefined/code-oss:latest"
}

variable "projects" {
  description = "Map of vend key => project definition. One apply vends one project per entry."
  type = map(object({
    project_id            = string
    folder_id             = string
    owner                 = string
    cost_center           = string
    env                   = string
    vend_request_id       = string
    budget_cap            = number
    region                = optional(string)
    machine_type          = optional(string, "e2-standard-4")
    developer_members     = optional(list(string), [])
    extra_runtime_roles   = optional(list(string), [])
    notification_channels = optional(list(string), [])
  }))

  validation {
    condition     = alltrue([for p in values(var.projects) : can(regex("^[a-z][a-z0-9-]{4,28}[a-z0-9]$", p.project_id))])
    error_message = "project_id must be 6-30 chars, lowercase letters, digits, hyphens, starting with a letter and not ending with a hyphen."
  }

  validation {
    condition     = alltrue([for p in values(var.projects) : p.budget_cap > 0 && p.budget_cap <= var.max_budget_cap])
    error_message = "Each budget_cap must be > 0 and <= max_budget_cap."
  }

  validation {
    condition = alltrue([
      for p in values(var.projects) : alltrue([
        for m in concat(p.developer_members, p.extra_runtime_roles) :
        !contains(["allUsers", "allAuthenticatedUsers"], m)
      ])
    ])
    error_message = "allUsers / allAuthenticatedUsers are prohibited in developer_members and extra_runtime_roles."
  }

  validation {
    condition = alltrue([
      for p in values(var.projects) : alltrue([
        for r in p.extra_runtime_roles : !contains(["roles/owner", "roles/editor"], r)
      ])
    ])
    error_message = "roles/owner and roles/editor are prohibited for runtime service accounts."
  }

  validation {
    condition     = alltrue([for p in values(var.projects) : contains(["dev", "test", "prod"], p.env)])
    error_message = "env must be one of dev, test, prod."
  }
}
