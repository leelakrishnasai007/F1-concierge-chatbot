import os
import json
import time
import boto3
from datetime import datetime

dynamodb = boto3.resource("dynamodb")
sns = boto3.client("sns")

TABLE_NAME = os.environ.get("TABLE_NAME", "")
SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN", "")
SIMULATE_SECONDS = int(os.environ.get("SIMULATE_SECONDS", "0"))

table = dynamodb.Table(TABLE_NAME) if TABLE_NAME else None


def _now_iso():
    return datetime.utcnow().isoformat() + "Z"


def process_driver_stats(msg: dict) -> dict:
    """
    Pretend to fetch F1 stats. In Week 3 you’d call an API here.
    We return a fake result to store in DynamoDB.
    """
    driver = msg.get("driver", "Unknown")
    if SIMULATE_SECONDS > 0:
        time.sleep(SIMULATE_SECONDS)

    # Fake data to show something lands in DynamoDB
    result = {
        "driver": driver,
        "wins": 54,           # demo number
        "podiums": 180,       # demo number
        "lastUpdated": _now_iso()
    }
    return result


def handle_message(body: str):
    msg = json.loads(body)

    # We’ll use the SQS message’s timestamp or generate our own request id
    request_id = msg.get("timestamp") or f"req-{int(time.time()*1000)}"

    if msg.get("type") == "DriverStatsRequest":
        result = process_driver_stats(msg)

        # Write to DynamoDB (partition key must be RequestID)
        item = {
            "RequestID": request_id,
            "RequestType": "DriverStatsRequest",
            "Driver": msg.get("driver"),
            "UserId": msg.get("userId", "unknown"),
            "Status": "COMPLETED",
            "Result": result,
            "ProcessedAt": _now_iso()
        }
        if not table:
            print("[LF2] TABLE_NAME missing!")
        else:
            resp = table.put_item(Item=item)
            print("[LF2] PutItem status:",
                  resp.get("ResponseMetadata", {}).get("HTTPStatusCode"))

        # Notify via SNS (simple message)
        if SNS_TOPIC_ARN:
            text = f"Your F1 request is ready: {msg.get('driver')} → wins {result['wins']}, podiums {result['podiums']}."
            try:
                sns.publish(TopicArn=SNS_TOPIC_ARN, Message=text, Subject="F1 Stats Ready")
                print("[LF2] Published SNS")
            except Exception as e:
                print("[LF2] SNS error:", repr(e))
        else:
            print("[LF2] SNS_TOPIC_ARN not set.")
    else:
        print("[LF2] Unknown message type:", msg.get("type"))


def lambda_handler(event, context):
    # SQS trigger: records is a list of SQS messages
    records = event.get("Records", [])
    print(f"[LF2] Received {len(records)} message(s)")

    for r in records:
        try:
            body = r.get("body", "{}")
            print("[LF2] Body:", body)
            handle_message(body)
        except Exception as e:
            # If an error is raised, Lambda will NOT delete the message;
            # SQS will retry until visibility timeout expires.
            print("[LF2] Error:", repr(e))

    return {"ok": True}
