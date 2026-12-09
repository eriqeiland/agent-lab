output "us_multi_region_key_id" {
  description = "CMEK key ID for Gemini Enterprise (us), US GCS buckets, and US BigQuery datasets."
  value       = google_kms_crypto_key.us_multi_region_key.id
}

output "regional_key_id" {
  description = "CMEK key ID for regional Vertex AI, Cloud SQL, Cloud Run/AR, and future Agent Engine."
  value       = google_kms_crypto_key.regional_key.id
}
