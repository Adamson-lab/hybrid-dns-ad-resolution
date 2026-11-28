variable "cloud_zone" {
  type        = string
  description = "Cloud private DNS or PrivateLink zone name"
}

variable "target_qps" {
  type        = number
  description = "Target queries per second for private DNS resolution"
  default     = 40000
}
