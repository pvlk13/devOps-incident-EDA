variable "function_name" {}
variable "role_arn" {}
variable "handler" {}
variable "runtime" {}
variable "filename" {}
variable "environment" {
  type = map(string)
  default = {}
}