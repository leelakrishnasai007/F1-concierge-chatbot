import os, json, re, uuid, boto3

sqs = boto3.client("sqs")
QUEUE_URL = os.environ.get("QUEUE_URL", "https://sqs.us-east-1.amazonaws.com/458329144012/f1-requests")  # <-- set this in Env Vars

def _resp(msg, status=200):
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "OPTIONS,POST"
        },
        "body": json.dumps({"response": msg})
    }

def _enqueue_driver_request(driver, user_id):
    if not QUEUE_URL:
        return False, "QUEUE_URL not set"
    payload = {
        "type": "DriverStatsRequest",
        "requestId": str(uuid.uuid4()),
        "driver": driver,
        "userId": user_id or "web-user"
    }
    sqs.send_message(QueueUrl=QUEUE_URL, MessageBody=json.dumps(payload))
    return True, payload["requestId"]

def lambda_handler(event, context):
    # Read text sent from your web page
    try:
        body = json.loads(event.get("body") or "{}")
    except Exception:
        body = {}
    text = (body.get("message") or "").strip()
    if not text:
        return _resp("Please type something 🙂")

    lower = text.lower()

    # 1) Greetings
    if lower in {"hi", "hello", "hey"} or lower.startswith(("hi ", "hello ", "hey ")):
        return _resp("Hi! Ask me F1 stuff—drivers, standings, race dates. 🏁")

    # 2) Thanks
    if "thank" in lower or lower == "thanks":
        return _resp("You're welcome! Want driver stats or race times?")

    # 3) Driver stats intent (e.g., "driver stats for Lewis Hamilton")
    if "driver" in lower and "stat" in lower:
        m = re.search(r"\bfor\s+(.+)$", text, flags=re.IGNORECASE)
        driver = (m.group(1).strip() if m else "").strip(" .!?")
        if not driver:
            return _resp("Which driver? Try: 'driver stats for Lewis Hamilton'.")

        ok, info = _enqueue_driver_request(driver, event.get("requestContext", {}).get("requestId"))
        if ok:
            return _resp(f"Got it — I’ve queued stats for {driver}. I’ll message you soon.")
        else:
            return _resp(f"I couldn't queue that just now ({info}). Please try again shortly.")

    # 4) Default help
    return _resp("I didn’t get that. Try: 'driver stats for Max Verstappen'.")
