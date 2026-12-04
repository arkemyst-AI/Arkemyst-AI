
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
# COMPANY INFORMATION
# ==========================================

COMPANY_NAME = "Atlas Link (Thailand)"
BOT_NAME = "Arkemyst AI"

WHATSAPP_NUMBER = "+66959535549"
WHATSAPP_LINK = "https://wa.me/66959535549"

CONTACT = (
    f"WhatsApp: {WHATSAPP_NUMBER}\n"
    f"{WHATSAPP_LINK}"
)

# ==========================================
# STARTUP
# ==========================================

print("[STARTUP] Arkemyst AI Python v3.1", flush=True)
print("[SYSTEM] Multilingual Chatbot Enabled", flush=True)
print("[SYSTEM] Supported: TH LO ZH MY EN KO VI", flush=True)
print("[SYSTEM] WhatsApp:", WHATSAPP_NUMBER, flush=True)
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
# AUTOMATIC LANGUAGE DETECTION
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
        "thanks",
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

    return None


# ==========================================
# MULTILINGUAL RESPONSE DATABASE
# ==========================================

RESPONSES = {

    # ======================================
    # THAI
    # ======================================

    "th": {

        "greeting":

            "สวัสดีครับ ยินดีต้อนรับสู่ Arkemyst AI\n"
            "Atlas Link (Thailand)\n\n"
            "กรุณาเลือกบริการที่สนใจ\n"
            "1. NIPT Genome Wide\n"
            "2. Allergy 107\n"
            "3. HPV & LBC\n"
            "4. DNA Testing\n"
            "5. ติดต่อเจ้าหน้าที่\n\n"
            + CONTACT,

        "price":

            "กรุณาระบุรายการตรวจที่สนใจ "
            "เพื่อให้เจ้าหน้าที่แจ้งราคาปัจจุบันครับ\n\n"
            + CONTACT,

        "nipt":

            "NIPT Genome Wide\n"
            "การตรวจคัดกรองความผิดปกติ"
            "ของโครโมโซมทารกในครรภ์\n"
            "สามารถตรวจได้ตั้งแต่อายุครรภ์ 10 สัปดาห์\n"
            "เป็นการตรวจคัดกรอง ไม่ใช่การวินิจฉัย\n\n"
            "สนใจสอบถามราคา แพ็กเกจ "
            "หรือการเตรียมตัวก่อนตรวจครับ?\n\n"
            + CONTACT,

        "allergy":

            "Allergy 107\n"
            "บริการตรวจสารก่อภูมิแพ้\n"
            "กรุณาระบุข้อมูลที่ต้องการสอบถามครับ\n\n"
            + CONTACT,

        "hpv":

            "บริการตรวจ HPV และ LBC "
            "เพื่อคัดกรองความเสี่ยงมะเร็งปากมดลูก\n\n"
            + CONTACT,

        "dna":

            "บริการตรวจ DNA\n"
            "กรุณาระบุประเภทการตรวจ DNA "
            "ที่ท่านสนใจครับ\n\n"
            + CONTACT,

        "staff":

            "สามารถติดต่อเจ้าหน้าที่ได้โดยตรงผ่าน WhatsApp\n\n"
            + CONTACT,

        "thanks":

            "ขอบคุณที่ติดต่อ Atlas Link (Thailand) ครับ",

        "default":

            "ได้รับข้อความแล้วครับ\n"
            "กรุณาระบุรายการตรวจที่สนใจ "
            "หรือติดต่อเจ้าหน้าที่เพื่อสอบถามเพิ่มเติม\n\n"
            + CONTACT

    },

    # ======================================
    # LAO
    # ======================================

    "lo": {

        "greeting":

            "ສະບາຍດີ!\n"
            "ຍິນດີຕ້ອນຮັບສູ່ Arkemyst AI\n"
            "Atlas Link (Thailand)\n\n"
            "ກະລຸນາເລືອກບໍລິການ:\n"
            "1. NIPT Genome Wide\n"
            "2. Allergy 107\n"
            "3. HPV & LBC\n"
            "4. DNA Testing\n"
            "5. ຕິດຕໍ່ພະນັກງານ\n\n"
            + CONTACT,

        "price":

            "ກະລຸນາລະບຸລາຍການກວດທີ່ສົນໃຈ "
            "ເພື່ອໃຫ້ພະນັກງານແຈ້ງລາຄາປັດຈຸບັນ\n\n"
            + CONTACT,

        "nipt":

            "NIPT Genome Wide\n"
            "ການກວດຄັດກອງຄວາມຜິດປົກກະຕິ"
            "ຂອງໂຄໂມໂຊມຂອງລູກໃນທ້ອງ\n"
            "ສາມາດກວດໄດ້ຕັ້ງແຕ່ອາຍຸຄັນ 10 ອາທິດ\n"
            "ເປັນການກວດຄັດກອງ ບໍ່ແມ່ນການວິນິດໄສ\n\n"
            "ທ່ານສົນໃຈສອບຖາມລາຄາ "
            "ຫຼື ແພັກເກັດບໍ?\n\n"
            + CONTACT,

        "allergy":

            "Allergy 107\n"
            "ບໍລິການກວດຫາສານກໍ່ພູມແພ້\n\n"
            + CONTACT,

        "hpv":

            "ບໍລິການກວດ HPV ແລະ LBC "
            "ເພື່ອຄັດກອງຄວາມສ່ຽງມະເຮັງປາກມົດລູກ\n\n"
            + CONTACT,

        "dna":

            "ກະລຸນາລະບຸປະເພດການກວດ DNA "
            "ທີ່ທ່ານສົນໃຈ\n\n"
            + CONTACT,

        "staff":

            "ສາມາດຕິດຕໍ່ພະນັກງານໂດຍກົງຜ່ານ WhatsApp\n\n"
            + CONTACT,

        "thanks":

            "ຂອບໃຈທີ່ຕິດຕໍ່ Atlas Link (Thailand)",

        "default":

            "ໄດ້ຮັບຂໍ້ຄວາມແລ້ວ\n"
            "ກະລຸນາລະບຸລາຍການກວດທີ່ສົນໃຈ\n\n"
            + CONTACT

    },

    # ======================================
    # CHINESE
    # ======================================

    "zh": {

        "greeting":

            "您好！欢迎使用 Arkemyst AI。\n"
            "Atlas Link (Thailand)\n\n"
            "请选择您感兴趣的服务：\n"
            "1. NIPT 全基因组筛查\n"
            "2. Allergy 107 过敏原检测\n"
            "3. HPV & LBC\n"
            "4. DNA 检测\n"
            "5. 联系工作人员\n\n"
            + CONTACT,

        "price":

            "请提供您感兴趣的检测项目，"
            "工作人员将为您提供最新价格。\n\n"
            + CONTACT,

        "nipt":

            "NIPT Genome Wide 全基因组筛查\n"
            "用于筛查胎儿染色体异常，"
            "可从孕10周开始检测。\n"
            "本检测属于筛查，并非确诊。\n\n"
            "请问您想了解价格、套餐还是检测前准备？\n\n"
            + CONTACT,

        "allergy":

            "Allergy 107 过敏原检测服务。\n"
            "请问您需要了解哪些信息？\n\n"
            + CONTACT,

        "hpv":

            "我们提供 HPV 和 LBC 检测，"
            "用于宫颈癌风险筛查。\n\n"
            + CONTACT,

        "dna":

            "请告知您需要咨询的 DNA 检测类型。\n\n"
            + CONTACT,

        "staff":

            "您可以通过 WhatsApp 直接联系工作人员。\n\n"
            + CONTACT,

        "thanks":

            "感谢您联系 Atlas Link (Thailand)。",

        "default":

            "已收到您的消息。\n"
            "请告知您感兴趣的检测项目。\n\n"
            + CONTACT

    },

    # ======================================
    # BURMESE
    # ======================================

    "my": {

        "greeting":

            "မင်္ဂလာပါ။\n"
            "Arkemyst AI မှ ကြိုဆိုပါတယ်။\n"
            "Atlas Link (Thailand)\n\n"
            "ဝန်ဆောင်မှုကို ရွေးချယ်ပါ။\n"
            "1. NIPT Genome Wide\n"
            "2. Allergy 107\n"
            "3. HPV & LBC\n"
            "4. DNA Testing\n"
            "5. ဝန်ထမ်းနှင့် ဆက်သွယ်ရန်\n\n"
            + CONTACT,

        "price":

            "စိတ်ဝင်စားသော စစ်ဆေးမှုကို ဖော်ပြပေးပါ။ "
            "ဝန်ထမ်းမှ လက်ရှိဈေးနှုန်းကို အသိပေးပါမည်။\n\n"
            + CONTACT,

        "nipt":

            "NIPT Genome Wide သည် သန္ဓေသား၏ "
            "ခရိုမိုဆုန်း မူမမှန်မှုများကို စစ်ဆေးခြင်းဖြစ်ပြီး "
            "ကိုယ်ဝန် ၁၀ ပတ်မှ စတင်စစ်ဆေးနိုင်ပါသည်။\n"
            "ဤစစ်ဆေးမှုသည် ကနဦးစစ်ဆေးမှုဖြစ်ပြီး "
            "အတည်ပြုရောဂါရှာဖွေမှု မဟုတ်ပါ။\n\n"
            + CONTACT,

        "allergy":

            "Allergy 107 သည် ဓာတ်မတည့်မှုဖြစ်စေသော "
            "ပစ္စည်းများကို စစ်ဆေးသည့် ဝန်ဆောင်မှုဖြစ်ပါသည်။\n\n"
            + CONTACT,

        "hpv":

            "သားအိမ်ခေါင်းကင်ဆာ ဖြစ်နိုင်ခြေကို "
            "စစ်ဆေးရန် HPV နှင့် LBC ဝန်ဆောင်မှုရှိပါသည်။\n\n"
            + CONTACT,

        "dna":

            "စိတ်ဝင်စားသော DNA စစ်ဆေးမှုအမျိုးအစားကို "
            "ဖော်ပြပေးပါ။\n\n"
            + CONTACT,

        "staff":

            "WhatsApp မှတစ်ဆင့် ဝန်ထမ်းနှင့် "
            "တိုက်ရိုက်ဆက်သွယ်နိုင်ပါသည်။\n\n"
            + CONTACT,

        "thanks":

            "Atlas Link (Thailand) ကို ဆက်သွယ်သည့်အတွက် "
            "ကျေးဇူးတင်ပါသည်။",

        "default":

            "သင့်စာကို လက်ခံရရှိပါပြီ။\n"
            "စိတ်ဝင်စားသော စစ်ဆေးမှုကို ဖော်ပြပေးပါ။\n\n"
            + CONTACT

    },

    # ======================================
    # ENGLISH
    # ======================================

    "en": {

        "greeting":

            "Hello! Welcome to Arkemyst AI.\n"
            "Atlas Link (Thailand)\n\n"
            "Please select a service:\n"
            "1. NIPT Genome Wide\n"
            "2. Allergy 107\n"
            "3. HPV & LBC\n"
            "4. DNA Testing\n"
            "5. Contact our staff\n\n"
            + CONTACT,

        "price":

            "Please specify the test you are interested in "
            "so our staff can provide the current price.\n\n"
            + CONTACT,

        "nipt":

            "NIPT Genome Wide screens for fetal "
            "chromosomal abnormalities from 10 weeks "
            "of pregnancy.\n"
            "This is a screening test, not a diagnostic test.\n\n"
            "Would you like information about pricing, "
            "packages, or test preparation?\n\n"
            + CONTACT,

        "allergy":

            "Allergy 107 is an allergen testing service.\n"
            "What information would you like to know?\n\n"
            + CONTACT,

        "hpv":

            "We provide HPV and LBC testing "
            "for cervical cancer risk screening.\n\n"
            + CONTACT,

        "dna":

            "Please specify the type of DNA test "
            "you are interested in.\n\n"
            + CONTACT,

        "staff":

            "You can contact our staff directly via WhatsApp.\n\n"
            + CONTACT,

        "thanks":

            "Thank you for contacting Atlas Link (Thailand).",

        "default":

            "Thank you for your message.\n"
            "Please specify the laboratory service "
            "you are interested in.\n\n"
            + CONTACT

    },

    # ======================================
    # KOREAN
    # ======================================

    "ko": {

        "greeting":

            "안녕하세요! Arkemyst AI입니다.\n"
            "Atlas Link (Thailand)\n\n"
            "원하시는 서비스를 선택해 주세요.\n"
            "1. NIPT Genome Wide\n"
            "2. Allergy 107\n"
            "3. HPV & LBC\n"
            "4. DNA 검사\n"
            "5. 직원 상담\n\n"
            + CONTACT,

        "price":

            "관심 있는 검사 항목을 알려주시면 "
            "담당자가 현재 가격을 안내해 드리겠습니다.\n\n"
            + CONTACT,

        "nipt":

            "NIPT Genome Wide는 태아 염색체 이상을 "
            "선별하는 검사이며 임신 10주부터 가능합니다.\n"
            "확진 검사가 아닌 선별 검사입니다.\n\n"
            + CONTACT,

        "allergy":

            "Allergy 107은 알레르기 유발 물질 검사입니다.\n\n"
            + CONTACT,

        "hpv":

            "자궁경부암 위험 선별을 위한 "
            "HPV 및 LBC 검사를 제공합니다.\n\n"
            + CONTACT,

        "dna":

            "원하시는 DNA 검사 종류를 알려주세요.\n\n"
            + CONTACT,

        "staff":

            "WhatsApp을 통해 담당자에게 직접 문의하실 수 있습니다.\n\n"
            + CONTACT,

        "thanks":

            "Atlas Link (Thailand)에 문의해 주셔서 감사합니다.",

        "default":

            "메시지를 받았습니다.\n"
            "관심 있는 검사 항목을 알려주세요.\n\n"
            + CONTACT

    },

    # ======================================
    # VIETNAMESE
    # ======================================

    "vi": {

        "greeting":

            "Xin chào! Chào mừng đến với Arkemyst AI.\n"
            "Atlas Link (Thailand)\n\n"
            "Vui lòng chọn dịch vụ:\n"
            "1. NIPT Genome Wide\n"
            "2. Allergy 107\n"
            "3. HPV & LBC\n"
            "4. Xét nghiệm DNA\n"
            "5. Liên hệ nhân viên\n\n"
            + CONTACT,

        "price":

            "Vui lòng cho biết xét nghiệm bạn quan tâm "
            "để nhân viên cung cấp giá hiện tại.\n\n"
            + CONTACT,

        "nipt":

            "NIPT Genome Wide là xét nghiệm sàng lọc "
            "bất thường nhiễm sắc thể thai nhi "
            "từ tuần thai thứ 10.\n"
            "Đây là xét nghiệm sàng lọc, không phải xét nghiệm chẩn đoán.\n\n"
            + CONTACT,

        "allergy":

            "Allergy 107 là dịch vụ xét nghiệm dị nguyên.\n\n"
            + CONTACT,

        "hpv":

            "Chúng tôi cung cấp xét nghiệm HPV và LBC "
            "để sàng lọc nguy cơ ung thư cổ tử cung.\n\n"
            + CONTACT,

        "dna":

            "Vui lòng cho biết loại xét nghiệm DNA "
            "bạn quan tâm.\n\n"
            + CONTACT,

        "staff":

            "Bạn có thể liên hệ trực tiếp với nhân viên qua WhatsApp.\n\n"
            + CONTACT,

        "thanks":

            "Cảm ơn bạn đã liên hệ Atlas Link (Thailand).",

        "default":

            "Chúng tôi đã nhận được tin nhắn.\n"
            "Vui lòng cho biết xét nghiệm bạn quan tâm.\n\n"
            + CONTACT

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

        "staff": [

            "เจ้าหน้าที่",
            "แอดมิน",
            "พนักงาน",
            "ติดต่อคน",
            "เบอร์โทร",
            "whatsapp",
            "whatapp",
            "contact",
            "staff",
            "human",
            "admin",
            "phone number",
            "ພະນັກງານ",
            "ເບີໂທ",
            "人工客服",
            "工作人员",
            "联系电话",
            "联系方式",
            "ဝန်ထမ်း",
            "직원",
            "상담원",
            "nhân viên",
            "liên hệ"

        ],

        "price": [

            "ราคา",
            "เท่าไหร่",
            "เท่าไร",
            "price",
            "cost",
            "how much",
            "ລາຄາ",
            "ເທົ່າໃດ",
            "价格",
            "多少钱",
            "費用",
            "费用",
            "價錢",
            "ဈေး",
            "စျေး",
            "ဘယ်လောက်",
            "가격",
            "얼마",
            "giá",
            "bao nhiêu",
            "bao nhieu"

        ],

        "nipt": [

            "nipt",
            "genome",
            "นิฟ",
            "นิพท์",
            "无创",
            "無創"

        ],

        "allergy": [

            "allergy",
            "ภูมิแพ้",
            "ພູມແພ້",
            "过敏",
            "過敏",
            "ဓာတ်မတည့်",
            "알레르기",
            "dị ứng"

        ],

        "hpv": [

            "hpv",
            "lbc",
            "ปากมดลูก",
            "ປາກມົດລູກ",
            "宫颈",
            "宮頸",
            "자궁경부",
            "cổ tử cung"

        ],

        "dna": [

            "dna",
            "ดีเอ็นเอ",
            "亲子鉴定",
            "親子鑑定",
            "paternity"

        ],

        "thanks": [

            "ขอบคุณ",
            "ຂອບໃຈ",
            "thank you",
            "thanks",
            "谢谢",
            "謝謝",
            "ကျေးဇူးတင်",
            "감사합니다",
            "cảm ơn",
            "cam on"

        ],

        "greeting": [

            "สวัสดี",
            "หวัดดี",
            "ສະບາຍດີ",
            "你好",
            "您好",
            "မင်္ဂလာပါ",
            "안녕하세요",
            "xin chào",
            "xin chao",
            "hello",
            "good morning",
            "good evening"

        ]

    }

    for intent, words in keywords.items():

        if any(word in value for word in words):

            return intent

    if value in [
        "hi", "hey", "menu", "เมนู", "ເມນູ"
    ]:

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
        language,
        RESPONSES["en"]
    )

    answer = responses.get(
        intent,
        responses["default"]
    )

    return answer


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/", methods=["GET"])
def home():

    return (

        "Arkemyst AI Python v3.1 is running! "
        "Multilingual Chatbot: "
        "TH LO ZH MY EN KO VI"

    ), 200


# ==========================================
# WEBHOOK VERIFICATION
# ==========================================

@app.route("/webhook", methods=["GET"])
def verify():

    mode = request.args.get("hub.mode")

    token = request.args.get(
        "hub.verify_token", ""
    )

    challenge = request.args.get(
        "hub.challenge", ""
    )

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

        print(
            "[503] APP_SECRET_MISSING",
            flush=True
        )

        return "Not configured", 503

    signature = request.headers.get(

        "X-Hub-Signature-256", ""

    )

    if not signature:

        print(
            "[403] SIGNATURE_MISSING",
            flush=True
        )

        return "Missing signature", 403

    if not re.fullmatch(

        r"sha256=[a-fA-F0-9]{64}",
        signature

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

        print(
            "[403] SIGNATURE_MISMATCH",
            flush=True
        )

        return "Invalid signature", 403

    print(
        "[SECURITY] Signature verified",
        flush=True
    )

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        print(
            "[400] INVALID_PAYLOAD",
            flush=True
        )

        return "Invalid payload", 400

    if data.get("object") != "page":

        print(
            "[WEBHOOK] Ignored event",
            flush=True
        )

        return "Ignored", 200

    print(
        "[WEBHOOK] VALID_PAYLOAD",
        flush=True
    )

    failed = False

    for entry in data.get("entry", []):

        for event in entry.get("messaging", []):

            message = event.get("message", {})

            if message.get("is_echo"):

                continue

            sender = event.get(
                "sender", {}
            ).get("id")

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

        print(
            "[WEBHOOK] REPLY_FAILED",
            flush=True
        )

        return "Send failed", 502

    print(
        "[200] WEBHOOK_ACCEPTED",
        flush=True
    )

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

                error = response.json().get(
                    "error", {}
                )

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
