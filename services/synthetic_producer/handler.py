import os
import json
import boto3

from shared.python.event_schema import build_incident_detected_event, Resource, Signal

events = boto3.client("events")


def main(event, context):
    incident_event = build_incident_detected_event(
        severity="high",
        producer="synthetic.test",
        category="availability",
        summary="Synthetic incident for pipeline testing",
        resource=Resource(
            type="lambda",
            name="orders-api-handler",
            region=os.environ.get("AWS_REGION", "eu-west-1"),
            account_id="123456789012",
        ),
        signal=Signal(
            source_type="synthetic",
            alarm_name="synthetic-incident-test",
            metric_name="Errors",
            namespace="Custom/IncidentDemo",
            threshold=1,
            observed_value=5,
        ),
        raw_event_ref=None,
    )

    response = events.put_events(Entries=[incident_event])

    return {
        "statusCode": 200,
        "body": json.dumps(response),
    }