provider "aws" {
  region = "eu-west-1"
}

# Event Bus
module "event_bus" {
  source   = "../../modules/event_bus"
  bus_name = "incident-bus"
}

# IAM role
module "lambda_role" {
  source = "../../modules/iam_role"
  name   = "lambda-execution-role-dev"
}

# Synthetic Producer
module "synthetic_producer" {
  source        = "../../modules/lambda_service"
  function_name = "synthetic-producer-dev"
  role_arn      = module.lambda_role.role_arn
  handler       = "services.synthetic_producer.handler.main"
  runtime       = "python3.12"
  filename      = "../../../build/synthetic-producer.zip"

  environment = {
    EVENT_BUS_NAME = module.event_bus.bus_name
  }
}

# Incident Ingestor

module "incident_ingestor" {
  source        = "../../modules/lambda_service"
  function_name = "incident-ingestor-dev"
  role_arn      = module.lambda_role.role_arn
  handler       = "services.incident_ingestor.handler.main"
  runtime       = "python3.12"
  filename      = "../../../build/incident-ingestor.zip"

  environment = {
    INCIDENT_TABLE = module.incidents_table.table_name
  }
}

resource "aws_lambda_permission" "allow_eventbridge" {
  statement_id  = "AllowExecutionFromEventBridge"
  action        = "lambda:InvokeFunction"
  function_name = module.incident_ingestor.lambda_arn
  principal     = "events.amazonaws.com"
  # this important 
  source_arn    = aws_cloudwatch_event_rule.incident_detected.arn
}
resource "aws_cloudwatch_event_rule" "incident_detected" {
  name           = "incident-detected-rule"
  event_bus_name = module.event_bus.bus_name

  event_pattern = jsonencode({
    source      = ["devops.incident"]
    "detail-type" = ["incident.detected"]
  })
}

resource "aws_cloudwatch_event_target" "to_ingestor" {
  rule           = aws_cloudwatch_event_rule.incident_detected.name
  event_bus_name = module.event_bus.bus_name
  target_id      = "incident-ingestor"
  arn            = module.incident_ingestor.lambda_arn
}
module "incidents_table" {
  source     = "../../modules/dynamodb_table"
  table_name = "incidents-dev"
  hash_key   = "incident_id"
}
