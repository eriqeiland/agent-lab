variable "project_id" {
  description = "KMS host project ID inside the Assured Workloads folder."
  type        = string
}

variable "region" {
  description = "Single US region for regional CMEK (Vertex AI, Cloud SQL, Cloud Run/AR)."
  type        = string
  default     = "us-central1"
}

variable "rotation_period" {
  description = "Automatic key rotation period (default 90 days)."
  type        = string
  default     = "7776000s"
}
