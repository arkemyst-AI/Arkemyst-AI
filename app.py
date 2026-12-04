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


def detect_language(text):

    if re.search(r"[\u0E80-\u0EFF]", text):
        return "lo"

    if re.search(r"[\u0E00-\u0E7F]", text):
        return "th"

    if re.search(r"[\u1000-\u109F\uAA60-\uAA7F\uA9E0-\uA9FF]", text):
        return "my"

    if re.search(r"[\uAC00-\uD7AF\u1100-\u11FF]", text):
        return "ko"

    if re.search(r"[\u3400-\u4DBF\u4E00-\u9FFF]", text):
        return "zh"

    if re.search(
        r"[ăâđêôơưàáảãạằắặầấậèéẻẽẹ"
        r"ềếệìíỉĩịòóỏõọồốộờớợùúủũụ"
        r"ừứựỳýỷỹỵ]",
        text.lower()
    ):
        return "vi"

    if any(word in text.lower() for word in [
        "xin chao", "xin chào", "cam on",
        "xet nghiem", "bao nhieu"
    ]):
        return "vi"

    return "en"


def reply(text):

    value = str(text).lower().strip()
    lang = detect_language(value)

    print("[LANGUAGE]", lang, flush=True)

    responses = {

        "th": {
            "greeting":
                "สวัสดีครับ ยินดีต้อนรับสู่ Arkemyst AI\n"
                "สนใจสอบถามบริการตรวจรายการใดครับ",
            "price":
                "กรุณาระบุรายการตรวจที่สนใจ "
                "เพื่อให้เจ้าหน้าที่แจ้งราคาปัจจุบันครับ",
            "nipt":
                "สนใจสอบถาม NIPT Genome Wide "
                "ด้านราคา แพ็กเกจ หรือการเตรียมตัวครับ",
            "default":
                "ได้รับข้อความแล้วครับ "
                "กรุณาระบุบริการตรวจที่สนใจ"
        },

        "lo": {
            "greeting":
                "ສະບາຍດີ ຍິນດີຕ້ອນຮັບສູ່ Arkemyst AI\n"
                "ທ່ານສົນໃຈກວດຫຍັງ?",
            "price":
                "ກະລຸນາລະບຸລາຍການກວດ "
                "ເພື່ອໃຫ້ພະນັກງານແຈ້ງລາຄາ",
            "nipt":
                "ທ່ານສົນໃຈສອບຖາມ NIPT Genome Wide "
                "ກ່ຽວກັບລາຄາ ແພັກເກັດ "
                "ຫຼື ການກຽມຕົວກ່ອນກວດ?",
            "default":
                "ໄດ້ຮັບຂໍ້ຄວາມແລ້ວ "
                "ກະລຸນາລະບຸລາຍການກວດທີ່ສົນໃຈ"
        },

        "zh": {
            "greeting":
                "您好！欢迎使用 Arkemyst AI。\n"
                "请问您想咨询哪项医学检验服务？",
            "price":
                "请提供您感兴趣的检测项目，"
                "工作人员将为您提供最新价格。",
            "nipt":
                "请问您想了解 NIPT Genome Wide "
                "的价格、检测套餐还是检测前准备？",
            "default":
                "已收到您的消息，请告知您感兴趣的检测项目。"
        },

        "my": {
            "greeting":
                "မင်္ဂလာပါ။ Arkemyst AI မှ ကြိုဆိုပါတယ်။\n"
                "မည်သည့် ဓာတ်ခွဲစစ်ဆေးမှုကို "
                "စိတ်ဝင်စားပါသလဲ။",
            "price":
                "စိတ်ဝင်စားသော စစ်ဆေးမှုအမျိုးအစားကို "
                "ဖော်ပြပေးပါ။ ဝန်ထမ်းမှ "
                "လက်ရှိဈေးနှုန်းကို အသိပေးပါမည်။",
            "nipt":
                "NIPT Genome Wide စစ်ဆေးမှု၏ "
                "ဈေးနှုန်း၊ အစီအစဉ် သို့မဟုတ် "
                "ကြိုတင်ပြင်ဆင်မှုကို သိလိုပါသလား။",
            "default":
                "သင့်စာကို လက်ခံရရှိပါပြီ။ "
                "စိတ်ဝင်စားသော စစ်ဆေးမှုကို ဖော်ပြပေးပါ။"
        },

        "en": {
            "greeting":
                "Hello! Welcome to Arkemyst AI.\n"
                "Which laboratory test are you interested in?",
            "price":
                "Please specify the test you are interested "
                "in so our staff can provide the current price.",
            "nipt":
                "Would you like to know about NIPT Genome Wide "
                "pricing, packages, or test preparation?",
            "default":
                "Thank you for your message. "
                "Please specify the laboratory service "
                "you are interested in."
        },

        "ko": {
            "greeting":
                "안녕하세요! Arkemyst AI입니다.\n"
                "어떤 검사에 관심이 있으신가요?",
            "price":
                "관심 있는 검사 항목을 알려주시면 "
                "담당자가 현재 가격을 안내해 드리겠습니다.",
            "nipt":
                "NIPT Genome Wide 검사 가격, "
                "검사 패키지 또는 준비 사항이 궁금하신가요?",
            "default":
                "메시지를 받았습니다. "
                "관심 있는 검사 항목을 알려주세요."
        },

        "vi": {
            "greeting":
                "Xin chào! Chào mừng đến với Arkemyst AI.\n"
                "Bạn quan tâm đến xét nghiệm nào?",
            "price":
                "Vui lòng cho biết xét nghiệm bạn quan tâm "
                "để nhân viên báo giá hiện tại.",
            "nipt":
                "Bạn muốn tìm hiểu về giá, gói xét nghiệm "
                "hay chuẩn bị trước khi xét nghiệm "
                "NIPT Genome Wide?",
            "default":
                "Chúng tôi đã nhận được tin nhắn. "
                "Vui lòng cho biết xét nghiệm bạn quan tâm."
        }
    }

    if any(word in value for word in [
        "ราคา", "เท่าไหร่", "price", "cost",
        "how much", "ລາຄາ", "ເທົ່າໃດ",
        "价格", "多少钱", "费用",
        "ဈေး", "စျေး", "ဘယ်လောက်",
        "가격", "얼마", "비용",
        "giá", "bao nhiêu", "bao nhieu"
    ]):
        return responses[lang]["price"]

    if any(word in value for word in [
        "nipt", "genome", "นิฟ", "无创", "无创产前"
    ]):
        return responses[lang]["nipt"]

    if any(word in value for word in [
        "สวัสดี", "hello", "ສະບາຍດີ",
        "你好", "您好", "မင်္ဂလာပါ",
        "안녕하세요", "xin chào", "xin chao"
    ]) or value in ["hi", "hey"]:
        return responses[lang]["greeting"]

    return responses[lang]["default"]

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
