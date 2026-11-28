terraform {
  required_version = ">= 1.6.0"
}

module "ad_forwarders" {
  source     = "../../modules/ad-dns-forwarder-pool"
  ad_domain  = "corp.adamson.internal"
  node_count = 6
}

module "cloud_private_dns" {
  source     = "../../modules/cloud-private-dns-zone"
  cloud_zone = "privatelink.us-east-1.amazonaws.com"
  target_qps = 40000
}

module "split_router" {
  source         = "../../modules/split-horizon-router"
  max_latency_ms = 15.0
}

module "dnssec_signer" {
  source                  = "../../modules/dnssec-key-signer"
  max_replication_lag_sec = 120
}

module "evidence_vault" {
  source         = "../../modules/dns-evidence-vault"
  retention_days = 365
}

output "hybrid_dns_ad_topology" {
  value = {
    ad_forwarders     = module.ad_forwarders.ad_dns_forwarder_pool_descriptor
    cloud_private_dns = module.cloud_private_dns.cloud_private_dns_zone_descriptor
    split_router      = module.split_router.split_horizon_router_descriptor
    dnssec_signer     = module.dnssec_signer.dnssec_key_signer_descriptor
    evidence_vault    = module.evidence_vault.dns_evidence_vault_descriptor
  }
}
