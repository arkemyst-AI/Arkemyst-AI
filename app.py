
import os
import re
import hmac
import hashlib
import requests

from threading import Lock
from collections import OrderedDict
from flask import Flask, request

app = Flask(__name__)

# ==========================================
# ENVIRONMENT VARIABLES
# ==========================================

PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN", "")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "")
APP_SECRET = os.getenv("APP_SECRET", "")
GRAPH_API_VERSION = os.getenv("GRAPH_API_VERSION", "")

# ==========================================
# STARTUP
# ==========================================

print("[STARTUP] Arkemyst AI Python v3", flush=True)
print("[SYSTEM] Multilingual Chatbot Enabled", flush=True)
print("[SYSTEM] Supported: TH LO ZH MY EN KO VI", flush=True)
print("[CHECK] App Secret configured:", bool(APP_SECRET), flush=True)
print("[CHECK] Page Token configured:", bool(PAGE_ACCESS_TOKEN), flush=True)

# ==========================================
# CUSTOMER LANGUAGE MEMORY
# ==========================================

customer_languages = OrderedDict()
memory_lock = Lock()
MAX_CUSTOMERS = 10000

DEFAULT_LANGUAGE = "en"

def remember_language(sender, language):

    with memory_lock:

        customer_languages[sender] = language
        customer_languages.move_to_end(sender)

        while len(customer_languages) > MAX_CUSTOMERS:
            customer_languages.popitem(last=False)


def previous_language(sender):

    with memory_lock:
        return customer_languages.get(
            sender, DEFAULT_LANGUAGE
        )

# ==========================================
# LANGUAGE DETECTION
# ==========================================

def detect_language(text):

    value = str(text).lower().strip()

    patterns = {
        "lo": r"[\u0E80-\u0EFF]",
        "th": r"[\u0E00-\u0E7F]",
        "my": r"[\u1000-\u109F\uAA60-\uAA7F\uA9E0-\uA9FF]",
        "ko": r"[\uAC00-\uD7AF\u1100-\u11FF]",
        "zh": r"[\u3400-\u4DBF\u4E00-\u9FFF]"
    }

    scores = {
        lang: len(re.findall(pattern, value))
        for lang, pattern in patterns.items()
    }

    best = max(scores, key=scores.get)

    if scores[best] > 0:
        return best

    if re.search(
        r"[ăâđêôơưàáảãạằắặầấậèéẻẽẹ"
        r"ềếệìíỉĩịòóỏõọồốộờớợùúủũụ"
        r"ừứựỳýỷỹỵ]",
        value
    ):
        return "vi"

    vietnamese_words = [
        "xin chao",
        "cam on",
        "xet nghiem",
        "bao nhieu",
        "gia bao nhieu"
    ]

    if any(word in value for word in vietnamese_words):
        return "vi"

    english_words = [
        "hello",
        "hi",
        "hey",
        "good morning",
        "good evening",
        "price",
        "cost",
        "how much",
        "thank you",
        "please",
        "test",
        "help",
        "what",
        "where",
        "when",
        "information"
    ]

    for word in english_words:

        if re.search(
            r"\b" + re.escape(word) + r"\b",
            value
        ):
            return "en"

    # Medical abbreviations, numbers and emojis
    # retain the customer's previous language.

    return None

# ==========================================
# MULTILINGUAL RESPONSE DATABASE
# ==========================================

RESPONSES = {

    "th": {

        "greeting":
            "สวัสดีครับ ยินดีต้อนรับสู่ Arkemyst AI\n"
            "Atlas Link (Thailand)\n\n"
            "สนใจสอบถามบริการใดครับ?\n"
            "1. NIPT Genome Wide\n"
            "2. Allergy 107\n"
            "3. HPV & LBC\n"
            "4. DNA Testing\n"
            "5. ติดต่อเจ้าหน้าที่",

        "price":
            "กรุณาระบุรายการตรวจที่สนใจครับ "
            "เพื่อให้เจ้าหน้าที่แจ้งราคาปัจจุบัน",

        "nipt":
            "NIPT Genome Wide เป็นการตรวจคัดกรอง"
            "ความผิดปกติของโครโมโซมทารกในครรภ์ "
            "สามารถตรวจได้ตั้งแต่อายุครรภ์ 10 สัปดาห์\n"
            "สนใจสอบถามราคา แพ็กเกจ "
            "หรือการเตรียมตัวก่อนตรวจครับ?",

        "allergy":
            "Allergy 107 เป็นบริการตรวจสารก่อภูมิแพ้ "
            "กรุณาระบุข้อมูลที่ต้องการสอบถามครับ",

        "hpv":
            "เรามีบริการตรวจ HPV และ LBC "
            "เพื่อคัดกรองความเสี่ยงมะเร็งปากมดลูกครับ",

        "dna":
            "กรุณาระบุประเภทการตรวจ DNA "
            "ที่ท่านสนใจครับ",

        "staff":
            "ท่านสามารถติดต่อเจ้าหน้าที่ผ่านแชตนี้ "
            "หรือ WhatsApp +66846969990",

        "thanks":
            "ขอบคุณที่ติดต่อ Atlas Link (Thailand) ครับ",

        "default":
            "ได้รับข้อความแล้วครับ "
            "กรุณาระบุรายการตรวจหรือบริการที่สนใจ"
    },

    "lo": {

        "greeting":
            "ສະບາຍດີ! ຍິນດີຕ້ອນຮັບສູ່ Arkemyst AI\n"
            "Atlas Link (Thailand)\n\n"
            "ກະລຸນາເລືອກບໍລິການ:\n"
            "1. NIPT Genome Wide\n"
            "2. Allergy 107\n"
            "3. HPV & LBC\n"
            "4. DNA Testing\n"
            "5. ຕິດຕໍ່ພະນັກງານ",

        "price":
            "ກະລຸນາລະບຸລາຍການກວດທີ່ສົນໃຈ "
            "ເພື່ອໃຫ້ພະນັກງານແຈ້ງລາຄາປັດຈຸບັນ",

        "nipt":
            "NIPT Genome Wide ເປັນການກວດຄັດກອງ"
            "ຄວາມຜິດປົກກະຕິຂອງໂຄໂມໂຊມຂອງລູກໃນທ້ອງ "
            "ສາມາດກວດໄດ້ຕັ້ງແຕ່ອາຍຸຄັນ 10 ອາທິດ\n"
            "ທ່ານສົນໃຈສອບຖາມລາຄາ ຫຼື ແພັກເກັດບໍ?",

        "allergy":
            "Allergy 107 ເປັນບໍລິການກວດຫາສານກໍ່ພູມແພ້ "
            "ທ່ານຕ້ອງການສອບຖາມຫຍັງ?",

        "hpv":
            "ພວກເຮົາມີບໍລິການກວດ HPV ແລະ LBC "
            "ເພື່ອຄັດກອງຄວາມສ່ຽງມະເຮັງປາກມົດລູກ",

        "dna":
            "ກະລຸນາລະບຸປະເພດການກວດ DNA "
            "ທີ່ທ່ານສົນໃຈ",

        "staff":
            "ສາມາດຕິດຕໍ່ພະນັກງານຜ່ານແຊັດນີ້ "
            "ຫຼື WhatsApp +66846969990",

        "thanks":
            "ຂອບໃຈທີ່ຕິດຕໍ່ Atlas Link (Thailand)",

        "default":
            "ໄດ້ຮັບຂໍ້ຄວາມແລ້ວ "
            "ກະລຸນາລະບຸລາຍການກວດທີ່ສົນໃຈ"
    },

    "zh": {

        "greeting":
            "您好！欢迎使用 Arkemyst AI。\n"
            "Atlas Link (Thailand)\n\n"
            "请选择您感兴趣的服务：\n"
            "1. NIPT 全基因组筛查\n"
            "2. Allergy 107 过敏原检测\n"
            "3. HPV & LBC\n"
            "4. DNA 检测\n"
            "5. 联系工作人员",

        "price":
            "请提供您感兴趣的检测项目，"
            "工作人员将为您提供最新价格。",

        "nipt":
            "NIPT Genome Wide 是胎儿染色体异常的"
            "无创产前筛查，可从孕10周开始检测。"
            "请问您想了解价格、套餐还是检测前准备？",

        "allergy":
            "Allergy 107 是过敏原检测服务。"
            "请问您需要了解哪些信息？",

        "hpv":
            "我们提供 HPV 和 LBC 检测，"
            "用于宫颈癌风险筛查。",

        "dna":
            "请告知您需要咨询的 DNA 检测类型。",

        "staff":
            "您可以通过本聊天窗口联系工作人员，"
            "或使用 WhatsApp +66846969990。",

        "thanks":
            "感谢您联系 Atlas Link (Thailand)。",

        "default":
            "已收到您的消息。"
            "请告知您感兴趣的检测项目。"
    },

    "my": {

        "greeting":
            "မင်္ဂလာပါ။ Arkemyst AI မှ ကြိုဆိုပါတယ်။\n"
            "Atlas Link (Thailand)\n\n"
            "ဝန်ဆောင်မှုကို ရွေးချယ်ပါ။\n"
            "1. NIPT Genome Wide\n"
            "2. Allergy 107\n"
            "3. HPV & LBC\n"
            "4. DNA Testing\n"
            "5. ဝန်ထမ်းနှင့် ဆက်သွယ်ရန်",

        "price":
            "စိတ်ဝင်စားသော စစ်ဆေးမှုကို ဖော်ပြပေးပါ။ "
            "ဝန်ထမ်းမှ လက်ရှိဈေးနှုန်းကို အသိပေးပါမည်။",

        "nipt":
            "NIPT Genome Wide သည် သန္ဓေသား၏ "
            "ခရိုမိုဆုန်း မူမမှန်မှုများကို စစ်ဆေးခြင်းဖြစ်ပြီး "
            "ကိုယ်ဝန် ၁၀ ပတ်မှ စတင်စစ်ဆေးနိုင်ပါသည်။",

        "allergy":
            "Allergy 107 သည် ဓာတ်မတည့်မှုဖြစ်စေသော "
            "ပစ္စည်းများကို စစ်ဆေးသည့် ဝန်ဆောင်မှုဖြစ်ပါသည်။",

        "hpv":
            "သားအိမ်ခေါင်းကင်ဆာ ဖြစ်နိုင်ခြေကို "
            "စစ်ဆေးရန် HPV နှင့် LBC ဝန်ဆောင်မှုရှိပါသည်။",

        "dna":
            "စိတ်ဝင်စားသော DNA စစ်ဆေးမှုအမျိုးအစားကို "
            "ဖော်ပြပေးပါ။",

        "staff":
            "ဤချတ်မှတစ်ဆင့် ဝန်ထမ်းနှင့် ဆက်သွယ်နိုင်ပါသည်။ "
            "WhatsApp +66846969990",

        "thanks":
            "Atlas Link (Thailand) ကို ဆက်သွယ်သည့်အတွက် "
            "ကျေးဇူးတင်ပါသည်။",

        "default":
            "သင့်စာကို လက်ခံရရှိပါပြီ။ "
            "စိတ်ဝင်စားသော စစ်ဆေးမှုကို ဖော်ပြပေးပါ။"
    },

    "en": {

        "greeting":
            "Hello! Welcome to Arkemyst AI.\n"
            "Atlas Link (Thailand)\n\n"
            "Please select a service:\n"
            "1. NIPT Genome Wide\n"
            "2. Allergy 107\n"
            "3. HPV & LBC\n"
            "4. DNA Testing\n"
            "5. Contact our staff",

        "price":
            "Please specify the test you are interested in "
            "so our staff can provide the current price.",

        "nipt":
            "NIPT Genome Wide screens for fetal "
            "chromosomal abnormalities from 10 weeks "
            "of pregnancy.\n"
            "Would you like information about pricing, "
            "packages, or test preparation?",

        "allergy":
            "Allergy 107 is an allergen testing service. "
            "What information would you like to know?",

        "hpv":
            "We provide HPV and LBC testing "
            "for cervical cancer risk screening.",

        "dna":
            "Please specify the type of DNA test "
            "you are interested in.",

        "staff":
            "You can contact our staff through this chat "
            "or WhatsApp +66846969990.",

        "thanks":
            "Thank you for contacting Atlas Link (Thailand).",

        "default":
            "Thank you for your message. "
            "Please specify the laboratory service "
            "you are interested in."
    },

    "ko": {

        "greeting":
            "안녕하세요! Arkemyst AI입니다.\n"
            "Atlas Link (Thailand)\n\n"
            "원하시는 서비스를 선택해 주세요.\n"
            "1. NIPT Genome Wide\n"
            "2. Allergy 107\n"
            "3. HPV & LBC\n"
            "4. DNA 검사\n"
            "5. 직원 상담",

        "price":
            "관심 있는 검사 항목을 알려주시면 "
            "담당자가 현재 가격을 안내해 드리겠습니다.",

        "nipt":
            "NIPT Genome Wide는 태아 염색체 이상을 "
            "선별하는 검사이며 임신 10주부터 가능합니다.",

        "allergy":
            "Allergy 107은 알레르기 유발 물질 검사입니다.",

        "hpv":
            "자궁경부암 위험 선별을 위한 "
            "HPV 및 LBC 검사를 제공합니다.",

        "dna":
            "원하시는 DNA 검사 종류를 알려주세요.",

        "staff":
            "이 채팅 또는 WhatsApp +66846969990으로 "
            "직원에게 문의하실 수 있습니다.",

        "thanks":
            "Atlas Link (Thailand)에 문의해 주셔서 감사합니다.",

        "default":
            "메시지를 받았습니다. "
            "관심 있는 검사 항목을 알려주세요."
    },

    "vi": {

        "greeting":
            "Xin chào! Chào mừng đến với Arkemyst AI.\n"
            "Atlas Link (Thailand)\n\n"
            "Vui lòng chọn dịch vụ:\n"
            "1. NIPT Genome Wide\n"
            "2. Allergy 107\n"
            "3. HPV & LBC\n"
            "4. Xét nghiệm DNA\n"
            "5. Liên hệ nhân viên",

        "price":
            "Vui lòng cho biết xét nghiệm bạn quan tâm "
            "để nhân viên cung cấp giá hiện tại.",

        "nipt":
            "NIPT Genome Wide là xét nghiệm sàng lọc "
            "bất thường nhiễm sắc thể thai nhi "
            "từ tuần thai thứ 10.",

        "allergy":
            "Allergy 107 là dịch vụ xét nghiệm dị nguyên.",

        "hpv":
            "Chúng tôi cung cấp xét nghiệm HPV và LBC "
            "để sàng lọc nguy cơ ung thư cổ tử cung.",

        "dna":
            "Vui lòng cho biết loại xét nghiệm DNA "
            "bạn quan tâm.",

        "staff":
            "Bạn có thể liên hệ nhân viên qua cuộc trò chuyện "
            "này hoặc WhatsApp +66846969990.",

        "thanks":
            "Cảm ơn bạn đã liên hệ Atlas Link (Thailand).",

        "default":
            "Chúng tôi đã nhận được tin nhắn. "
            "Vui lòng cho biết xét nghiệm bạn quan tâm."
    }
}

# ==========================================
# INTENT DETECTION
# ==========================================

def detect_intent(text):

    value = str(text).lower().strip()

    menu = {
        "1": "nipt",
        "2": "allergy",
        "3": "hpv",
        "4": "dna",
        "5": "staff",
        "0": "greeting"
    }

    if value in menu:
        return menu[value]

    keywords = {

        "price": [
            "ราคา", "เท่าไหร่", "เท่าไร",
            "price", "cost", "how much",
            "ລາຄາ", "ເທົ່າໃດ",
            "价格", "多少钱", "費用", "费用", "價錢",
            "ဈေး", "စျေး", "ဘယ်လောက်",
            "가격", "얼마",
            "giá", "bao nhiêu", "bao nhieu"
        ],

        "staff": [
            "เจ้าหน้าที่", "แอดมิน",
            "พนักงาน", "ติดต่อคน",
            "staff", "human", "admin",
            "ພະນັກງານ",
            "人工客服", "工作人员",
            "ဝန်ထမ်း",
            "직원", "상담원",
            "nhân viên"
        ],

        "nipt": [
            "nipt", "genome",
            "นิฟ", "นิพท์",
            "无创", "無創"
        ],

        "allergy": [
            "allergy", "ภูมิแพ้",
            "ພູມແພ້", "过敏", "過敏",
            "ဓာတ်မတည့်", "알레르기",
            "dị ứng"
        ],

        "hpv": [
            "hpv", "lbc",
            "ปากมดลูก",
            "ປາກມົດລູກ",
            "宫颈", "宮頸",
            "자궁경부",
            "cổ tử cung"
        ],

        "dna": [
            "dna", "ดีเอ็นเอ",
            "亲子鉴定", "親子鑑定",
            "paternity"
        ],

        "thanks": [
            "ขอบคุณ", "ຂອບໃຈ",
            "thank you", "thanks",
            "谢谢", "謝謝",
            "ကျေးဇူးတင်",
            "감사합니다",
            "cảm ơn", "cam on"
        ],

        "greeting": [
            "สวัสดี", "หวัดดี",
            "ສະບາຍດີ",
            "你好", "您好",
            "မင်္ဂလာပါ",
            "안녕하세요",
            "xin chào", "xin chao",
            "hello", "good morning",
            "good evening"
        ]
    }

    for intent, words in keywords.items():

        if any(word in value for word in words):
            return intent

    if value in ["hi", "hey", "menu", "เมนู"]:
        return "greeting"

    return "default"

# ==========================================
# CHATBOT REPLY
# ==========================================

def reply(sender, text):

    detected = detect_language(text)

    if detected:
        language = detected
        remember_language(sender, language)
    else:
        language = previous_language(sender)

    intent = detect_intent(text)

    print(
        f"[CHATBOT] Language={language} Intent={intent}",
        flush=True
    )

    responses = RESPONSES.get(
        language, RESPONSES["en"]
    )

    answer = responses.get(
        intent, responses["default"]
    )

    return answer

# ==========================================
# HOME PAGE
# ==========================================

@app.route("/", methods=["GET"])
def home():

    return (
        "Arkemyst AI Python v3 is running! "
        "Multilingual Chatbot: "
        "TH LO ZH MY EN KO VI"
    ), 200

# ==========================================
# WEBHOOK VERIFICATION
# ==========================================

@app.route("/webhook", methods=["GET"])
def verify():

    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token", "")
    challenge = request.args.get("hub.challenge", "")

    if (
        mode == "subscribe"
        and VERIFY_TOKEN
        and hmac.compare_digest(
            token.encode(),
            VERIFY_TOKEN.encode()
        )
    ):

        print("[VERIFY] SUCCESS", flush=True)
        return challenge, 200

    print("[VERIFY] FAILED", flush=True)

    return "Verification failed", 403

# ==========================================
# MESSENGER WEBHOOK
# ==========================================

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

    print("[WEBHOOK] VALID_PAYLOAD", flush=True)

    failed = False

    for entry in data.get("entry", []):

        for event in entry.get("messaging", []):

            message = event.get("message", {})

            if message.get("is_echo"):
                continue

            sender = event.get("sender", {}).get("id")
            text = message.get("text")

            if not sender or not text:
                continue

            if not isinstance(text, str):
                continue

            print(
                "[MESSENGER] Message received",
                flush=True
            )

            answer = reply(sender, text)

            if not send_message(sender, answer):
                failed = True

    if failed:

        print("[WEBHOOK] REPLY_FAILED", flush=True)

        return "Send failed", 502

    print("[200] WEBHOOK_ACCEPTED", flush=True)

    return "EVENT_RECEIVED", 200

# ==========================================
# MESSENGER SEND API
# ==========================================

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
                "recipient": {
                    "id": sender
                },
                "messaging_type": "RESPONSE",
                "message": {
                    "text": text
                }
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

# ==========================================
# RUN SERVER
# ==========================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "10000"))
    )
