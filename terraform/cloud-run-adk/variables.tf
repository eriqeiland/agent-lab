variable "project_id" {
  description = "Runtime GCP project ID inside the Assured Workloads folder."
  type        = string
}

variable "region" {
  description = "US region matching the regional CMEK key and VPC subnet."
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
  description = "Shared VPC network self-link or name for Direct VPC egress."
  type        = string
}

variable "vpc_subnetwork" {
  description = "Private subnet self-link or name for Direct VPC egress."
  type        = string
}

variable "regional_cmek_key_id" {
  description = "Regional Cloud KMS CryptoKey ID for encrypting container/volume data."
  type        = string
}

variable "max_instance_count" {
  description = "Hard scaling cap (cost guardrail)."
  type        = number
  default     = 5
}

variable "mcp_internal_url" {
  description = "Internal DNS seam (e.g. https://mcp.internal.cascadia.invalid) for Phase 3 gateway swap."
  type        = string
  default     = ""
}
