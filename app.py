
import os
import re
import hmac
import hashlib
import requests
import unicodedata

from threading import Lock
from collections import OrderedDict
from flask import Flask, request

app = Flask(__name__)

# ==========================================
# ARKEMYST AI PYTHON V4.0
# ATLAS LINK (THAILAND)
# MULTILINGUAL MEDICAL CHATBOT
# ==========================================

PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN", "")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "")
APP_SECRET = os.getenv("APP_SECRET", "")
GRAPH_API_VERSION = os.getenv("GRAPH_API_VERSION", "")

BOT_NAME = "Arkemyst AI"
COMPANY_NAME = "Atlas Link (Thailand)"

# WhatsApp: Menu 5 only

WHATSAPP_NUMBER = "+66959535549"
WHATSAPP_LINK = "https://wa.me/66959535549"

# Optional company logo: public HTTPS image URL
LOGO_URL = os.getenv("LOGO_URL", "").strip()

HEADER = (
    "🧬 ARKEMYST AI\n"
    "🏢 ATLAS LINK (THAILAND)\n"
    "━━━━━━━━━━━━━━━━━━\n"
)

print("[STARTUP] Arkemyst AI Python v4.0", flush=True)
print("[SYSTEM] Multilingual Medical Chatbot", flush=True)
print("[SYSTEM] Languages: TH LO ZH MY EN KO VI", flush=True)
print("[CHECK] App Secret:", bool(APP_SECRET), flush=True)
print("[CHECK] Page Token:", bool(PAGE_ACCESS_TOKEN), flush=True)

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

    value = unicodedata.normalize(
        "NFC", str(text)
    ).lower().strip()

    patterns = {
        "th": r"[\u0E00-\u0E7F]",
        "lo": r"[\u0E80-\u0EFF]",
        "zh": r"[\u3400-\u4DBF\u4E00-\u9FFF]",
        "my": r"[\u1000-\u109F\uAA60-\uAA7F\uA9E0-\uA9FF]",
        "ko": r"[\uAC00-\uD7AF\u1100-\u11FF]"
    }

    scores = {
        lang: len(re.findall(pattern, value))
        for lang, pattern in patterns.items()
    }

    best = max(scores, key=scores.get)

    if scores[best] > 0:
        return best

    if re.search(
        r"[ăâđêôơưảãạằắặầấậẻẽẹềếệỉĩị"
        r"ỏõọồốộờớợủũụừứựỷỹỵ]",
        value
    ):
        return "vi"

    if any(word in value for word in [
        "xin chao", "xin chào",
        "cam on", "cảm ơn",
        "xet nghiem", "xét nghiệm",
        "bao nhieu", "bao nhiêu",
        "giá", "dị ứng", "liên hệ"
    ]):
        return "vi"

    english_words = [
        "hello", "hi", "hey",
        "good morning", "good evening",
        "price", "cost", "how much",
        "thank you", "thanks", "please",
        "test", "help", "what", "where",
        "when", "information", "contact",
        "staff", "preparation", "sample",
        "blood", "pregnancy", "details",
        "fasting", "benefits"
    ]

    for word in english_words:
        if re.search(
            r"\b" + re.escape(word) + r"\b",
            value
        ):
            return "en"

    return None


# ==========================================
# THAI LANGUAGE
# ==========================================

TH = {

    "greeting": (
        "สวัสดีครับ ยินดีต้อนรับสู่ Arkemyst AI\n"
        "บริการข้อมูลทางห้องปฏิบัติการ\n\n"
        "🧬 1. NIPT Genome Wide\n"
        "คัดกรองความผิดปกติทางพันธุกรรม 113 รายการ\n\n"
        "🌿 2. Allergy 107\n"
        "ตรวจสารก่อภูมิแพ้ 107 รายการ\n\n"
        "🎗️ 3. HPV & LBC\n"
        "ตรวจคัดกรองมะเร็งปากมดลูก\n\n"
        "🔬 4. DNA Testing\n"
        "ตรวจพิสูจน์ความสัมพันธ์ทางพันธุกรรม\n\n"
        "👨‍💼 5. ติดต่อพนักงาน\n\n"
        "📲 กรุณาพิมพ์หมายเลข 1–5"
    ),

    "nipt": (
        "🧬 1. NIPT Genome Wide\n"
        "ตรวจคัดกรองความผิดปกติทางพันธุกรรม"
        "ของทารกในครรภ์\n\n"
        "📋 รายละเอียดการตรวจ\n"
        "• คัดกรอง 113 รายการ ตามขอบเขตแพ็กเกจ\n"
        "• ครอบคลุมโครโมโซม 23 คู่\n"
        "• 90 กลุ่มอาการทางพันธุกรรม\n"
        "• รวมถึงดาวน์ซินโดรม (Trisomy 21)\n"
        "เอ็ดเวิร์ดซินโดรม (Trisomy 18) "
        "และพาทัวซินโดรม (Trisomy 13)\n\n"
        "🩸 สิ่งส่งตรวจ\n"
        "• เลือดคุณแม่\n\n"
        "📝 การเตรียมตัว\n"
        "• อายุครรภ์ตั้งแต่ 10 สัปดาห์ขึ้นไป\n"
        "• ไม่ต้องงดน้ำและอาหาร\n\n"
        "✅ ประโยชน์และข้อดี\n"
        "• คัดกรองความเสี่ยงได้ตั้งแต่ระยะแรก\n"
        "• ไม่ต้องเจาะน้ำคร่ำสำหรับการคัดกรองนี้\n"
        "• ช่วยวางแผนการดูแลครรภ์\n"
        "• ไม่รุกล้ำทารกในครรภ์\n\n"
        "⚠️ หมายเหตุ\n"
        "เป็นการตรวจคัดกรอง ไม่ใช่การวินิจฉัยยืนยัน "
        "ผลความเสี่ยงสูงควรได้รับคำปรึกษา"
        "และพิจารณาตรวจยืนยันตามคำแนะนำแพทย์"
    ),

    "allergy": (
        "🌿 2. Allergy 107\n"
        "ตรวจสารก่อภูมิแพ้ 107 รายการ\n\n"
        "📋 รายละเอียดการตรวจ\n"
        "ตรวจระดับ Specific IgE ต่อสารก่อภูมิแพ้ "
        "ตามรายการของชุดตรวจ เช่น\n"
        "• อาหาร\n"
        "• ไรฝุ่น\n"
        "• เกสรพืช\n"
        "• เชื้อรา\n"
        "• สารก่อภูมิแพ้จากสัตว์\n\n"
        "🩸 สิ่งส่งตรวจ\n"
        "• เลือด\n\n"
        "📝 การเตรียมตัว\n"
        "• ไม่ต้องงดน้ำและอาหาร\n"
        "• โดยทั่วไปไม่จำเป็นต้องหยุดยาต้านฮิสตามีน\n"
        "• ไม่ควรหยุดยาที่แพทย์สั่งเอง\n\n"
        "✅ ประโยชน์และข้อดี\n"
        "• ช่วยค้นหาสารที่อาจกระตุ้นอาการแพ้\n"
        "• ช่วยวางแผนหลีกเลี่ยงสารก่อภูมิแพ้\n"
        "• ช่วยประกอบการวินิจฉัยและรักษา\n\n"
        "⚠️ หมายเหตุ\n"
        "ผล Specific IgE เป็นบวกไม่ได้ยืนยัน"
        "ว่ามีอาการแพ้เสมอไป ต้องแปลผลร่วมกับ"
        "อาการและประวัติผู้ป่วย"
    ),

    "hpv": (
        "🎗️ 3. HPV & LBC\n"
        "ตรวจคัดกรองมะเร็งปากมดลูก\n\n"
        "📋 รายละเอียดการตรวจ\n"
        "• ตรวจหาเชื้อ HPV ตามชนิดที่ชุดตรวจครอบคลุม\n"
        "• ตรวจความผิดปกติของเซลล์ปากมดลูก\n"
        "• ใช้เทคนิค Liquid-Based Cytology (LBC)\n\n"
        "🧪 สิ่งส่งตรวจ\n"
        "• เซลล์จากปากมดลูก\n\n"
        "📝 การเตรียมตัว\n"
        "• หลีกเลี่ยงการตรวจขณะมีประจำเดือน\n"
        "• งดมีเพศสัมพันธ์ประมาณ 48 ชั่วโมง\n"
        "• งดสวนล้างช่องคลอดประมาณ 48 ชั่วโมง\n"
        "• หลีกเลี่ยงการใช้ยาสอดประมาณ 48 ชั่วโมง "
        "หรือตามคำแนะนำแพทย์\n\n"
        "✅ ประโยชน์และข้อดี\n"
        "• ตรวจหาการติดเชื้อ HPV ที่ชุดตรวจครอบคลุม\n"
        "• ตรวจพบความผิดปกติของเซลล์ก่อนเป็นมะเร็ง\n"
        "• ช่วยวางแผนติดตามและดูแลตั้งแต่ระยะแรก\n\n"
        "⚠️ หมายเหตุ\n"
        "ผล HPV เป็นบวกไม่ได้หมายความว่า"
        "เป็นมะเร็งปากมดลูก"
    ),

    "dna": (
        "🔬 4. DNA Testing\n"
        "ตรวจพิสูจน์ความสัมพันธ์ทางพันธุกรรม\n\n"
        "📋 รายละเอียดการตรวจ\n"
        "• ตรวจความสัมพันธ์ พ่อ–ลูก\n"
        "• ตรวจความสัมพันธ์ แม่–ลูก\n"
        "• ตรวจพิสูจน์ความสัมพันธ์ทางสายเลือด\n"
        "• ตรวจความเป็นบิดาของทารกในครรภ์"
        "แบบไม่รุกล้ำ\n\n"
        "🧪 สิ่งส่งตรวจ\n"
        "• เลือดหรือเซลล์เยื่อบุกระพุ้งแก้ม\n"
        "• กรณีตรวจระหว่างตั้งครรภ์ใช้เลือดคุณแม่ "
        "ร่วมกับตัวอย่างจากผู้ที่คาดว่าเป็นบิดา\n\n"
        "📝 การเตรียมตัว\n"
        "• ไม่ต้องอดอาหารสำหรับการเจาะเลือด\n"
        "• กรณีเก็บเซลล์กระพุ้งแก้ม "
        "ควรงดอาหาร เครื่องดื่ม และสูบบุหรี่ "
        "30–60 นาที หรือตามข้อกำหนดชุดเก็บตัวอย่าง\n\n"
        "✅ ประโยชน์และข้อดี\n"
        "• พิสูจน์ความสัมพันธ์ด้วยหลักฐานทางวิทยาศาสตร์\n"
        "• มีความแม่นยำสูงเมื่อใช้วิธีตรวจที่ผ่านการรับรอง\n"
        "• สามารถตรวจความเป็นบิดาระหว่างตั้งครรภ์"
        "แบบไม่รุกล้ำได้\n\n"
        "⚠️ หมายเหตุ\n"
        "การนำผลไปใช้ทางกฎหมายต้องตรวจสอบ"
        "ข้อกำหนดและกระบวนการยืนยันตัวบุคคลก่อน"
    ),

    "staff": (
        "👨‍💼 5. ติดต่อพนักงาน\n\n"
        "สอบถามราคา แพ็กเกจ นัดหมาย "
        "และข้อมูลการส่งตรวจเพิ่มเติม\n\n"
        "เจ้าหน้าที่ Atlas Link (Thailand)\n"
        "สามารถติดต่อผ่าน WhatsApp ได้โดยตรง"
    ),

    "price": (
        "💰 สอบถามราคาค่าตรวจ\n\n"
        "กรุณาระบุรายการตรวจที่สนใจ "
        "หรือติดต่อพนักงานเพื่อสอบถามราคาปัจจุบัน\n\n"
        "👨‍💼 พิมพ์ 5 เพื่อติดต่อพนักงาน"
    ),

    "thanks": (
        "🙏 ขอบคุณที่ไว้วางใจ "
        "Atlas Link (Thailand) ครับ"
    ),

    "default": (
        "ได้รับข้อความแล้วครับ\n"
        "กรุณาระบุบริการตรวจที่สนใจ\n\n"
        "📲 พิมพ์ 0 เพื่อดูเมนูหลัก\n"
        "👨‍💼 พิมพ์ 5 เพื่อติดต่อพนักงาน"
    ),

    "back": "↩️ พิมพ์ 0 เพื่อกลับสู่เมนูหลัก"
}

# ==========================================
# LAO LANGUAGE
# ==========================================

LO = {

    "greeting": (
        "ສະບາຍດີ! ຍິນດີຕ້ອນຮັບສູ່ Arkemyst AI\n"
        "ບໍລິການຂໍ້ມູນການກວດວິເຄາະ\n\n"
        "🧬 1. NIPT Genome Wide\n"
        "ກວດຄັດກອງພັນທຸກຳ 113 ລາຍການ\n\n"
        "🌿 2. Allergy 107\n"
        "ກວດຫາສານກໍ່ພູມແພ້ 107 ລາຍການ\n\n"
        "🎗️ 3. HPV & LBC\n"
        "ກວດຄັດກອງມະເຮັງປາກມົດລູກ\n\n"
        "🔬 4. DNA Testing\n"
        "ກວດພິສູດສາຍເລືອດ\n\n"
        "👨‍💼 5. ຕິດຕໍ່ພະນັກງານ\n\n"
        "📲 ກະລຸນາພິມເລກ 1–5"
    ),

    "nipt": (
        "🧬 1. NIPT Genome Wide\n"
        "ກວດຄັດກອງຄວາມຜິດປົກກະຕິ"
        "ທາງພັນທຸກຳຂອງລູກໃນທ້ອງ\n\n"
        "📋 ລາຍລະອຽດການກວດ\n"
        "• 113 ລາຍການ ຕາມຂອບເຂດແພັກເກັດ\n"
        "• ຄອບຄຸມໂຄໂມໂຊມ 23 ຄູ່\n"
        "• 90 ກຸ່ມອາການທາງພັນທຸກຳ\n"
        "• ລວມທັງ Down syndrome, T21, T18, T13\n\n"
        "🩸 ສິ່ງສົ່ງກວດ\n"
        "• ເລືອດແມ່ຖືພາ\n\n"
        "📝 ການກຽມຕົວ\n"
        "• ອາຍຸຄັນ 10 ອາທິດຂຶ້ນໄປ\n"
        "• ບໍ່ຕ້ອງງົດນ້ຳ ແລະ ອາຫານ\n\n"
        "✅ ປະໂຫຍດ\n"
        "• ຄັດກອງຄວາມສ່ຽງໄດ້ແຕ່ໄລຍະຕົ້ນ\n"
        "• ບໍ່ຕ້ອງເຈາະນ້ຳຄ່ຳສຳລັບການຄັດກອງນີ້\n"
        "• ຊ່ວຍວາງແຜນການດູແລການຖືພາ\n\n"
        "⚠️ ໝາຍເຫດ\n"
        "ເປັນການກວດຄັດກອງ ບໍ່ແມ່ນການວິນິດໄສຢືນຢັນ. "
        "ຖ້າຜົນມີຄວາມສ່ຽງສູງ ຄວນປຶກສາແພດ"
    ),

    "allergy": (
        "🌿 2. Allergy 107\n"
        "ກວດຫາສານກໍ່ພູມແພ້ 107 ລາຍການ\n\n"
        "📋 ລາຍລະອຽດ\n"
        "ກວດ Specific IgE ຕໍ່ສານກໍ່ພູມແພ້ "
        "ເຊັ່ນ ອາຫານ, ໄຮຝຸ່ນ, ເກສອນພືດ, "
        "ເຊື້ອລາ ແລະ ສານຈາກສັດ\n\n"
        "🩸 ສິ່ງສົ່ງກວດ: ເລືອດ\n\n"
        "📝 ການກຽມຕົວ\n"
        "• ບໍ່ຕ້ອງງົດນ້ຳ ແລະ ອາຫານ\n"
        "• ໂດຍທົ່ວໄປບໍ່ຈຳເປັນຕ້ອງຢຸດຢາຕ້ານຮິສຕາມີນ\n"
        "• ບໍ່ຄວນຢຸດຢາທີ່ແພດສັ່ງເອງ\n\n"
        "✅ ປະໂຫຍດ\n"
        "• ຊ່ວຍຄົ້ນຫາສານທີ່ອາດກະຕຸ້ນອາການແພ້\n"
        "• ຊ່ວຍວາງແຜນຫຼີກລ່ຽງສານກໍ່ພູມແພ້\n"
        "• ຊ່ວຍປະກອບການວິນິດໄສ ແລະ ປິ່ນປົວ\n\n"
        "⚠️ ຕ້ອງແປຜົນຮ່ວມກັບອາການ"
        "ແລະ ປະຫວັດຄົນເຈັບ"
    ),

    "hpv": (
        "🎗️ 3. HPV & LBC\n"
        "ກວດຄັດກອງມະເຮັງປາກມົດລູກ\n\n"
        "📋 ລາຍລະອຽດ\n"
        "• ກວດຫາເຊື້ອ HPV ຕາມຊະນິດທີ່ຊຸດກວດຄອບຄຸມ\n"
        "• ກວດເຊວປາກມົດລູກດ້ວຍເຕັກນິກ LBC\n\n"
        "🧪 ສິ່ງສົ່ງກວດ\n"
        "• ເຊວຈາກປາກມົດລູກ\n\n"
        "📝 ການກຽມຕົວ\n"
        "• ຫຼີກລ່ຽງການກວດໃນໄລຍະມີປະຈຳເດືອນ\n"
        "• ງົດຮ່ວມເພດປະມານ 48 ຊົ່ວໂມງ\n"
        "• ຫຼີກລ່ຽງການສວນລ້າງຊ່ອງຄອດ "
        "ແລະ ຢາສອດປະມານ 48 ຊົ່ວໂມງ\n\n"
        "✅ ປະໂຫຍດ\n"
        "• ກວດຫາເຊື້ອ HPV\n"
        "• ກວດພົບເຊວຜິດປົກກະຕິກ່ອນເປັນມະເຮັງ\n"
        "• ຊ່ວຍໃຫ້ໄດ້ຮັບການດູແລແຕ່ໄລຍະຕົ້ນ\n\n"
        "⚠️ ຜົນ HPV ບວກ ບໍ່ໄດ້ໝາຍຄວາມວ່າເປັນມະເຮັງ"
    ),

    "dna": (
        "🔬 4. DNA Testing\n"
        "ກວດພິສູດຄວາມສຳພັນທາງສາຍເລືອດ\n\n"
        "📋 ລາຍລະອຽດ\n"
        "• ພິສູດຄວາມເປັນພໍ່–ລູກ\n"
        "• ພິສູດຄວາມເປັນແມ່–ລູກ\n"
        "• ກວດຄວາມເປັນພໍ່ຂອງລູກໃນທ້ອງແບບບໍ່ຮຸກລ້ຳ\n\n"
        "🧪 ສິ່ງສົ່ງກວດ\n"
        "• ເລືອດ ຫຼື ເຊວຈາກກະພຸ້ງແກ້ມ\n"
        "• ການກວດໃນໄລຍະຖືພາ "
        "ໃຊ້ເລືອດແມ່ ແລະ ຕົວຢ່າງຈາກຜູ້ທີ່ຄາດວ່າເປັນພໍ່\n\n"
        "📝 ການກຽມຕົວ\n"
        "• ການເຈາະເລືອດບໍ່ຕ້ອງອົດອາຫານ\n"
        "• ການເກັບເຊວກະພຸ້ງແກ້ມ ຄວນງົດອາຫານ "
        "ເຄື່ອງດື່ມ ແລະ ສູບຢາ 30–60 ນາທີ "
        "ຫຼື ຕາມຂໍ້ກຳນົດຊຸດເກັບຕົວຢ່າງ\n\n"
        "✅ ປະໂຫຍດ\n"
        "• ພິສູດສາຍເລືອດດ້ວຍຫຼັກຖານວິທະຍາສາດ\n"
        "• ມີຄວາມແມ່ນຍຳສູງດ້ວຍວິທີກວດທີ່ຜ່ານການຮັບຮອງ\n\n"
        "⚠️ ການນຳຜົນໄປໃຊ້ທາງກົດໝາຍ "
        "ຕ້ອງກວດສອບເງື່ອນໄຂກ່ອນ"
    ),

    "staff": (
        "👨‍💼 5. ຕິດຕໍ່ພະນັກງານ\n\n"
        "ສອບຖາມລາຄາ ແພັກເກັດ "
        "ການນັດໝາຍ ແລະ ການສົ່ງກວດ\n\n"
        "ສາມາດຕິດຕໍ່ພະນັກງານ "
        "Atlas Link (Thailand) ຜ່ານ WhatsApp"
    ),

    "price": (
        "💰 ສອບຖາມລາຄາ\n\n"
        "ກະລຸນາລະບຸລາຍການກວດທີ່ສົນໃຈ\n"
        "👨‍💼 ພິມ 5 ເພື່ອສອບຖາມລາຄາກັບພະນັກງານ"
    ),

    "thanks": (
        "🙏 ຂອບໃຈທີ່ໄວ້ວາງໃຈ Atlas Link (Thailand)"
    ),

    "default": (
        "ໄດ້ຮັບຂໍ້ຄວາມແລ້ວ\n"
        "ກະລຸນາລະບຸລາຍການກວດທີ່ສົນໃຈ\n\n"
        "📲 ພິມ 0 ເພື່ອເບິ່ງເມນູຫຼັກ\n"
        "👨‍💼 ພິມ 5 ເພື່ອຕິດຕໍ່ພະນັກງານ"
    ),

    "back": "↩️ ພິມ 0 ເພື່ອກັບຄືນເມນູຫຼັກ"
}

# ==========================================
# CHINESE LANGUAGE
# ==========================================

ZH = {

    "greeting": (
        "您好！欢迎使用 Arkemyst AI。\n"
        "医学实验室检测咨询服务\n\n"
        "🧬 1. NIPT 全基因组筛查\n"
        "113项遗传异常筛查\n\n"
        "🌿 2. Allergy 107\n"
        "107项过敏原检测\n\n"
        "🎗️ 3. HPV & LBC\n"
        "宫颈癌筛查\n\n"
        "🔬 4. DNA 检测\n"
        "亲缘关系鉴定\n\n"
        "👨‍💼 5. 联系工作人员\n\n"
        "📲 请输入数字1–5选择服务"
    ),

    "nipt": (
        "🧬 1. NIPT 全基因组筛查\n\n"
        "📋 检测内容\n"
        "• 根据套餐筛查113项遗传异常\n"
        "• 覆盖23对染色体\n"
        "• 包括90种遗传综合征\n"
        "• 包括唐氏综合征、18三体及13三体\n\n"
        "🩸 检测样本：孕妇外周血\n\n"
        "📝 检测前准备\n"
        "• 孕10周及以上\n"
        "• 无需禁食或禁水\n\n"
        "✅ 检测优势\n"
        "• 妊娠早期评估遗传异常风险\n"
        "• 本筛查无需羊水穿刺\n"
        "• 有助于制定孕期管理计划\n\n"
        "⚠️ 注意事项\n"
        "本检测属于筛查，并非确诊。"
        "高风险结果应接受遗传咨询，"
        "并根据医生建议进行确诊检查。"
    ),

    "allergy": (
        "🌿 2. Allergy 107 过敏原检测\n\n"
        "📋 检测内容\n"
        "检测107项过敏原相关的特异性IgE，"
        "包括食物、尘螨、花粉、霉菌及动物相关过敏原。\n\n"
        "🩸 检测样本：血液\n\n"
        "📝 检测前准备\n"
        "• 无需禁食或禁水\n"
        "• 通常无需停用抗组胺药物\n"
        "• 请勿自行停用处方药\n\n"
        "✅ 检测优势\n"
        "• 帮助识别可能引起过敏症状的物质\n"
        "• 协助制定过敏原回避方案\n"
        "• 辅助临床诊断及治疗\n\n"
        "⚠️ 检测结果需结合症状及病史综合判断。"
    ),

    "hpv": (
        "🎗️ 3. HPV & LBC 宫颈癌筛查\n\n"
        "📋 检测内容\n"
        "• 检测套餐覆盖的HPV病毒型别\n"
        "• 液基细胞学检查（LBC）\n"
        "• 筛查宫颈细胞异常\n\n"
        "🧪 检测样本：宫颈细胞\n\n"
        "📝 检测前准备\n"
        "• 尽量避开月经期\n"
        "• 检测前约48小时避免性生活\n"
        "• 避免阴道冲洗及使用阴道药物，"
        "或遵循医生指导\n\n"
        "✅ 检测优势\n"
        "• 检测HPV感染\n"
        "• 发现癌前细胞异常\n"
        "• 有助于早期随访及治疗\n\n"
        "⚠️ HPV阳性不代表已经患有宫颈癌。"
    ),

    "dna": (
        "🔬 4. DNA 亲缘关系鉴定\n\n"
        "📋 检测内容\n"
        "• 父子或父女亲子鉴定\n"
        "• 母子或母女亲子鉴定\n"
        "• 血缘关系鉴定\n"
        "• 无创产前亲子鉴定\n\n"
        "🧪 检测样本\n"
        "• 血液或口腔黏膜细胞\n"
        "• 产前鉴定使用孕妇血液，"
        "并提供疑似父亲的样本\n\n"
        "📝 检测前准备\n"
        "• 采血无需空腹\n"
        "• 采集口腔样本前30–60分钟避免饮食、"
        "饮水及吸烟，或遵循采样套件要求\n\n"
        "✅ 检测优势\n"
        "• 通过科学证据确认亲缘关系\n"
        "• 经验证的检测方法具有较高准确性\n"
        "• 可进行无创产前亲子鉴定\n\n"
        "⚠️ 如需用于法律用途，请事先确认"
        "身份核验及相关法律要求。"
    ),

    "staff": (
        "👨‍💼 5. 联系工作人员\n\n"
        "咨询检测价格、套餐、预约及送检方式。\n\n"
        "您可以通过WhatsApp直接联系 "
        "Atlas Link (Thailand) 工作人员。"
    ),

    "price": (
        "💰 检测价格咨询\n\n"
        "请告知您感兴趣的检测项目。\n"
        "👨‍💼 输入5联系工作人员获取最新价格。"
    ),

    "thanks": (
        "🙏 感谢您对 Atlas Link (Thailand) 的信任。"
    ),

    "default": (
        "已收到您的消息。\n"
        "请告知您感兴趣的检测项目。\n\n"
        "📲 输入0查看主菜单\n"
        "👨‍💼 输入5联系工作人员"
    ),

    "back": "↩️ 输入0返回主菜单"
}

# ==========================================
# BURMESE LANGUAGE
# ==========================================

MY = {

    "greeting": (
        "မင်္ဂလာပါ။ Arkemyst AI မှ ကြိုဆိုပါတယ်။\n"
        "ဓာတ်ခွဲစစ်ဆေးမှုဆိုင်ရာ အချက်အလက်ဝန်ဆောင်မှု\n\n"
        "🧬 1. NIPT Genome Wide\n"
        "မျိုးရိုးဗီဇဆိုင်ရာ အခြေအနေ ၁၁၃ မျိုး စစ်ဆေးခြင်း\n\n"
        "🌿 2. Allergy 107\n"
        "ဓာတ်မတည့်မှုဖြစ်စေသော ပစ္စည်း ၁၀၇ မျိုး\n\n"
        "🎗️ 3. HPV & LBC\n"
        "သားအိမ်ခေါင်းကင်ဆာ စစ်ဆေးခြင်း\n\n"
        "🔬 4. DNA Testing\n"
        "မျိုးရိုးဗီဇနှင့် သွေးသားတော်စပ်မှု စစ်ဆေးခြင်း\n\n"
        "👨‍💼 5. ဝန်ထမ်းနှင့် ဆက်သွယ်ရန်\n\n"
        "📲 နံပါတ် 1–5 ကို ရွေးချယ်ပါ။"
    ),

    "nipt": (
        "🧬 1. NIPT Genome Wide\n\n"
        "📋 စစ်ဆေးမှုအသေးစိတ်\n"
        "• သတ်မှတ်ထားသော အခြေအနေ ၁၁၃ မျိုး\n"
        "• ခရိုမိုဆုန်း ၂၃ စုံ\n"
        "• မျိုးရိုးဗီဇဆိုင်ရာ ရောဂါစု ၉၀ မျိုး\n"
        "• Down syndrome, T21, T18 နှင့် T13\n\n"
        "🩸 နမူနာ: ကိုယ်ဝန်ဆောင်မိခင်၏ သွေး\n\n"
        "📝 ကြိုတင်ပြင်ဆင်မှု\n"
        "• ကိုယ်ဝန် ၁၀ ပတ်နှင့်အထက်\n"
        "• အစားအသောက်နှင့် ရေ ဖြတ်ရန် မလိုပါ။\n\n"
        "✅ အကျိုးကျေးဇူးများ\n"
        "• ကိုယ်ဝန်အစောပိုင်းတွင် အန္တရာယ်ကို စစ်ဆေးနိုင်ခြင်း\n"
        "• ဤစစ်ဆေးမှုအတွက် ရေမြွှာရည်ယူရန် မလိုခြင်း\n"
        "• ကိုယ်ဝန်စောင့်ရှောက်မှု စီစဉ်နိုင်ခြင်း\n\n"
        "⚠️ ဤစစ်ဆေးမှုသည် ကနဦးစစ်ဆေးမှုဖြစ်ပြီး "
        "အတည်ပြုရောဂါရှာဖွေမှု မဟုတ်ပါ။ "
        "အန္တရာယ်မြင့်မားပါက ဆရာဝန်နှင့် တိုင်ပင်ပါ။"
    ),

    "allergy": (
        "🌿 2. Allergy 107\n\n"
        "📋 Specific IgE ဖြင့် ဓာတ်မတည့်မှုဖြစ်စေသော "
        "ပစ္စည်း ၁၀၇ မျိုးကို စစ်ဆေးခြင်း။ "
        "အစားအစာ၊ ဖုန်မှုန့်ပိုး၊ ပန်းဝတ်မှုန်၊ မှိုနှင့် "
        "တိရစ္ဆာန်ဆိုင်ရာ ပစ္စည်းများ ပါဝင်နိုင်ပါသည်။\n\n"
        "🩸 နမူနာ: သွေး\n\n"
        "📝 ကြိုတင်ပြင်ဆင်မှု\n"
        "• အစားအသောက်နှင့် ရေ ဖြတ်ရန် မလိုပါ။\n"
        "• ပုံမှန်အားဖြင့် antihistamine ဆေး ရပ်ရန် မလိုပါ။\n"
        "• ဆရာဝန်ညွှန်ကြားသောဆေးကို ကိုယ်တိုင်မရပ်ပါနှင့်။\n\n"
        "✅ အကျိုးကျေးဇူးများ\n"
        "• ဓာတ်မတည့်မှုဖြစ်စေနိုင်သော ပစ္စည်းများကို ရှာဖွေခြင်း\n"
        "• ရှောင်ရှားရန် အစီအစဉ်ချမှတ်ခြင်း\n"
        "• ရောဂါရှာဖွေမှုနှင့် ကုသမှုကို အထောက်အကူပြုခြင်း\n\n"
        "⚠️ ရလဒ်ကို ရောဂါလက္ခဏာနှင့် "
        "လူနာရာဇဝင်တို့ဖြင့် ပေါင်းစပ်သုံးသပ်ရပါမည်။"
    ),

    "hpv": (
        "🎗️ 3. HPV & LBC\n\n"
        "📋 သားအိမ်ခေါင်းကင်ဆာ ကနဦးစစ်ဆေးမှု\n"
        "HPV ပိုးနှင့် သားအိမ်ခေါင်းဆဲလ်များကို "
        "Liquid-Based Cytology (LBC) ဖြင့် စစ်ဆေးခြင်း။\n\n"
        "🧪 နမူနာ: သားအိမ်ခေါင်းဆဲလ်များ\n\n"
        "📝 ကြိုတင်ပြင်ဆင်မှု\n"
        "• ရာသီလာနေချိန်ကို ရှောင်ပါ။\n"
        "• ၄၈ နာရီခန့် လိင်ဆက်ဆံခြင်းကို ရှောင်ပါ။\n"
        "• မိန်းမကိုယ်အတွင်း ဆေးကြောခြင်းနှင့် "
        "ဆေးထည့်ခြင်းကို ရှောင်ပါ။\n\n"
        "✅ အကျိုးကျေးဇူးများ\n"
        "• HPV ပိုးကူးစက်မှုကို ရှာဖွေနိုင်ခြင်း\n"
        "• ကင်ဆာမဖြစ်မီ ဆဲလ်ပြောင်းလဲမှုကို သိရှိနိုင်ခြင်း\n"
        "• အစောပိုင်း စောင့်ရှောက်မှုရရှိနိုင်ခြင်း\n\n"
        "⚠️ HPV positive ဖြစ်ခြင်းသည် "
        "ကင်ဆာရှိသည်ဟု မဆိုလိုပါ။"
    ),

    "dna": (
        "🔬 4. DNA Testing\n\n"
        "📋 ဖခင်–ကလေး၊ မိခင်–ကလေးနှင့် "
        "သွေးသားတော်စပ်မှု စစ်ဆေးခြင်း။ "
        "ကိုယ်ဝန်ဆောင်စဉ် ထိုးဖောက်မှုမရှိသော "
        "ဖခင်ဖြစ်ကြောင်း စစ်ဆေးမှုလည်း ပါဝင်ပါသည်။\n\n"
        "🧪 နမူနာ\n"
        "• သွေး သို့မဟုတ် ပါးစောင်အတွင်းရှိ ဆဲလ်များ\n"
        "• ကိုယ်ဝန်ဆောင်စဉ် စစ်ဆေးရန် မိခင်သွေးနှင့် "
        "ဖခင်ဖြစ်နိုင်သူ၏ နမူနာကို အသုံးပြုပါသည်။\n\n"
        "📝 ကြိုတင်ပြင်ဆင်မှု\n"
        "• သွေးယူရန် အစာဖြတ်ရန် မလိုပါ။\n"
        "• ပါးစောင်နမူနာမယူမီ ၃၀–၆၀ မိနစ် "
        "အစားအသောက်၊ သောက်စရာနှင့် ဆေးလိပ်ကို "
        "ရှောင်ပါ သို့မဟုတ် နမူနာယူကိရိယာညွှန်ကြားချက်ကို လိုက်နာပါ။\n\n"
        "✅ သိပ္ပံနည်းကျ သွေးသားတော်စပ်မှုကို "
        "တိကျမှုမြင့်မားစွာ စစ်ဆေးနိုင်ပါသည်။\n\n"
        "⚠️ ဥပဒေဆိုင်ရာ အသုံးပြုမှုအတွက် "
        "သတ်မှတ်ချက်များကို ကြိုတင်စစ်ဆေးပါ။"
    ),

    "staff": (
        "👨‍💼 5. ဝန်ထမ်းနှင့် ဆက်သွယ်ရန်\n\n"
        "စစ်ဆေးမှုဈေးနှုန်း၊ အစီအစဉ်၊ ရက်ချိန်းနှင့် "
        "နမူနာပေးပို့မှုအကြောင်း မေးမြန်းနိုင်ပါသည်။\n\n"
        "Atlas Link (Thailand) ဝန်ထမ်းကို "
        "WhatsApp မှတစ်ဆင့် ဆက်သွယ်ပါ။"
    ),

    "price": (
        "💰 စစ်ဆေးမှုဈေးနှုန်း\n\n"
        "စိတ်ဝင်စားသော စစ်ဆေးမှုကို ဖော်ပြပါ။\n"
        "👨‍💼 လက်ရှိဈေးနှုန်းအတွက် 5 ကို ရိုက်ထည့်ပါ။"
    ),

    "thanks": (
        "🙏 Atlas Link (Thailand) ကို ယုံကြည်မှုအတွက် "
        "ကျေးဇူးတင်ပါသည်။"
    ),

    "default": (
        "သင့်စာကို လက်ခံရရှိပါပြီ။\n"
        "စိတ်ဝင်စားသော စစ်ဆေးမှုကို ဖော်ပြပါ။\n\n"
        "📲 ပင်မမီနူးအတွက် 0 ကို ရိုက်ထည့်ပါ။\n"
        "👨‍💼 ဝန်ထမ်းအတွက် 5 ကို ရိုက်ထည့်ပါ။"
    ),

    "back": "↩️ ပင်မမီနူးသို့ ပြန်ရန် 0 ကို ရိုက်ထည့်ပါ။"
}

# ==========================================
# ENGLISH LANGUAGE
# ==========================================

EN = {

    "greeting": (
        "Hello! Welcome to Arkemyst AI.\n"
        "Medical laboratory information service\n\n"
        "🧬 1. NIPT Genome Wide\n"
        "Screening for 113 genetic conditions\n\n"
        "🌿 2. Allergy 107\n"
        "107-allergen testing\n\n"
        "🎗️ 3. HPV & LBC\n"
        "Cervical cancer screening\n\n"
        "🔬 4. DNA Testing\n"
        "Genetic relationship testing\n\n"
        "👨‍💼 5. Contact our staff\n\n"
        "📲 Please enter a number from 1 to 5."
    ),

    "nipt": (
        "🧬 1. NIPT Genome Wide\n"
        "Prenatal genetic screening\n\n"
        "📋 Test details\n"
        "• 113 conditions according to the selected panel\n"
        "• Coverage of 23 chromosome pairs\n"
        "• 90 genetic syndromes\n"
        "• Includes Down syndrome (Trisomy 21), "
        "Trisomy 18 and Trisomy 13\n\n"
        "🩸 Specimen\n"
        "• Maternal blood\n\n"
        "📝 Preparation\n"
        "• From 10 weeks of pregnancy\n"
        "• No fasting required\n\n"
        "✅ Benefits\n"
        "• Early assessment of genetic risks\n"
        "• No amniocentesis required for this screening\n"
        "• Supports pregnancy care planning\n"
        "• Non-invasive screening\n\n"
        "⚠️ Important\n"
        "This is a screening test, not a diagnostic test. "
        "High-risk results require clinical counseling "
        "and consideration of confirmatory testing."
    ),

    "allergy": (
        "🌿 2. Allergy 107\n\n"
        "📋 Test details\n"
        "Measures allergen-specific IgE against 107 "
        "allergens in the panel, including foods, "
        "dust mites, pollen, molds and animal allergens.\n\n"
        "🩸 Specimen: Blood\n\n"
        "📝 Preparation\n"
        "• No fasting required\n"
        "• Antihistamines generally do not need to be stopped\n"
        "• Do not discontinue prescribed medication "
        "without medical advice\n\n"
        "✅ Benefits\n"
        "• Helps identify potential allergy triggers\n"
        "• Supports allergen avoidance planning\n"
        "• Assists clinical diagnosis and treatment\n\n"
        "⚠️ Positive specific IgE does not necessarily "
        "mean clinical allergy. Results must be interpreted "
        "with symptoms and medical history."
    ),

    "hpv": (
        "🎗️ 3. HPV & LBC\n"
        "Cervical cancer screening\n\n"
        "📋 Test details\n"
        "• HPV detection according to the test panel\n"
        "• Cervical cell examination using "
        "Liquid-Based Cytology (LBC)\n\n"
        "🧪 Specimen: Cervical cells\n\n"
        "📝 Preparation\n"
        "• Avoid testing during menstruation if possible\n"
        "• Avoid sexual intercourse for about 48 hours\n"
        "• Avoid vaginal douching and vaginal medicines "
        "for about 48 hours, or follow medical instructions\n\n"
        "✅ Benefits\n"
        "• Detects HPV infection covered by the test\n"
        "• Helps identify precancerous cellular changes\n"
        "• Supports early follow-up and treatment\n\n"
        "⚠️ An HPV-positive result does not mean "
        "that you have cervical cancer."
    ),

    "dna": (
        "🔬 4. DNA Testing\n"
        "Genetic relationship testing\n\n"
        "📋 Test details\n"
        "• Paternity testing\n"
        "• Maternity testing\n"
        "• Biological relationship testing\n"
        "• Non-invasive prenatal paternity testing\n\n"
        "🧪 Specimen\n"
        "• Blood or buccal swab, depending on the test\n"
        "• Prenatal testing requires maternal blood "
        "and a sample from the alleged father\n\n"
        "📝 Preparation\n"
        "• No fasting required for blood collection\n"
        "• Avoid food, drinks and smoking for 30–60 "
        "minutes before a buccal swab, or follow kit instructions\n\n"
        "✅ Benefits\n"
        "• Scientific evidence of biological relationships\n"
        "• High accuracy with validated testing methods\n"
        "• Non-invasive prenatal paternity testing is available\n\n"
        "⚠️ Legal use requires appropriate identity "
        "verification and collection procedures."
    ),

    "staff": (
        "👨‍💼 5. Contact our staff\n\n"
        "Ask about prices, packages, appointments "
        "and specimen submission.\n\n"
        "Contact Atlas Link (Thailand) staff directly "
        "via WhatsApp."
    ),

    "price": (
        "💰 Pricing information\n\n"
        "Please specify the test you are interested in.\n"
        "👨‍💼 Enter 5 to contact our staff for current pricing."
    ),

    "thanks": (
        "🙏 Thank you for trusting Atlas Link (Thailand)."
    ),

    "default": (
        "Thank you for your message.\n"
        "Please specify the laboratory service "
        "you are interested in.\n\n"
        "📲 Enter 0 to view the main menu.\n"
        "👨‍💼 Enter 5 to contact our staff."
    ),

    "back": "↩️ Enter 0 to return to the main menu."
}

# ==========================================
# KOREAN LANGUAGE
# ==========================================

KO = {

    "greeting": (
        "안녕하세요! Arkemyst AI입니다.\n"
        "의학 검사 안내 서비스\n\n"
        "🧬 1. NIPT Genome Wide\n"
        "113개 유전적 이상 선별검사\n\n"
        "🌿 2. Allergy 107\n"
        "107종 알레르기 유발 물질 검사\n\n"
        "🎗️ 3. HPV & LBC\n"
        "자궁경부암 선별검사\n\n"
        "🔬 4. DNA 검사\n"
        "유전적 친자 관계 검사\n\n"
        "👨‍💼 5. 직원 상담\n\n"
        "📲 번호 1–5를 입력해 주세요."
    ),

    "nipt": (
        "🧬 1. NIPT Genome Wide\n\n"
        "📋 검사 내용\n"
        "• 검사 패널에 따른 113개 항목\n"
        "• 23쌍의 염색체\n"
        "• 90종 유전 증후군\n"
        "• 다운증후군, 18번 및 13번 삼염색체 포함\n\n"
        "🩸 검체: 임산부 혈액\n\n"
        "📝 검사 준비\n"
        "• 임신 10주 이상\n"
        "• 금식 불필요\n\n"
        "✅ 장점\n"
        "• 임신 초기 유전적 위험 평가\n"
        "• 본 선별검사에는 양수천자가 필요하지 않음\n"
        "• 임신 관리 계획에 도움\n\n"
        "⚠️ 확진 검사가 아닌 선별검사입니다. "
        "고위험 결과는 의료진과 상담해야 합니다."
    ),

    "allergy": (
        "🌿 2. Allergy 107\n\n"
        "📋 음식, 집먼지진드기, 꽃가루, 곰팡이, "
        "동물 관련 알레르기 유발 물질 등 "
        "107개 항목에 대한 특이 IgE 검사입니다.\n\n"
        "🩸 검체: 혈액\n\n"
        "📝 검사 준비\n"
        "• 금식 불필요\n"
        "• 일반적으로 항히스타민제 중단 불필요\n"
        "• 처방약을 임의로 중단하지 마세요.\n\n"
        "✅ 장점\n"
        "• 알레르기 유발 가능 물질 파악\n"
        "• 회피 계획 수립\n"
        "• 진단 및 치료에 도움\n\n"
        "⚠️ 검사 결과는 증상과 병력을 함께 고려해야 합니다."
    ),

    "hpv": (
        "🎗️ 3. HPV & LBC\n\n"
        "📋 HPV 검사와 액상세포검사(LBC)를 통한 "
        "자궁경부암 선별검사입니다.\n\n"
        "🧪 검체: 자궁경부 세포\n\n"
        "📝 검사 준비\n"
        "• 가능하면 생리 기간을 피하세요.\n"
        "• 검사 전 약 48시간 동안 성관계를 피하세요.\n"
        "• 질 세척 및 질 내 약물 사용을 피하세요.\n\n"
        "✅ 장점\n"
        "• HPV 감염 확인\n"
        "• 전암성 세포 변화 발견\n"
        "• 조기 관리 및 치료에 도움\n\n"
        "⚠️ HPV 양성은 자궁경부암 확진을 의미하지 않습니다."
    ),

    "dna": (
        "🔬 4. DNA 검사\n\n"
        "📋 친자 관계 및 생물학적 혈연관계 검사, "
        "비침습적 산전 친자 검사\n\n"
        "🧪 검체\n"
        "• 혈액 또는 구강 점막 세포\n"
        "• 산전 검사는 임산부 혈액과 추정 아버지 검체 사용\n\n"
        "📝 검사 준비\n"
        "• 채혈 시 금식 불필요\n"
        "• 구강 검체 채취 전 30–60분 동안 "
        "음식, 음료 및 흡연을 피하거나 채취 키트 지침을 따르세요.\n\n"
        "✅ 장점\n"
        "• 과학적 근거를 통한 혈연관계 확인\n"
        "• 검증된 검사법을 통한 높은 정확도\n"
        "• 비침습적 산전 친자 검사 가능\n\n"
        "⚠️ 법적 사용은 별도의 신원 확인 및 절차가 필요합니다."
    ),

    "staff": (
        "👨‍💼 5. 직원 상담\n\n"
        "검사 가격, 패키지, 예약 및 검체 제출에 대해 "
        "문의하실 수 있습니다.\n\n"
        "WhatsApp을 통해 Atlas Link (Thailand) "
        "담당자에게 문의하세요."
    ),

    "price": (
        "💰 검사 가격 문의\n\n"
        "관심 있는 검사 항목을 알려주세요.\n"
        "👨‍💼 최신 가격은 5번을 입력하여 문의하세요."
    ),

    "thanks": (
        "🙏 Atlas Link (Thailand)를 이용해 주셔서 감사합니다."
    ),

    "default": (
        "메시지를 받았습니다.\n"
        "관심 있는 검사 항목을 알려주세요.\n\n"
        "📲 메인 메뉴: 0\n"
        "👨‍💼 직원 상담: 5"
    ),

    "back": "↩️ 메인 메뉴로 돌아가려면 0을 입력하세요."
}

# ==========================================
# VIETNAMESE LANGUAGE
# ==========================================

VI = {

    "greeting": (
        "Xin chào! Chào mừng đến với Arkemyst AI.\n"
        "Dịch vụ thông tin xét nghiệm y khoa\n\n"
        "🧬 1. NIPT Genome Wide\n"
        "Sàng lọc 113 bất thường di truyền\n\n"
        "🌿 2. Allergy 107\n"
        "Xét nghiệm 107 dị nguyên\n\n"
        "🎗️ 3. HPV & LBC\n"
        "Sàng lọc ung thư cổ tử cung\n\n"
        "🔬 4. Xét nghiệm DNA\n"
        "Xác định quan hệ huyết thống\n\n"
        "👨‍💼 5. Liên hệ nhân viên\n\n"
        "📲 Vui lòng nhập số từ 1–5."
    ),

    "nipt": (
        "🧬 1. NIPT Genome Wide\n\n"
        "📋 Nội dung xét nghiệm\n"
        "• Sàng lọc 113 bất thường theo phạm vi gói xét nghiệm\n"
        "• Bao phủ 23 cặp nhiễm sắc thể\n"
        "• 90 hội chứng di truyền\n"
        "• Bao gồm hội chứng Down, trisomy 18 và trisomy 13\n\n"
        "🩸 Mẫu xét nghiệm: Máu mẹ\n\n"
        "📝 Chuẩn bị\n"
        "• Từ tuần thai thứ 10\n"
        "• Không cần nhịn ăn\n\n"
        "✅ Lợi ích\n"
        "• Đánh giá nguy cơ di truyền sớm\n"
        "• Không cần chọc ối cho xét nghiệm sàng lọc này\n"
        "• Hỗ trợ lập kế hoạch chăm sóc thai kỳ\n\n"
        "⚠️ Đây là xét nghiệm sàng lọc, không phải "
        "xét nghiệm chẩn đoán xác định. "
        "Kết quả nguy cơ cao cần được bác sĩ tư vấn."
    ),

    "allergy": (
        "🌿 2. Allergy 107\n\n"
        "📋 Định lượng IgE đặc hiệu đối với 107 dị nguyên "
        "trong bộ xét nghiệm, bao gồm thực phẩm, mạt bụi, "
        "phấn hoa, nấm mốc và dị nguyên từ động vật.\n\n"
        "🩸 Mẫu xét nghiệm: Máu\n\n"
        "📝 Chuẩn bị\n"
        "• Không cần nhịn ăn\n"
        "• Thông thường không cần ngừng thuốc kháng histamine\n"
        "• Không tự ý ngừng thuốc kê đơn\n\n"
        "✅ Lợi ích\n"
        "• Xác định các tác nhân có thể gây dị ứng\n"
        "• Hỗ trợ kế hoạch tránh dị nguyên\n"
        "• Hỗ trợ chẩn đoán và điều trị\n\n"
        "⚠️ Cần diễn giải kết quả cùng triệu chứng và bệnh sử."
    ),

    "hpv": (
        "🎗️ 3. HPV & LBC\n\n"
        "📋 Xét nghiệm HPV kết hợp tế bào học "
        "nhúng dịch (LBC) để sàng lọc ung thư cổ tử cung.\n\n"
        "🧪 Mẫu xét nghiệm: Tế bào cổ tử cung\n\n"
        "📝 Chuẩn bị\n"
        "• Tránh xét nghiệm trong kỳ kinh nguyệt nếu có thể\n"
        "• Tránh quan hệ tình dục khoảng 48 giờ\n"
        "• Tránh thụt rửa âm đạo và sử dụng thuốc đặt "
        "khoảng 48 giờ hoặc theo hướng dẫn của bác sĩ\n\n"
        "✅ Lợi ích\n"
        "• Phát hiện nhiễm HPV\n"
        "• Phát hiện bất thường tế bào tiền ung thư\n"
        "• Hỗ trợ theo dõi và điều trị sớm\n\n"
        "⚠️ HPV dương tính không có nghĩa là mắc ung thư."
    ),

    "dna": (
        "🔬 4. Xét nghiệm DNA\n\n"
        "📋 Xét nghiệm quan hệ cha–con, mẹ–con, "
        "quan hệ huyết thống và xét nghiệm xác định "
        "cha trước sinh không xâm lấn.\n\n"
        "🧪 Mẫu xét nghiệm\n"
        "• Máu hoặc tế bào niêm mạc má\n"
        "• Xét nghiệm trước sinh sử dụng máu mẹ "
        "và mẫu của người cha giả định\n\n"
        "📝 Chuẩn bị\n"
        "• Không cần nhịn ăn khi lấy máu\n"
        "• Tránh ăn uống và hút thuốc 30–60 phút "
        "trước khi lấy mẫu niêm mạc má, "
        "hoặc theo hướng dẫn của bộ lấy mẫu\n\n"
        "✅ Lợi ích\n"
        "• Xác định quan hệ huyết thống bằng bằng chứng khoa học\n"
        "• Độ chính xác cao với phương pháp đã được thẩm định\n"
        "• Có thể xét nghiệm cha trước sinh không xâm lấn\n\n"
        "⚠️ Cần xác minh các yêu cầu trước khi "
        "sử dụng kết quả cho mục đích pháp lý."
    ),

    "staff": (
        "👨‍💼 5. Liên hệ nhân viên\n\n"
        "Tư vấn giá, gói xét nghiệm, đặt lịch "
        "và hướng dẫn gửi mẫu.\n\n"
        "Liên hệ trực tiếp nhân viên Atlas Link (Thailand) "
        "qua WhatsApp."
    ),

    "price": (
        "💰 Thông tin giá xét nghiệm\n\n"
        "Vui lòng cho biết xét nghiệm bạn quan tâm.\n"
        "👨‍💼 Nhập 5 để liên hệ nhân viên và nhận báo giá."
    ),

    "thanks": (
        "🙏 Cảm ơn bạn đã tin tưởng Atlas Link (Thailand)."
    ),

    "default": (
        "Chúng tôi đã nhận được tin nhắn.\n"
        "Vui lòng cho biết xét nghiệm bạn quan tâm.\n\n"
        "📲 Nhập 0 để xem menu chính.\n"
        "👨‍💼 Nhập 5 để liên hệ nhân viên."
    ),

    "back": "↩️ Nhập 0 để quay lại menu chính."
}

# ==========================================
# LANGUAGE DATABASE
# ==========================================

RESPONSES = {
    "th": TH,
    "lo": LO,
    "zh": ZH,
    "my": MY,
    "en": EN,
    "ko": KO,
    "vi": VI
}

# ==========================================
# INTENT DETECTION
# ==========================================

def detect_intent(text):

    value = unicodedata.normalize(
        "NFKC", str(text)
    ).lower().strip()

    try:
        if len(value) == 1:
            value = str(unicodedata.decimal(value))
    except (ValueError, TypeError):
        pass

    menu = {
        "0": "greeting",
        "1": "nipt",
        "2": "allergy",
        "3": "hpv",
        "4": "dna",
        "5": "staff"
    }

    if value in menu:
        return menu[value]

    keywords = {

        "staff": [
            "ติดต่อเจ้าหน้าที่",
            "ติดต่อพนักงาน",
            "แอดมิน",
            "เบอร์โทร",
            "whatsapp",
            "whatapp",
            "contact staff",
            "contact us",
            "phone number",
            "human agent",
            "ຕິດຕໍ່ພະນັກງານ",
            "ເບີໂທ",
            "联系工作人员",
            "人工客服",
            "联系电话",
            "联系方式",
            "ဝန်ထမ်း",
            "직원 상담",
            "상담원",
            "liên hệ nhân viên"
        ],

        "price": [
            "ราคา", "เท่าไร", "เท่าไหร่",
            "price", "cost", "how much",
            "ລາຄາ", "ເທົ່າໃດ",
            "价格", "多少钱", "费用", "價錢",
            "ဈေး", "စျေး", "ဘယ်လောက်",
            "가격", "얼마", "비용",
            "giá", "bao nhiêu", "bao nhieu"
        ],

        "dna": [
            "dna testing",
            "dna test",
            "paternity",
            "maternity test",
            "ตรวจพ่อ",
            "พิสูจน์สายเลือด",
            "ตรวจดีเอ็นเอ",
            "亲子鉴定",
            "親子鑑定",
            "ພິສູດສາຍເລືອດ",
            "친자 검사",
            "huyết thống"
        ],

        "nipt": [
            "nipt", "genome wide",
            "นิฟ", "นิพท์",
            "ดาวน์ซินโดรม",
            "down syndrome",
            "113",
            "无创", "無創",
            "唐氏",
            "다운증후군"
        ],

        "allergy": [
            "allergy", "allergen",
            "specific ige",
            "ภูมิแพ้",
            "107",
            "ພູມແພ້",
            "过敏", "過敏",
            "ဓာတ်မတည့်",
            "알레르기",
            "dị ứng", "dị nguyên"
        ],

        "hpv": [
            "hpv", "lbc",
            "pap smear",
            "cervical",
            "ปากมดลูก",
            "ປາກມົດລູກ",
            "宫颈", "宮頸",
            "သားအိမ်ခေါင်း",
            "자궁경부",
            "cổ tử cung"
        ],

        "thanks": [
            "ขอบคุณ",
            "ຂອບໃຈ",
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
            "hello",
            "good morning",
            "good evening"
        ]
    }

    for intent, words in keywords.items():
        if any(word in value for word in words):
            return intent

    if value in [
        "hi", "hey", "menu",
        "เมนู", "ເມນູ",
        "菜单", "메뉴",
        "dna"
    ]:
        if value == "dna":
            return "dna"
        return "greeting"

    if value in ["staff", "admin", "contact", "human"]:
        return "staff"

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

    responses = RESPONSES.get(
        language, RESPONSES["en"]
    )

    answer = responses.get(
        intent, responses["default"]
    )

    # WhatsApp number and link:
    # Only show in staff contact menu.

    if intent == "staff":
        answer += (
            "\n\n📱 WhatsApp: "
            + WHATSAPP_NUMBER
            + "\n🔗 "
            + WHATSAPP_LINK
        )

    if intent not in ["greeting", "default"]:
        answer += (
            "\n\n━━━━━━━━━━━━━━━━━━\n"
            + responses["back"]
        )

    answer = HEADER + "\n" + answer

    print(
        f"[CHATBOT] Language={language} Intent={intent}",
        flush=True
    )

    return answer


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/", methods=["GET"])
def home():

    return (
        "Arkemyst AI Python v4.0 is running! "
        "Atlas Link (Thailand) | "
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
# MESSAGE DEDUPLICATION
# ==========================================

processed_messages = OrderedDict()
processing_messages = set()
message_lock = Lock()

MAX_PROCESSED_MESSAGES = 20000


def claim_message(mid):

    if not mid:
        return True

    with message_lock:

        if (
            mid in processed_messages
            or mid in processing_messages
        ):
            return False

        processing_messages.add(mid)

        return True


def finish_message(mid, success):

    if not mid:
        return

    with message_lock:

        processing_messages.discard(mid)

        if success:

            processed_messages[mid] = True
            processed_messages.move_to_end(mid)

            while len(processed_messages) > MAX_PROCESSED_MESSAGES:
                processed_messages.popitem(last=False)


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
        r"sha256=[a-fA-F0-9]{64}",
        signature
    ):

        print("[403] SIGNATURE_FORMAT_INVALID", flush=True)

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

    failed = False

    for entry in data.get("entry", []):

        for event in entry.get("messaging", []):

            message = event.get("message", {})

            if message.get("is_echo"):
                continue

            sender = event.get("sender", {}).get("id")
            text = message.get("text")
            mid = message.get("mid")

            if not sender or not isinstance(text, str):
                continue

            if not text.strip():
                continue

            if not claim_message(mid):

                print("[WEBHOOK] DUPLICATE_SKIPPED", flush=True)

                continue

            success = False

            try:

                print(
                    "[MESSENGER] Message received",
                    flush=True
                )

                answer = reply(sender, text)

                # Optional logo on main menu only.

                if (
                    detect_intent(text) == "greeting"
                    and LOGO_URL.startswith("https://")
                ):
                    send_logo(sender)

                success = send_message(sender, answer)

                if not success:
                    failed = True

            except Exception as exc:

                print(
                    "[WEBHOOK] PROCESSING_ERROR:",
                    type(exc).__name__,
                    flush=True
                )

                failed = True

            finally:

                finish_message(mid, success)

    if failed:

        print("[WEBHOOK] REPLY_FAILED", flush=True)

        return "Send failed", 502

    print("[200] WEBHOOK_ACCEPTED", flush=True)

    return "EVENT_RECEIVED", 200


# ==========================================
# META SEND API
# ==========================================

def send_payload(sender, message):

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
                "message": message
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

        return True

    except requests.RequestException:

        print("[SEND API] REQUEST_FAILED", flush=True)

        return False


# ==========================================
# SEND TEXT MESSAGE
# ==========================================

def split_message(text, limit=1800):

    parts = []
    remaining = text

    while len(remaining) > limit:

        cut = remaining.rfind("\n", 0, limit)

        if cut <= 0:
            cut = limit

        parts.append(remaining[:cut].strip())
        remaining = remaining[cut:].lstrip()

    if remaining:
        parts.append(remaining)

    return parts


def send_message(sender, text):

    for part in split_message(text):

        if not send_payload(sender, {"text": part}):
            return False

    print(
        "[SEND API] REPLY_SENT_SUCCESSFULLY",
        flush=True
    )

    return True


# ==========================================
# SEND COMPANY LOGO
# ==========================================

def send_logo(sender):

    if not LOGO_URL.startswith("https://"):
        return False

    success = send_payload(

        sender,

        {
            "attachment": {
                "type": "image",
                "payload": {
                    "url": LOGO_URL,
                    "is_reusable": True
                }
            }
        }
    )

    if success:
        print("[LOGO] SENT_SUCCESSFULLY", flush=True)
    else:
        print("[LOGO] SEND_FAILED", flush=True)

    return success


# ==========================================
# RUN SERVER
# ==========================================

if __name__ == "__main__":
    
# ==========================================
# ARKEMYST AI - LEGAL PAGES
# ==========================================

def legal_page(title, content):

    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport"
              content="width=device-width, initial-scale=1">
        <title>{title} | Arkemyst AI</title>

        <style>
            body {{
                font-family: Arial, sans-serif;
                background: #f0f7fa;
                color: #243746;
                margin: 0;
                line-height: 1.7;
            }}

            header {{
                background: linear-gradient(
                    135deg, #075985, #059669
                );
                color: white;
                padding: 30px 20px;
                text-align: center;
            }}

            main {{
                max-width: 850px;
                margin: 25px auto;
                padding: 30px;
                background: white;
                border-radius: 12px;
            }}

            h2 {{
                color: #075985;
            }}

            a {{
                color: #087ea4;
            }}

            nav {{
                padding: 15px;
                text-align: center;
                background: #e0f2fe;
            }}

            footer {{
                text-align: center;
                padding: 25px;
                color: #64748b;
            }}
        </style>
    </head>

    <body>

        <header>
            <h1>🧬 Arkemyst AI</h1>
            <p>Atlas Link (Thailand)</p>
            <p>Medical Laboratory Information Service</p>
        </header>

        <nav>
            <a href="/privacy">Privacy Policy</a> |
            <a href="/terms">Terms of Service</a> |
            <a href="/data-deletion">Data Deletion</a>
        </nav>

        <main>
            <h1>{title}</h1>
            {content}
        </main>

        <footer>
            Arkemyst AI | Atlas Link (Thailand)<br>
            Contact: thaimediclink@gmail.com
        </footer>

    </body>
    </html>
    """


# ==========================================
# PRIVACY POLICY
# ==========================================

@app.route("/privacy", methods=["GET"])
def privacy_policy():

    content = """
    <p>Last updated: December 5, 2026</p>

    <h2>1. Introduction</h2>

    <p>
    Arkemyst AI provides automated information
    about medical laboratory services through
    Facebook Messenger.
    This policy explains how information is
    processed when users interact with our service.
    </p>

    <h2>2. Information We Process</h2>

    <ul>
        <li>Messenger user identifiers</li>
        <li>Messages submitted to the chatbot</li>
        <li>Language preferences</li>
        <li>Message identifiers used to prevent duplicate replies</li>
        <li>Technical and service-related information</li>
        <li>Contact information voluntarily provided by users</li>
    </ul>

    <h2>3. Purpose of Processing</h2>

    <p>Information is processed to:</p>

    <ul>
        <li>Respond to customer inquiries</li>
        <li>Provide laboratory service information</li>
        <li>Determine the appropriate response language</li>
        <li>Maintain service security and reliability</li>
        <li>Assist with customer support requests</li>
    </ul>

    <h2>4. Medical Information</h2>

    <p>
    Arkemyst AI is intended to provide general
    laboratory service information.
    Users should not submit medical records,
    laboratory reports, identification documents,
    genetic data, or other sensitive personal
    information through the chatbot.
    </p>

    <h2>5. Third-Party Services</h2>

    <p>
    The chatbot uses Meta Messenger and Render
    hosting services to receive, process and
    respond to messages.
    These providers may process information
    according to their respective privacy policies.
    Processing may involve servers outside
    the user's country.
    </p>

    <h2>6. Data Retention</h2>

    <p>
    The current chatbot uses temporary server
    memory for language preferences and
    duplicate-message prevention.
    This information may be cleared when
    the application restarts.
    </p>

    <p>
    Messenger conversations, customer support
    communications and hosting logs may be
    retained separately according to operational
    requirements and applicable legal obligations.
    </p>

    <h2>7. Data Security</h2>

    <p>
    The application uses HTTPS communication
    and webhook signature verification.
    No internet-based service can guarantee
    absolute security.
    </p>

    <h2>8. Your Privacy Rights</h2>

    <p>
    Subject to applicable law, users may request
    access, correction, deletion or restriction
    of their personal information, or object
    to certain processing activities.
    </p>

    <h2>9. Data Deletion</h2>

    <p>
    To request deletion of your information,
    please follow our
    <a href="/data-deletion">
    Data Deletion Instructions
    </a>.
    </p>

    <h2>10. Contact Us</h2>

    <p>
    For privacy inquiries, please contact:<br>
    Atlas Link (Thailand)<br>
    Arkemyst AI Support<br>
    Email:
    <a href="mailto:thaimediclink@gmail.com">
    thaimediclink@gmail.com
    </a>
    </p>
    """

    return legal_page("Privacy Policy", content)


# ==========================================
# TERMS OF SERVICE
# ==========================================

@app.route("/terms", methods=["GET"])
def terms_of_service():

    content = """
    <p>Last updated: December 5, 2026</p>

    <h2>1. Acceptance of Terms</h2>

    <p>
    These terms describe the conditions
    governing the use of Arkemyst AI.
    If you do not agree with these terms,
    please discontinue use of the service.
    </p>

    <h2>2. Description of Service</h2>

    <p>
    Arkemyst AI is an automated information
    assistant for medical laboratory services.
    </p>

    <p>Supported services include:</p>

    <ul>
        <li>NIPT Genome Wide</li>
        <li>Allergy 107</li>
        <li>HPV and Liquid-Based Cytology</li>
        <li>DNA Relationship Testing</li>
        <li>General laboratory service inquiries</li>
    </ul>

    <h2>3. Medical Disclaimer</h2>

    <p>
    Information provided by Arkemyst AI is
    intended for general educational and
    informational purposes only.
    </p>

    <p>
    It is not a medical diagnosis,
    treatment recommendation or substitute
    for professional medical advice.
    Users should consult qualified healthcare
    professionals regarding medical decisions.
    </p>

    <p>
    Screening tests are not equivalent to
    definitive diagnostic tests.
    </p>

    <h2>4. Emergency Situations</h2>

    <p>
    Arkemyst AI is not an emergency medical
    service. In a medical emergency, contact
    local emergency services or the nearest
    hospital immediately.
    </p>

    <h2>5. Prices and Service Availability</h2>

    <p>
    Test prices, packages, turnaround times,
    eligibility and availability may change.
    Please confirm current information with
    authorized staff before arranging testing.
    </p>

    <h2>6. User Responsibilities</h2>

    <p>
    Users should not submit unnecessary
    sensitive personal information, patient
    records or confidential laboratory results.
    The service must not be used for unlawful
    activities or abuse.
    </p>

    <h2>7. Service Limitations</h2>

    <p>
    Automated responses may be incomplete
    or inaccurate.
    Service availability may be affected by
    maintenance, hosting interruptions or
    third-party platform limitations.
    </p>

    <h2>8. Privacy</h2>

    <p>
    Information processing is described in our
    <a href="/privacy">Privacy Policy</a>.
    </p>

    <h2>9. Changes to These Terms</h2>

    <p>
    These terms may be updated to reflect
    changes to our services, technology
    or applicable legal requirements.
    </p>

    <h2>10. Contact Information</h2>

    <p>
    Atlas Link (Thailand)<br>
    Arkemyst AI Support<br>
    Email:
    <a href="mailto:thaimediclink@gmail.com">
    thaimediclink@gmail.com
    </a>
    </p>
    """

    return legal_page("Terms of Service", content)


# ==========================================
# USER DATA DELETION
# ==========================================

@app.route("/data-deletion", methods=["GET"])
def data_deletion():

    content = """
    <p>Last updated: December 5, 2026</p>

    <h2>Request Deletion of Your Data</h2>

    <p>
    Users may request deletion of personal
    information processed by Arkemyst AI.
    </p>

    <h2>How to Submit a Request</h2>

    <ol>
        <li>
            Send an email to
            <a href="mailto:thaimediclink@gmail.com">
            thaimediclink@gmail.com
            </a>.
        </li>

        <li>
            Use the subject:
            Arkemyst AI Data Deletion Request.
        </li>

        <li>
            Provide your Messenger display name
            and approximate date of interaction.
        </li>

        <li>
            Describe the information you wish
            to have deleted.
        </li>
    </ol>

    <h2>Request Verification</h2>

    <p>
    We may request additional information
    necessary to verify your identity.
    Please do not send passwords, medical
    records or unnecessary identity documents.
    </p>

    <h2>Deletion Process</h2>

    <p>
    After verifying the request, we will
    identify relevant information under our
    control and delete it where required
    by applicable law.
    </p>

    <p>
    Some information may need to be retained
    to comply with legal obligations.
    We will communicate the outcome of your
    request through the contact channel provided.
    </p>

    <h2>Facebook Messenger Data</h2>

    <p>
    Users may also manage or delete their
    Messenger conversations through Facebook.
    Information independently retained by Meta
    is subject to Meta's privacy policies
    and data management procedures.
    </p>

    <h2>Contact</h2>

    <p>
    Arkemyst AI Support<br>
    Atlas Link (Thailand)<br>
    Email:
    <a href="mailto:thaimediclink@gmail.com">
    thaimediclink@gmail.com
    </a>
    </p>
    """

    return legal_page(
        "User Data Deletion Instructions",
        content
    )


    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "10000"))
    )

