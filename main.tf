module "lambda_function" {
  source  = "terraform-aws-modules/lambda/aws"
  version = "8.7.0"

  lambda_at_edge = false

  function_name = var.function_name
  description   = var.description
  handler       = "index.lambda_handler"
  runtime       = "python3.13"

  source_path = "${path.module}/src"

  attach_cloudwatch_logs_policy     = true
  cloudwatch_logs_retention_in_days = 30

  timeout = 120
  publish = true

  environment_variables = {
    REGION                = var.region
    DASHBOARD_NAME        = var.dashboard_name
    SENDER_EMAIL          = var.sender_email
    RECIPIENT_EMAILS      = var.recipient_emails
    EMAIL_SUBJECT_PREFIX  = var.email_subject_prefix
  }

  attach_policy_statements = true
  policy_statements = {
    cloudwatch = {
      effect = "Allow"
      actions = [
        "cloudwatch:GetDashboard",
        "cloudwatch:GetMetricWidgetImage",
      ]
      resources = ["*"]
    }
    ses = {
      effect    = "Allow"
      actions   = ["ses:SendRawEmail"]
      resources = ["*"]
    }
  }

  allowed_triggers = {
    DailyEmailRule = {
      principal  = "events.amazonaws.com"
      source_arn = aws_cloudwatch_event_rule.this.arn
    }
  }

  tags = var.tags
}

##################################
# Cloudwatch Events (EventBridge)
##################################
resource "aws_cloudwatch_event_rule" "this" {
  name                = var.function_name
  description         = var.description
  schedule_expression = var.cron_expression
}

resource "aws_cloudwatch_event_target" "this" {
  rule = aws_cloudwatch_event_rule.this.name
  arn  = module.lambda_function.lambda_function_arn
}
