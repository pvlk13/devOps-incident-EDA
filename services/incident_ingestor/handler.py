import json
import os
from datetime import datetime, timezone

import boto3

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["INCIDENT_TABLE"])


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def main(event, context):
    print("Received event:")
    print(json.dumps(event, indent=2))

    detail = event.get("detail", {})

    item = {
        "incident_id": detail["incident_id"],
        "correlation_id": detail.get("correlation_id"),
        "severity": detail.get("severity"),
        "producer": detail.get("producer"),
        "category": detail.get("category"),
        "summary": detail.get("summary"),
        "resource": detail.get("resource"),
        "signal": detail.get("signal"),
        "status": "detected",
        "detected_at": detail.get("detected_at"),
        "created_at": utc_now(),
        "updated_at": utc_now()
    }

    table.put_item(Item=item)

    print("Saved incident to DynamoDB:")
    print(json.dumps(item, indent=2))

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "incident stored",
            "incident_id": item["incident_id"]
        })
    }