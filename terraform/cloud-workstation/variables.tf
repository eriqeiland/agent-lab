variable "project_id" {
  description = "GCP project ID hosting the Zone-0 Cloud Workstations cluster."
  type        = string
}

variable "region" {
  description = "US region for Cloud Workstations (e.g. us-central1)."
  type        = string
  default     = "us-central1"
}

variable "cluster_id" {
  description = "Cloud Workstations cluster ID."
  type        = string
  default     = "agent-dev-cluster"
}

variable "config_id" {
  description = "Cloud Workstations configuration ID."
  type        = string
  default     = "agent-dev-config"
}

variable "network" {
  description = "Self-link of the VPC network for Cloud Workstations."
  type        = string
}

variable "subnetwork" {
  description = "Self-link of the private subnetwork for Cloud Workstations."
  type        = string
}

variable "container_image" {
  description = "Golden Artifact Registry container image pinned by digest (ADK + harness tools)."
  type        = string
  default     = "us-central1-docker.pkg.dev/cloud-workstations-images/predefined/code-oss:latest"
}

variable "machine_type" {
  description = "Compute Engine machine type for each developer workstation."
  type        = string
  default     = "e2-standard-4"
}

variable "idle_timeout" {
  description = "Automatic shutdown after developer inactivity (cost guardrail, default 30 min)."
  type        = string
  default     = "1800s"
}

variable "running_timeout" {
  description = "Hard maximum session runtime before automatic stop (default 12 hr)."
  type        = string
  default     = "43200s"
}

variable "enable_private_endpoint" {
  description = "Set true for Regulated mode (private cluster endpoint only; false for Lean mode)."
  type        = bool
  default     = false
}

variable "disable_public_ip_addresses" {
  description = "Prevent workstation VMs from receiving external public IP addresses."
  type        = bool
  default     = true
}

variable "regional_cmek_key_id" {
  description = "Optional regional Cloud KMS CryptoKey ID for persistent home disk encryption."
  type        = string
  default     = null
}

variable "developer_members" {
  description = "Tenant IAM principals (e.g. group:agent-devs@<ORG_DOMAIN>) granted roles/workstations.user."
  type        = list(string)
  default     = []

  validation {
    condition     = !contains(var.developer_members, "allUsers") && !contains(var.developer_members, "allAuthenticatedUsers")
    error_message = "Public access (allUsers / allAuthenticatedUsers) is prohibited on Cloud Workstations."
  }
}
