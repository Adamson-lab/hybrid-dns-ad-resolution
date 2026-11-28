output "ad_dns_forwarder_pool_descriptor" {
  value = {
    ad_domain  = var.ad_domain
    node_count = var.node_count
    managed_by = "hybriddnsctl"
  }
}
