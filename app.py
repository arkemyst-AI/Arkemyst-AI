
import os
import re
import hmac
import hashlib
import threading
import requests

from flask import Flask, request

app = Flask(__name__)

# ==========================================
# CONFIGURATION
# ==========================================

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "")
APP_SECRET = os.getenv("APP_SECRET", "")

PAGE_ACCESS_TOKEN = (
    os.getenv("PAGE_ACCESS_TOKEN")
    or os.getenv("PAGE_TOKEN")
    or ""
)

GRAPH_API_VERSION = os.getenv(
    "GRAPH_API_VERSION", "v23.0"
)

CONTACT = os.getenv(
    "CONTACT_WHATSAPP", "+66846969990"
)

user_languages = {}
language_lock = threading.Lock()

# ==========================================
# MAIN MENU
# ==========================================

MENUS = {

    "th": """🤖 ยินดีต้อนรับสู่ Arkemyst AI

ผู้ช่วยข้อมูลบริการตรวจทางห้องปฏิบัติการ
พร้อมให้บริการตลอด 24 ชั่วโมง

กรุณาเลือกบริการ

1️⃣ NIPT Genome Wide
ตรวจคัดกรองความผิดปกติ 113 รายการ

2️⃣ Allergy 107
ตรวจสารก่อภูมิแพ้ 107 รายการ

3️⃣ HPV & LBC
ตรวจคัดกรองมะเร็งปากมดลูก

4️⃣ DNA Testing
ตรวจความสัมพันธ์ทางสายเลือด

5️⃣ Contact Staff
ติดต่อเจ้าหน้าที่

กรุณาพิมพ์หมายเลข 1-5""",

    "lo": """🤖 ຍິນດີຕ້ອນຮັບສູ່ Arkemyst AI

ຜູ້ຊ່ວຍໃຫ້ຂໍ້ມູນການກວດທາງຫ້ອງວິເຄາະ
ພ້ອມໃຫ້ບໍລິການ 24 ຊົ່ວໂມງ

ກະລຸນາເລືອກບໍລິການ

1️⃣ NIPT Genome Wide
ກວດຄັດກອງຄວາມຜິດປົກກະຕິ 113 ລາຍການ

2️⃣ Allergy 107
ກວດສານກໍ່ພູມແພ້ 107 ລາຍການ

3️⃣ HPV & LBC
ກວດຄັດກອງມະເຮັງປາກມົດລູກ

4️⃣ DNA Testing
ກວດພິສູດສາຍເລືອດ

5️⃣ Contact Staff
ຕິດຕໍ່ພະນັກງານ

ກະລຸນາພິມເລກ 1-5""",

    "zh": """🤖 欢迎使用 Arkemyst AI

医学实验室检测信息助手
提供24小时自动咨询服务

请选择检测项目

1️⃣ NIPT Genome Wide
无创产前筛查113项异常

2️⃣ Allergy 107
107项过敏原检测

3️⃣ HPV & LBC
宫颈癌筛查

4️⃣ DNA Testing
DNA亲缘关系鉴定

5️⃣ Contact Staff
联系工作人员

请输入数字 1-5""",

    "my": """🤖 Arkemyst AI မှ ကြိုဆိုပါတယ်။

ဆေးဘက်ဆိုင်ရာ ဓာတ်ခွဲစစ်ဆေးမှု အချက်အလက်များ
၂၄ နာရီ ဝန်ဆောင်မှုပေးပါသည်။

ဝန်ဆောင်မှုကို ရွေးချယ်ပါ။

1️⃣ NIPT Genome Wide
သန္ဓေသား မျိုးဗီဇနှင့် ခရိုမိုဆုန်း
မူမမှန်မှု ၁၁၃ မျိုး စစ်ဆေးခြင်း

2️⃣ Allergy 107
ဓာတ်မတည့်မှုဖြစ်စေသော အရာ ၁၀၇ မျိုး စစ်ဆေးခြင်း

3️⃣ HPV & LBC
သားအိမ်ခေါင်းကင်ဆာ စစ်ဆေးခြင်း

4️⃣ DNA Testing
DNA သွေးသားတော်စပ်မှု စစ်ဆေးခြင်း

5️⃣ Contact Staff
ဝန်ထမ်းနှင့် ဆက်သွယ်ရန်

နံပါတ် 1-5 ကို ရိုက်ထည့်ပါ။""",

    "en": """🤖 Welcome to Arkemyst AI

Medical Laboratory Information Assistant
Available 24/7

Please select a service.

1️⃣ NIPT Genome Wide
Screening for 113 abnormalities

2️⃣ Allergy 107
107 allergen testing

3️⃣ HPV & LBC
Cervical cancer screening

4️⃣ DNA Testing
DNA relationship testing

5️⃣ Contact Staff
Contact our team

Please enter 1-5."""
}

# ==========================================
# SERVICE DETAILS
# ==========================================

SERVICES = {

    "th": {

        "1": """🧬 NIPT Genome Wide

• คัดกรองความผิดปกติ 113 รายการ
• ครอบคลุมโครโมโซม 23 คู่
• ครอบคลุม 90 กลุ่มอาการ
• ตรวจได้ตั้งแต่อายุครรภ์ 10 สัปดาห์
• ใช้เลือดคุณแม่
• รอผลประมาณ 7-10 วัน

เป็นการตรวจคัดกรอง ไม่ใช่การวินิจฉัยยืนยัน""",

        "2": """🌿 Allergy 107

• ตรวจสารก่อภูมิแพ้ 107 รายการ
• กลุ่มอาหารและสิ่งแวดล้อม
• ตรวจจากตัวอย่างเลือด
• ช่วยประเมินการไวต่อสารก่อภูมิแพ้

ควรแปลผลร่วมกับอาการและประวัติผู้ป่วย""",

        "3": """🎗️ HPV & LBC

• ตรวจหาเชื้อ HPV
• ตรวจเซลล์ปากมดลูกด้วยวิธี LBC
• ช่วยคัดกรองความเสี่ยงมะเร็งปากมดลูก

แนะนำปรึกษาแพทย์เกี่ยวกับการตรวจที่เหมาะสม""",

        "4": """🔬 DNA Testing

• ตรวจพิสูจน์ความสัมพันธ์ทางสายเลือด
• ตรวจความสัมพันธ์บิดาและบุตร
• ตรวจความสัมพันธ์ระหว่างบุคคล
• สอบถามประเภทตัวอย่างและเงื่อนไขการตรวจได้

การใช้ผลเพื่อวัตถุประสงค์ทางกฎหมาย
ขึ้นอยู่กับประเภทบริการและขั้นตอนเก็บตัวอย่าง""",

        "5": f"""👨‍💼 ติดต่อเจ้าหน้าที่

Atlas Link (Thailand)
Thai Medic Link

WhatsApp: {CONTACT}

กรุณาแจ้งบริการที่สนใจ
เพื่อให้เจ้าหน้าที่แนะนำข้อมูลเพิ่มเติม"""
    },

    "lo": {

        "1": """🧬 NIPT Genome Wide

• ກວດຄັດກອງ 113 ລາຍການ
• ຄອບຄຸມໂຄໂມໂຊມ 23 ຄູ່
• ຄອບຄຸມ 90 ກຸ່ມອາການ
• ກວດໄດ້ຕັ້ງແຕ່ອາຍຸຄັນ 10 ອາທິດ
• ໃຊ້ເລືອດຂອງແມ່
• ລໍຖ້າຜົນປະມານ 7-10 ມື້

ເປັນການກວດຄັດກອງ ບໍ່ແມ່ນການວິນິດໄສຢືນຢັນ""",

        "2": """🌿 Allergy 107

• ກວດສານກໍ່ພູມແພ້ 107 ລາຍການ
• ກຸ່ມອາຫານ ແລະ ສິ່ງແວດລ້ອມ
• ກວດຈາກຕົວຢ່າງເລືອດ

ຄວນແປຜົນຮ່ວມກັບອາການ ແລະ ປະຫວັດຄົນເຈັບ""",

        "3": """🎗️ HPV & LBC

• ກວດຫາເຊື້ອ HPV
• ກວດເຊວປາກມົດລູກດ້ວຍວິທີ LBC
• ກວດຄັດກອງມະເຮັງປາກມົດລູກ

ຄວນປຶກສາແພດກ່ອນກວດ""",

        "4": """🔬 DNA Testing

• ກວດພິສູດສາຍເລືອດ
• ກວດຄວາມສຳພັນລະຫວ່າງພໍ່ ແລະ ລູກ
• ກວດຄວາມສຳພັນທາງພັນທຸກຳ

ກະລຸນາສອບຖາມເງື່ອນໄຂການນຳໃຊ້ຜົນກວດ""",

        "5": f"""👨‍💼 ຕິດຕໍ່ພະນັກງານ

Atlas Link (Thailand)
Thai Medic Link

WhatsApp: {CONTACT}

ກະລຸນາແຈ້ງບໍລິການທີ່ທ່ານສົນໃຈ"""
    },

    "zh": {

        "1": """🧬 NIPT Genome Wide

• 筛查113项异常
• 覆盖23对染色体
• 涵盖90种综合征
• 怀孕满10周即可检测
• 采集孕妇血液
• 报告时间约7-10天

本检测属于筛查，并非确诊检测。""",

        "2": """🌿 Allergy 107

• 107项过敏原检测
• 包括食物及环境过敏原
• 采用血液样本

检测结果需结合临床症状和病史进行判断。""",

        "3": """🎗️ HPV & LBC

• HPV病毒检测
• 液基细胞学检查
• 宫颈癌筛查

建议咨询医生选择合适的筛查方案。""",

        "4": """🔬 DNA Testing

• DNA亲缘关系鉴定
• 父子亲缘关系检测
• 其他亲缘关系检测

法律用途须根据检测类型及采样流程确认。""",

        "5": f"""👨‍💼 联系工作人员

Atlas Link (Thailand)
Thai Medic Link

WhatsApp: {CONTACT}

请告知您感兴趣的检测项目。"""
    },

    "my": {

        "1": """🧬 NIPT Genome Wide

• မူမမှန်မှု ၁၁၃ မျိုး စစ်ဆေးခြင်း
• ခရိုမိုဆုန်း ၂၃ စုံ
• ရောဂါလက္ခဏာစု ၉၀ မျိုး
• ကိုယ်ဝန် ၁၀ ပတ်မှ စစ်ဆေးနိုင်ပါသည်။
• မိခင်၏ သွေးနမူနာ အသုံးပြုပါသည်။
• ရလဒ် ၇-၁၀ ရက်ခန့်

ဤစစ်ဆေးမှုသည် ကနဦးစစ်ဆေးမှုသာ ဖြစ်ပြီး
ရောဂါအတည်ပြုစစ်ဆေးမှု မဟုတ်ပါ။""",

        "2": """🌿 Allergy 107

• ဓာတ်မတည့်မှုဖြစ်စေသော အရာ ၁၀၇ မျိုး
• အစားအစာနှင့် ပတ်ဝန်းကျင်ဆိုင်ရာ အရာများ
• သွေးနမူနာဖြင့် စစ်ဆေးခြင်း

ရလဒ်ကို ရောဂါလက္ခဏာများနှင့် တွဲဖက်သုံးသပ်ရန် လိုအပ်ပါသည်။""",

        "3": """🎗️ HPV & LBC

• HPV ဗိုင်းရပ်စ် စစ်ဆေးခြင်း
• သားအိမ်ခေါင်းဆဲလ် စစ်ဆေးခြင်း
• သားအိမ်ခေါင်းကင်ဆာ ကနဦးစစ်ဆေးခြင်း

ဆရာဝန်နှင့် တိုင်ပင်ပါ။""",

        "4": """🔬 DNA Testing

• DNA သွေးသားတော်စပ်မှု စစ်ဆေးခြင်း
• ဖခင်နှင့် ကလေး တော်စပ်မှု စစ်ဆေးခြင်း

တရားဝင်အသုံးပြုနိုင်မှုနှင့် စစ်ဆေးမှုဆိုင်ရာ
သတ်မှတ်ချက်များကို ဝန်ထမ်းထံ မေးမြန်းပါ။""",

        "5": f"""👨‍💼 ဝန်ထမ်းနှင့် ဆက်သွယ်ရန်

Atlas Link (Thailand)
Thai Medic Link

WhatsApp: {CONTACT}

စိတ်ဝင်စားသော ဝန်ဆောင်မှုကို ပြောပြပါ။"""
    },

    "en": {

        "1": """🧬 NIPT Genome Wide

• Screening for 113 abnormalities
• Covers 23 chromosome pairs
• Includes 90 syndromes
• Available from 10 weeks of pregnancy
• Maternal blood sample
• Results approximately 7-10 days

This is a screening test, not a diagnostic test.""",

        "2": """🌿 Allergy 107

• 107 allergen testing
• Food and environmental allergens
• Blood sample

Results should be interpreted with clinical history.""",

        "3": """🎗️ HPV & LBC

• HPV testing
• Liquid-based cytology
• Cervical cancer screening

Consult your doctor for appropriate screening.""",

        "4": """🔬 DNA Testing

• DNA relationship testing
• Paternity testing
• Other biological relationship testing

Legal use depends on the test type and collection procedure.""",

        "5": f"""👨‍💼 Contact Staff

Atlas Link (Thailand)
Thai Medic Link

WhatsApp: {CONTACT}

Please tell us which service you are interested in."""
    }
}

# ==========================================
# FOOTER
# ==========================================

FOOTERS = {

    "th": "\n\nพิมพ์ 0 กลับเมนูหลัก\nพิมพ์ 5 ติดต่อเจ้าหน้าที่",

    "lo": "\n\nພິມ 0 ກັບຄືນເມນູຫຼັກ\nພິມ 5 ຕິດຕໍ່ພະນັກງານ",

    "zh": "\n\n输入 0 返回主菜单\n输入 5 联系工作人员",

    "my": "\n\n0 ကို ရိုက်၍ ပင်မမီနူးသို့ ပြန်သွားပါ။\n5 ကို ရိုက်၍ ဝန်ထမ်းနှင့် ဆက်သွယ်ပါ။",

    "en": "\n\nType 0 for the main menu.\nType 5 to contact staff."
}

# ==========================================
# LANGUAGE DETECTION
# ==========================================

LANGUAGE_COMMANDS = {
    "ไทย": "th",
    "thai": "th",
    "ລາວ": "lo",
    "lao": "lo",
    "中文": "zh",
    "chinese": "zh",
    "မြန်မာ": "my",
    "burmese": "my",
    "myanmar": "my",
    "english": "en"
}


def detect_language(text, previous="th"):

    clean = text.strip().lower()

    if clean in LANGUAGE_COMMANDS:
        return LANGUAGE_COMMANDS[clean]

    patterns = {
        "th": r"[\u0E00-\u0E7F]",
        "lo": r"[\u0E80-\u0EFF]",
        "zh": r"[\u3400-\u9FFF]",
        "my": r"[\u1000-\u109F\uAA60-\uAA7F]"
    }

    scores = {
        lang: len(re.findall(pattern, text))
        for lang, pattern in patterns.items()
    }

    best = max(scores, key=scores.get)

    if scores[best] > 0:
        return best

    if clean in {
        "menu", "nipt", "dna",
        "allergy", "hpv", "lbc",
        "contact", "start"
    }:
        return previous

    if re.search(r"[a-zA-Z]", text):
        return "en"

    return previous


# ==========================================
# REPLY ENGINE
# ==========================================

def reply(text, sender_id):

    clean = text.strip().lower()

    with language_lock:

        previous = user_languages.get(
            sender_id, "th"
        )

        lang = detect_language(
            text, previous
        )

        user_languages[sender_id] = lang

    if clean in LANGUAGE_COMMANDS:
        return MENUS[lang]

    clean = clean.translate(
        str.maketrans(
            "၀၁၂၃၄၅၆၇၈၉๐๑๒๓๔๕๖๗๘๙໐໑໒໓໔໕໖໗໘໙",
            "012345678901234567890123456789"
        )
    )

    clean = re.sub(
        r"[\uFE0F\u20E3]", "", clean
    )

    menu_commands = {
        "0", "menu", "start",
        "เมนู", "เมนูหลัก",
        "ເມນູ", "ເມນູຫຼັກ",
        "菜单", "主菜单",
        "မီနူး"
    }

    if clean in menu_commands:
        return MENUS[lang]

    if clean in SERVICES[lang]:
        return (
            SERVICES[lang][clean]
            + FOOTERS[lang]
        )

    keywords = {

        "1": [
            "nipt", "genome wide",
            "genome-wide"
        ],

        "2": [
            "allergy", "ภูมิแพ้",
            "ພູມແພ້", "过敏",
            "ဓာတ်မတည့်"
        ],

        "3": [
            "hpv", "lbc",
            "ปากมดลูก",
            "ປາກມົດລູກ",
            "宫颈癌", "သားအိမ်ခေါင်း"
        ],

        "4": [
            "dna", "paternity",
            "สายเลือด", "ສາຍເລືອດ",
            "亲缘", "亲子", "သွေးသား"
        ],

        "5": [
            "contact", "staff",
            "เจ้าหน้าที่", "พนักงาน",
            "ພະນັກງານ",
            "工作人员", "人工客服",
            "ဝန်ထမ်း"
        ]
    }

    for number, words in keywords.items():

        if any(word in clean for word in words):

            return (
                SERVICES[lang][number]
                + FOOTERS[lang]
            )

    return MENUS[lang]


# ==========================================
# SEND MESSAGE TO MESSENGER
# ==========================================

def send_message(sender_id, message):

    if not PAGE_ACCESS_TOKEN:

        print(
            "[ERROR] PAGE_ACCESS_TOKEN missing",
            flush=True
        )

        return

    url = (
        f"https://graph.facebook.com/"
        f"{GRAPH_API_VERSION}/me/messages"
    )

    payload = {
        "recipient": {
            "id": sender_id
        },
        "messaging_type": "RESPONSE",
        "message": {
            "text": message
        }
    }

    headers = {
        "Authorization":
            f"Bearer {PAGE_ACCESS_TOKEN}"
    }

    try:

        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=10
        )

        print(
            "[SEND] Status:",
            response.status_code,
            flush=True
        )

        if not response.ok:

            error = response.json().get(
                "error", {}
            )

            print(
                "[SEND ERROR] Code:",
                error.get("code"),
                "Subcode:",
                error.get("error_subcode"),
                flush=True
            )

    except Exception as error:

        print(
            "[SEND ERROR]",
            type(error).__name__,
            flush=True
        )


# ==========================================
# HOME
# ==========================================

@app.route("/", methods=["GET"])
def home():

    return "Arkemyst AI Python v3 is running!", 200


# ==========================================
# WEBHOOK VERIFICATION
# ==========================================

@app.route("/webhook", methods=["GET"])
def verify_webhook():

    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if (
        mode == "subscribe"
        and VERIFY_TOKEN
        and token == VERIFY_TOKEN
        and challenge is not None
    ):

        print(
            "[WEBHOOK] Verified",
            flush=True
        )

        return challenge, 200

    return "Forbidden", 403


# ==========================================
# WEBHOOK MESSAGE RECEIVER
# ==========================================

@app.route("/webhook", methods=["POST"])
def receive_webhook():

    print(
        "[WEBHOOK] POST received",
        flush=True
    )

    if not APP_SECRET:

        print(
            "[403] APP_SECRET missing",
            flush=True
        )

        return "Forbidden", 403

    signature = request.headers.get(
        "X-Hub-Signature-256", ""
    )

    if not re.fullmatch(
        r"sha256=[a-fA-F0-9]{64}",
        signature
    ):

        print(
            "[403] INVALID_SIGNATURE",
            flush=True
        )

        return "Forbidden", 403

    raw_body = request.get_data()

    expected = hmac.new(
        APP_SECRET.encode("utf-8"),
        raw_body,
        hashlib.sha256
    ).digest()

    actual = bytes.fromhex(
        signature[7:]
    )

    if not hmac.compare_digest(
        actual, expected
    ):

        print(
            "[403] SIGNATURE_MISMATCH",
            flush=True
        )

        return "Forbidden", 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return "Invalid JSON", 400

    if data.get("object") != "page":
        return "OK", 200

    for entry in data.get("entry", []):

        for event in entry.get("messaging", []):

            sender_id = event.get(
                "sender", {}
            ).get("id")

            if not sender_id:
                continue

            message = event.get(
                "message", {}
            )

            if message.get("is_echo"):
                continue

            text = message.get("text")

            if not isinstance(text, str):
                continue

            answer = reply(
                text, sender_id
            )

            send_message(
                sender_id, answer
            )

    return "EVENT_RECEIVED", 200


# ==========================================
# STARTUP CHECK
# ==========================================

print(
    "[START] Arkemyst AI v3",
    flush=True
)

print(
    "[CHECK] Secret length:",
    len(APP_SECRET),
    flush=True
)

print(
    "[CHECK] Extra whitespace:",
    APP_SECRET != APP_SECRET.strip(),
    flush=True
)

print(
    "[CHECK] Hex format:",
    bool(
        re.fullmatch(
            r"[0-9a-fA-F]{32}",
            APP_SECRET
        )
    ),
    flush=True
)

if __name__ == "__main__":

    port = int(
        os.getenv("PORT", "10000")
    )

    app.run(
        host="0.0.0.0",
        port=port
    )

