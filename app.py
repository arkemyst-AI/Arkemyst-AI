import os
import re
import hmac
import hashlib
import requests
from flask import Flask, request

app = Flask(__name__)

PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN", "")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "")
APP_SECRET = os.getenv("APP_SECRET", "")
GRAPH_API_VERSION = os.getenv("GRAPH_API_VERSION", "")

print("[STARTUP] Arkemyst AI Python v2", flush=True)
print("[CHECK] Secret length:", len(APP_SECRET), flush=True)
print("[CHECK] Extra whitespace:",
      APP_SECRET != APP_SECRET.strip(), flush=True)
print("[CHECK] Hex format:",
      bool(re.fullmatch(r"[0-9a-fA-F]{32}", APP_SECRET)),
      flush=True)


@app.route("/", methods=["GET"])
def home():
    return "Arkemyst AI Python v2 is running!"


@app.route("/webhook", methods=["GET"])
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token", "")
    challenge = request.args.get("hub.challenge", "")

    if (
        mode == "subscribe"
        and VERIFY_TOKEN
        and hmac.compare_digest(
            token.encode(), VERIFY_TOKEN.encode()
        )
    ):
        print("[VERIFY] SUCCESS", flush=True)
        return challenge, 200

    print("[VERIFY] FAILED", flush=True)
    return "Verification failed", 403


@app.route("/webhook", methods=["POST"])
def webhook():

    print("[WEBHOOK] POST received", flush=True)

    if not APP_SECRET:
        print("[503] APP_SECRET_MISSING", flush=True)
        return "Not configured", 503

    signature = request.headers.get(
        "X-Hub-Signature-256", ""
    )

    if not signature:
        print("[403] SIGNATURE_MISSING", flush=True)
        return "Missing signature", 403

    if not re.fullmatch(
        r"sha256=[a-fA-F0-9]{64}", signature
    ):
        print(
            "[403] SIGNATURE_FORMAT_INVALID",
            flush=True
        )
        return "Invalid signature format", 403

    raw_body = request.get_data()

    expected = hmac.new(
        APP_SECRET.encode(),
        raw_body,
        hashlib.sha256
    ).digest()

    actual = bytes.fromhex(signature[7:])

    if not hmac.compare_digest(actual, expected):
        print("[403] SIGNATURE_MISMATCH", flush=True)
        return "Invalid signature", 403

    print("[SECURITY] Signature verified", flush=True)

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        print("[400] INVALID_PAYLOAD", flush=True)
        return "Invalid payload", 400

    if data.get("object") != "page":
        print("[WEBHOOK] Ignored event", flush=True)
        return "Ignored", 200

    print("[200] WEBHOOK_ACCEPTED", flush=True)

    for entry in data.get("entry", []):
        for event in entry.get("messaging", []):

            message = event.get("message", {})

            if message.get("is_echo"):
                continue

            sender = event.get("sender", {}).get("id")
            text = message.get("text")

            if sender and text:
                print(
                    "[MESSENGER] Message received",
                    flush=True
                )

                if not send_message(sender, reply(text)):
                    return "Send failed", 502

    return "EVENT_RECEIVED", 200


def reply(text):

    value = str(text).lower()

    if any(word in value for word in [
        "สวัสดี", "hello", "hi", "ສະບາຍດີ"
    ]):
        return (
            "สวัสดีครับ ยินดีต้อนรับสู่ Arkemyst AI\n"
            "สนใจสอบถามบริการตรวจทางห้องปฏิบัติการ"
            "รายการใดครับ"
        )

    if any(word in value for word in [
        "ราคา", "price", "ລາຄາ"
    ]):
        return (
            "กรุณาระบุรายการตรวจที่สนใจ "
            "เพื่อให้เจ้าหน้าที่แจ้งราคาปัจจุบันครับ"
        )

    if any(word in value for word in [
        "nipt", "genome", "นิฟ"
    ]):
        return (
            "สนใจสอบถาม NIPT Genome Wide "
            "ด้านใดครับ เช่น แพ็กเกจ ราคา "
            "หรือการเตรียมตัว"
        )

    return (
        "ได้รับข้อความแล้วครับ\n"
        "กรุณาระบุบริการหรือรายการตรวจที่สนใจ"
    )


def send_message(sender, text):

    if not PAGE_ACCESS_TOKEN or not GRAPH_API_VERSION:
        print(
            "[SEND API] CONFIGURATION_MISSING",
            flush=True
        )
        return False

    url = (
        f"https://graph.facebook.com/"
        f"{GRAPH_API_VERSION}/me/messages"
    )

    try:
        response = requests.post(
            url,
            headers={
                "Authorization":
                    f"Bearer {PAGE_ACCESS_TOKEN}"
            },
            json={
                "recipient": {"id": sender},
                "messaging_type": "RESPONSE",
                "message": {"text": text}
            },
            timeout=5
        )

        if not response.ok:

            print(
                f"[SEND API] HTTP {response.status_code}",
                flush=True
            )

            try:
                error = response.json().get("error", {})

                print(
                    "[SEND API] Error code:",
                    error.get("code"),
                    flush=True
                )

                print(
                    "[SEND API] Subcode:",
                    error.get("error_subcode"),
                    flush=True
                )

            except ValueError:
                pass

            return False

        print(
            "[SEND API] REPLY_SENT_SUCCESSFULLY",
            flush=True
        )

        return True

    except requests.RequestException:
        print(
            "[SEND API] REQUEST_FAILED",
            flush=True
        )
        return False


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "10000"))
    )
