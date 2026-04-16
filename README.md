# cwdashboard-email Terraform module

Terraform module that emails a snapshot of an Amazon CloudWatch dashboard on a scheduled basis using AWS Lambda, Amazon EventBridge, and Amazon SES.  
It's a terraform version of [this AWS blog article](https://aws.amazon.com/blogs/mt/how-to-email-your-amazon-cloudwatch-dashboard/).  
I found it useful to sending a daily report to non-technical staff who don't have access to the aws console.

## How it works

1. An **EventBridge rule** fires on the configured cron schedule.
2. It triggers a **Python 3.13 Lambda function** that:
   - Fetches the dashboard definition via `cloudwatch:GetDashboard`.
   - Renders each metric widget to a PNG image via `cloudwatch:GetMetricWidgetImage`.
   - Sorts widgets alphabetically by title.
   - Builds an HTML email with the images embedded inline.
   - Sends the email via `ses:SendRawEmail`.

> **Prerequisites**
> - The sender address must be verified in Amazon SES (or the account must be out of SES sandbox).
> - All recipient addresses must be verified if the account is still in SES sandbox.

## Usage

```hcl
module "cwdashboard_email" {
  source = "davidegiunchi/cwdashboard-email"

  dashboard_name   = "main"
  sender_email     = "report@example.com"
  recipient_emails = "alice@example.com,bob@example.com"

  # every weekday at 09:00 CET (07:00 UTC in summer)
  cron_expression = "cron(0 7 ? * MON-FRI *)"

  tags = {
    cost-center = "myteam"
    Environment = "production"
  }
}
```

### Minimal example (single recipient, default schedule)

```hcl
module "cwdashboard_email" {
  source = "davidegiunchi/cwdashboard-email"

  dashboard_name   = "main"
  sender_email     = "report@example.com"
  recipient_emails = "oncall@example.com"
}
```

### Custom function name and multiple recipients

```hcl
module "cwdashboard_email" {
  source = "davidegiunchi/cwdashboard-email"

  function_name    = "infra-dashboard-email"
  description      = "daily infra dashboard report"
  dashboard_name   = "infra-overview"
  sender_email     = "noreply@example.com"
  recipient_emails = "team-a@example.com,team-b@example.com,manager@example.com"
  cron_expression  = "cron(0 8 * * ? *)"

  tags = {
    cost-center = "ops"
    Environment = "production"
  }
}
```

### Custom email subject prefix

```hcl
module "cwdashboard_email" {
  source = "../../modules/cwdashboard-email"

  dashboard_name        = "main"
  sender_email          = "report@example.com"
  recipient_emails      = "management@example.com"
  email_subject_prefix  = "Daily Infrastructure Report"
}
```

The email subject will be: `Daily Infrastructure Report: main - 2026-04-15`

## Requirements

| Name | Version |
|------|---------|
| terraform | ~> 1.5 |
| aws | ~> 6.0 |

## Providers

| Name | Version |
|------|---------|
| aws | ~> 6.0 |

## Modules

| Name | Source | Version |
|------|--------|---------|
| lambda\_function | terraform-aws-modules/lambda/aws | 8.7.0 |

## Resources

| Name | Type |
|------|------|
| aws\_cloudwatch\_event\_rule.this | resource |
| aws\_cloudwatch\_event\_target.this | resource |

## Inputs

| Name | Description | Type | Default | Required |
|------|-------------|------|---------|:--------:|
| dashboard\_name | Name of the CloudWatch dashboard to email | `string` | n/a | yes |
| sender\_email | SES verified sender email address | `string` | n/a | yes |
| recipient\_emails | Comma-separated list of recipient email addresses | `string` | n/a | yes |
| function\_name | Lambda function name | `string` | `"cwdashboard-email"` | no |
| description | Description of the Lambda function and EventBridge rule | `string` | `"daily email of a CloudWatch dashboard via SES"` | no |
| region | AWS region for CloudWatch and SES clients | `string` | `"eu-west-1"` | no |
| email\_subject\_prefix | Prefix for the email subject. Full subject: `<prefix>: <dashboard_name> - <date>` | `string` | `"CloudWatch Dashboard"` | no |
| cron\_expression | EventBridge cron expression for the schedule (UTC) | `string` | `"cron(0 7 * * ? *)"` | no |
| tags | A map of tags to assign to all resources | `map(string)` | `{}` | no |

## Outputs

| Name | Description |
|------|-------------|
| lambda\_function\_arn | The ARN of the Lambda Function |
| lambda\_function\_name | The name of the Lambda Function |
| lambda\_role\_arn | The ARN of the IAM role created for the Lambda Function |
| lambda\_cloudwatch\_log\_group\_name | The name of the CloudWatch Log Group |
| eventbridge\_rule\_arn | The ARN of the EventBridge rule |

## IAM permissions

The module creates an IAM role for the Lambda function and attaches the following permissions inline:

| Action | Resource | Purpose |
|--------|----------|---------|
| `cloudwatch:GetDashboard` | `*` | Read the dashboard widget definitions |
| `cloudwatch:GetMetricWidgetImage` | `*` | Render each metric widget as a PNG |
| `ses:SendRawEmail` | `*` | Send the HTML email with embedded images |

## Cron expression examples

EventBridge cron expressions use **UTC** time and follow the format `cron(Minutes Hours Day-of-month Month Day-of-week Year)`.

| Schedule | Expression |
|----------|-----------|
| Every day at 07:00 UTC (09:00 CET summer) | `cron(0 7 * * ? *)` |
| Weekdays only at 07:00 UTC | `cron(0 7 ? * MON-FRI *)` |
| Every day at 06:00 UTC (08:00 CET winter) | `cron(0 6 * * ? *)` |

## Authors

Module managed by [Davide Giunchi](https://github.com/davidegiunchi).

## License

Apache-2.0 Licensed. See [LICENSE](LICENSE).
