variable "function_name" {
  description = "Lambda function name"
  type        = string
  default     = "cwdashboard-email"
}

variable "description" {
  description = "Description of the Lambda function and EventBridge rule"
  type        = string
  default     = "daily email of a CloudWatch dashboard via SES"
}

variable "region" {
  description = "AWS region for CloudWatch and SES clients"
  type        = string
  default     = "eu-west-1"
}

variable "dashboard_name" {
  description = "Name of the CloudWatch dashboard to email"
  type        = string
}

variable "sender_email" {
  description = "SES verified sender email address"
  type        = string
}

variable "recipient_emails" {
  description = "Comma-separated list of recipient email addresses"
  type        = string
}

variable "email_subject_prefix" {
  description = "Prefix for the email subject. The full subject will be '<prefix>: <dashboard_name> - <date>'"
  type        = string
  default     = "CloudWatch Dashboard"
}

variable "cron_expression" {
  description = "EventBridge cron expression for the schedule (UTC)"
  type        = string
  default     = "cron(0 7 * * ? *)"
}

variable "tags" {
  description = "A map of tags to assign to all resources"
  type        = map(string)
  default     = {}
}
