#---------------------------------------------------------------------------------------------------
# Observability
#---------------------------------------------------------------------------------------------------

variable "module_name" {
  sensitive   = false
  type        = string
  description = "Kubernetes Module Name"
  default     = "observability"
}

variable "domain" {
  sensitive   = false
  type        = string
  description = "Domain Name"
  default     = "jessica.com"
}

variable "subdomain" {
  sensitive   = false
  type        = string
  description = "Subdomains Name"
  default     = "grafz"
}
