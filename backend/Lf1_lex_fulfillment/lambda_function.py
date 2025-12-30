import os
import json
import boto3

# --- setup ---
sqs = boto3.client("sqs")
QUEUE_URL = os.environ.get("QUEUE_URL", "")

# ------------- helpers -------------
def _get_intent(event):
    return event.get("sessionState", {}).get("intent", {})

def _get_slot(event, name):
    intent = _get_intent(event)
    slots = intent.get("slots") or {}
    slot = slots.get(name)
    if not slot:
        return None
    val = slot.get("value") or {}
    # Lex V2 puts the parsed value in interpretedValue
    return val.get("interpretedValue") or val.get("originalValue")

def _close(event, message: str):
    intent = _get_intent(event)
    intent["state"] = "Fulfilled"
    return {
        "sessionState": {
            "dialogAction": {"type": "Close"},
            "intent": intent,
        },
        "messages": [{"contentType": "PlainText", "content": message}],
    }

# ------------- handler -------------
def lambda_handler(event, context):
    """
    Handles three intents:
      - GreetingIntent
      - ThankYouIntent
      - DriverStatsIntent  -> pushes a message to SQS
    """
    intent = _get_intent(event)
    intent_name = intent.get("name", "")

    # 1) Greeting
    if intent_name == "GreetingIntent":
        return _close(
            event,
            "Hi! Ask me F1 stuff—drivers, standings, race dates. 🏁",
        )

    # 2) Thank you
    if intent_name == "ThankYouIntent":
        return _close(event, "You're welcome! Want driver stats or race times?")

    # 3) Driver stats (queue the request)
    if intent_name == "DriverStatsIntent":
        # Use your custom slot name; try both in case you named it differently
        driver = _get_slot(event, "F1DriverName") or _get_slot(event, "DriverName")
        if not driver:
            return _close(event, "Which driver? Please tell me their name.")

        # Build the message you want LF2 to process later
        msg = {
            "type": "DriverStatsRequest",
            "driver": driver,
            "userId": event.get("sessionId"),
            "timestamp": context.aws_request_id,  # any id is fine
        }

        # Send to SQS
        try:
            if not QUEUE_URL:
                raise RuntimeError("QUEUE_URL env var is missing")

            sqs.send_message(
                QueueUrl=QUEUE_URL,
                MessageBody=json.dumps(msg),
            )
            return _close(
                event,
                f"Got it — I’ll fetch stats for {driver}. I’ll message you soon.",
            )
        except Exception as e:
            # Fail gracefully
            return _close(
                event,
                "Hmm, I couldn't queue that just now. Please try again in a moment.",
            )

    # Fallback if an unknown intent reaches LF1
    return _close(event, "I'm not sure how to help with that yet.")

