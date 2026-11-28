output "dnssec_key_signer_descriptor" {
  value = {
    max_replication_lag_sec = var.max_replication_lag_sec
    dnssec_enforced         = true
  }
}
