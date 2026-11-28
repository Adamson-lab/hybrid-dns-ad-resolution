output "split_horizon_router_descriptor" {
  value = {
    max_latency_ms       = var.max_latency_ms
    split_brain_guarded  = true
  }
}
