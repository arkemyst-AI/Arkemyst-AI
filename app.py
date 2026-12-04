
import os
import hmac
import hashlib
import requests
from flask import Flask, request

app = Flask(__name__)

PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN", "")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "")
APP_SECRET = os.getenv("APP_SECRET", "")
GRAPH_API_VERSION = os.getenv("GRAPH_API_VERSION", "")


@app.route("/", methods=["GET"])
def home():
    return "Arkemyst AI is running!"


@app.route("/webhook", methods=["GET"])
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token", "")
    challenge = request.args.get("hub.challenge", "")

    if (
        mode == "subscribe"
        and VERIFY_TOKEN
        and hmac.compare_digest(token, VERIFY_TOKEN)
    ):
        return challenge, 200

    return "Verification failed", 403


@app.route("/webhook", methods=["POST"])
def webhook():
    if not APP_SECRET:
        return "Not configured", 503

    signature = request.headers.get("X-Hub-Signature-256", "")
    expected = "sha256=" + hmac.new(
        APP_SECRET.encode(),
        request.get_data(),
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(signature, expected):
        return "Invalid signature", 403

    data = request.get_json(silent=True) or {}

    if data.get("object") != "page":
        return "Ignored", 200

    for entry in data.get("entry", []):
        for event in entry.get("messaging", []):
            message = event.get("message", {})

            if message.get("is_echo"):
                continue

            sender = event.get("sender", {}).get("id")
            text = message.get("text")

            if sender and text:
                send_message(sender, reply(text))

    return "EVENT_RECEIVED", 200


def reply(text):
    return (
        "สวัสดีครับ ยินดีต้อนรับสู่ Arkemyst AI\n"
        "บริการข้อมูลการตรวจทางห้องปฏิบัติการ\n"
        "กรุณาระบุรายการตรวจที่คุณสนใจครับ"
    )


def send_message(sender, text):
    if not PAGE_ACCESS_TOKEN or not GRAPH_API_VERSION:
        raise RuntimeError("Messenger configuration missing")

    url = (
        f"https://graph.facebook.com/"
        f"{GRAPH_API_VERSION}/me/messages"
    )

    response = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {PAGE_ACCESS_TOKEN}"
        },
        json={
            "recipient": {"id": sender},
            "messaging_type": "RESPONSE",
            "message": {"text": text}
        },
        timeout=5
    )

    response.raise_for_status()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "10000"))
    )
