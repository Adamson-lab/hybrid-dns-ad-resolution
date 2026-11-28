output "cloud_private_dns_zone_descriptor" {
  value = {
    cloud_zone = var.cloud_zone
    target_qps = var.target_qps
    managed_by = "hybriddnsctl"
  }
}
