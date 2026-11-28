output "dns_evidence_vault_descriptor" {
  value = {
    retention_days = var.retention_days
    immutable_log  = true
  }
}
