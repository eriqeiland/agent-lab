variable "project_id" {
  description = "Runtime GCP project ID."
  type        = string
}

variable "region" {
  description = "US region for Cloud Run (matches regional CMEK / VPC subnet when enabled)."
  type        = string
  default     = "us-central1"
}

variable "service_name" {
  description = "Cloud Run service name (e.g. cascadia-policy-agent or cascadia-mcp-server)."
  type        = string
}

variable "image_uri" {
  description = "Artifact Registry container image URI pinned by digest."
  type        = string
}

variable "vpc_network" {
  description = "Optional Shared VPC network for Direct VPC egress. Leave empty for lean mode ($0 idle)."
  type        = string
  default     = ""
}

variable "vpc_subnetwork" {
  description = "Optional private subnet for Direct VPC egress. Leave empty for lean mode ($0 idle)."
  type        = string
  default     = ""
}

variable "regional_cmek_key_id" {
  description = "Optional regional Cloud KMS CryptoKey ID. Leave null for Google-managed encryption ($0)."
  type        = string
  default     = null
}

variable "max_instance_count" {
  description = "Hard scaling cap (cost guardrail)."
  type        = number
  default     = 2
}

variable "mcp_internal_url" {
  description = "Internal DNS seam (e.g. https://mcp.internal.cascadia.invalid) for Phase 3 gateway swap."
  type        = string
  default     = ""
}

variable "secret_id" {
  description = "Optional Secret Manager secret ID granted least-privilege secretAccessor to the runtime SA."
  type        = string
  default     = ""
}

variable "invoker_members" {
  description = "Explicit IAM members granted roles/run.invoker (never allUsers)."
  type        = list(string)
  default     = []

  validation {
    condition     = !contains(var.invoker_members, "allUsers") && !contains(var.invoker_members, "allAuthenticatedUsers")
    error_message = "Public Cloud Run access (allUsers / allAuthenticatedUsers) is prohibited."
  }
}
