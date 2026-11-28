variable "ad_domain" {
  type        = string
  description = "On-premises Active Directory DNS domain name"
}

variable "node_count" {
  type        = number
  description = "Number of Active Directory DNS forwarder nodes"
  default     = 6
  validation {
    condition     = var.node_count >= 2 && var.node_count <= 32
    error_message = "node_count must be between 2 and 32."
  }
}
