
# ==========================================
# ARKEMYST AI MESSENGER V4
# ATLAS LINK (THAILAND) / THAI MEDIC LINK
# Multilingual FAQ - TH / LAO / CN / MM / EN
# ==========================================

import os
import re
import hmac
import hashlib
import threading
import unicodedata
import time
import requests

from flask import Flask, request

app = Flask(__name__)

# ==========================================
# 1. ENVIRONMENT VARIABLES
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

WHATSAPP = os.getenv(
    "CONTACT_WHATSAPP", "+66846969990"
)

WHATSAPP_URL = (
    "https://wa.me/"
    + re.sub(r"\D", "", WHATSAPP)
)

user_states = {}
processed_messages = {}
state_lock = threading.RLock()

# ==========================================
# 2. SERVICE NAMES
# ==========================================

SERVICE_NAMES = [
    "🧬 NIPT Genome Wide",
    "🌿 Allergy 107",
    "🎗️ HPV & LBC",
    "🔬 DNA Testing",
    "👨‍💼 Contact Staff"
]

# ==========================================
# 3. MAIN MENU - FIVE LANGUAGES
# ==========================================

UI = {

    "th": {
        "welcome": "🤖 ยินดีต้อนรับสู่ Arkemyst AI",
        "intro": "ผู้ช่วยข้อมูลบริการตรวจทางห้องปฏิบัติการ 24/7",
        "select": "กรุณาเลือกบริการ 1-5",
        "question": "กรุณาเลือกคำถามที่สนใจ",
        "back": "0. กลับเมนูหลัก",
        "more": "9. กลับเมนูคำถาม",
        "contact": "พิมพ์ 0 แล้วเลือก 5 เพื่อติดต่อเจ้าหน้าที่",
        "invalid": "กรุณาเลือกหมายเลขตามเมนู",
        "staff": "กรุณาติดต่อเจ้าหน้าที่ผ่านช่องทางด้านล่าง",
        "messenger": "พิมพ์ข้อความที่ต้องการสอบถามกับเจ้าหน้าที่ในแชทนี้ได้ เจ้าหน้าที่จะตอบเมื่อพร้อมให้บริการ",
        "labels": [
            "คัดกรองความผิดปกติ 113 รายการ",
            "ตรวจสารก่อภูมิแพ้ 107 รายการ",
            "ตรวจคัดกรองมะเร็งปากมดลูก",
            "ตรวจความสัมพันธ์ทางสายเลือด",
            "ติดต่อเจ้าหน้าที่"
        ]
    },

    "lo": {
        "welcome": "🤖 ຍິນດີຕ້ອນຮັບສູ່ Arkemyst AI",
        "intro": "ຜູ້ຊ່ວຍໃຫ້ຂໍ້ມູນການກວດທາງຫ້ອງວິເຄາະ 24/7",
        "select": "ກະລຸນາເລືອກບໍລິການ 1-5",
        "question": "ກະລຸນາເລືອກຄຳຖາມ",
        "back": "0. ກັບຄືນເມນູຫຼັກ",
        "more": "9. ກັບຄືນເມນູຄຳຖາມ",
        "contact": "ພິມ 0 ແລ້ວເລືອກ 5 ເພື່ອຕິດຕໍ່ພະນັກງານ",
        "invalid": "ກະລຸນາເລືອກເລກຕາມເມນູ",
        "staff": "ກະລຸນາຕິດຕໍ່ພະນັກງານ",
        "messenger": "ສາມາດຝາກຂໍ້ຄວາມໄວ້ໃນແຊັດນີ້ ພະນັກງານຈະຕອບເມື່ອພ້ອມໃຫ້ບໍລິການ",
        "labels": [
            "ກວດຄັດກອງ 113 ລາຍການ",
            "ກວດສານກໍ່ພູມແພ້ 107 ລາຍການ",
            "ກວດຄັດກອງມະເຮັງປາກມົດລູກ",
            "ກວດພິສູດສາຍເລືອດ",
            "ຕິດຕໍ່ພະນັກງານ"
        ]
    },

    "zh": {
        "welcome": "🤖 欢迎使用 Arkemyst AI",
        "intro": "医学实验室检测信息助手 24/7",
        "select": "请选择检测项目 1-5",
        "question": "请选择您感兴趣的问题",
        "back": "0. 返回主菜单",
        "more": "9. 返回问题菜单",
        "contact": "输入0后选择5联系工作人员",
        "invalid": "请输入菜单中的数字",
        "staff": "请通过以下方式联系我们",
        "messenger": "您可以在此留言，工作人员将在方便时回复。",
        "labels": [
            "无创产前筛查113项异常",
            "107项过敏原检测",
            "宫颈癌筛查",
            "DNA亲缘关系鉴定",
            "联系工作人员"
        ]
    },

    "my": {
        "welcome": "🤖 Arkemyst AI မှ ကြိုဆိုပါတယ်။",
        "intro": "ဆေးဘက်ဆိုင်ရာ ဓာတ်ခွဲစစ်ဆေးမှု အချက်အလက် 24/7",
        "select": "ဝန်ဆောင်မှု 1-5 ကို ရွေးချယ်ပါ။",
        "question": "သိလိုသော မေးခွန်းကို ရွေးချယ်ပါ။",
        "back": "0. ပင်မမီနူးသို့ ပြန်သွားရန်",
        "more": "9. မေးခွန်းမီနူးသို့ ပြန်သွားရန်",
        "contact": "ဝန်ထမ်းနှင့် ဆက်သွယ်ရန် 0 ပြီးနောက် 5 ကို ရွေးပါ။",
        "invalid": "မီနူးထဲမှ နံပါတ်ကို ရွေးချယ်ပါ။",
        "staff": "အောက်ပါနည်းလမ်းဖြင့် ဝန်ထမ်းနှင့် ဆက်သွယ်ပါ။",
        "messenger": "ဤချတ်တွင် စာပို့ထားနိုင်ပါသည်။ ဝန်ထမ်းက အဆင်ပြေချိန်တွင် ပြန်ဖြေပါမည်။",
        "labels": [
            "သန္ဓေသား မူမမှန်မှု ၁၁၃ မျိုး စစ်ဆေးခြင်း",
            "ဓာတ်မတည့်မှု ၁၀၇ မျိုး စစ်ဆေးခြင်း",
            "သားအိမ်ခေါင်းကင်ဆာ စစ်ဆေးခြင်း",
            "DNA သွေးသားတော်စပ်မှု စစ်ဆေးခြင်း",
            "ဝန်ထမ်းနှင့် ဆက်သွယ်ရန်"
        ]
    },

    "en": {
        "welcome": "🤖 Welcome to Arkemyst AI",
        "intro": "Medical Laboratory Information Assistant 24/7",
        "select": "Please select a service 1-5",
        "question": "Please select your question",
        "back": "0. Main menu",
        "more": "9. Back to questions",
        "contact": "Type 0, then 5 to contact staff",
        "invalid": "Please select a number from the menu",
        "staff": "Please contact our team below",
        "messenger": "Leave your question in this chat. Our staff can respond when available.",
        "labels": [
            "Screening for 113 abnormalities",
            "107 allergen testing",
            "Cervical cancer screening",
            "DNA relationship testing",
            "Contact our team"
        ]
    }
}

# ==========================================
# 4. FAQ - THAI
# ==========================================

FAQ_TH = {

    "1": [

        (
            "ตรวจอะไรบ้าง?",
            "NIPT Genome Wide คัดกรองความผิดปกติ "
            "113 รายการ ตามขอบเขตแพ็กเกจ "
            "ครอบคลุมโครโมโซม 23 คู่ "
            "และ 90 กลุ่มอาการ"
        ),

        (
            "ตรวจได้ตั้งแต่อายุครรภ์เท่าไร?",
            "สามารถตรวจได้ตั้งแต่อายุครรภ์ "
            "10 สัปดาห์ขึ้นไป "
            "ควรยืนยันอายุครรภ์ด้วยอัลตราซาวด์"
        ),

        (
            "เตรียมตัวก่อนตรวจอย่างไร?",
            "โดยทั่วไปไม่ต้องงดน้ำหรืออาหาร "
            "ควรแจ้งประวัติการตั้งครรภ์แฝด IVF "
            "การใช้ไข่บริจาค และโรคประจำตัว "
            "ให้เจ้าหน้าที่ทราบก่อนตรวจ"
        ),

        (
            "รอผลกี่วัน?",
            "ระยะเวลารายงานผลประมาณ 7-10 วัน "
            "ขึ้นอยู่กับการรับตัวอย่าง "
            "และคุณภาพของตัวอย่าง"
        ),

        (
            "ผลตรวจมีความหมายอย่างไร?",
            "ผลความเสี่ยงต่ำไม่ได้ตัดความผิดปกติทั้งหมด "
            "ผลความเสี่ยงสูงควรปรึกษาแพทย์ "
            "เพื่อพิจารณาการตรวจวินิจฉัยยืนยัน "
            "NIPT ไม่ใช่การตรวจวินิจฉัย"
        )
    ],

    "2": [

        (
            "ตรวจอะไรบ้าง?",
            "ตรวจการไวต่อสารก่อภูมิแพ้ 107 รายการ "
            "ครอบคลุมกลุ่มอาหารและสิ่งแวดล้อม "
            "ตามรายการของชุดตรวจ"
        ),

        (
            "ใครควรตรวจ?",
            "ผู้ที่มีอาการสงสัยภูมิแพ้ เช่น "
            "ผื่นคัน ลมพิษ จาม น้ำมูก "
            "หรือมีอาการสัมพันธ์กับอาหาร "
            "ควรปรึกษาแพทย์เพื่อเลือกการตรวจ"
        ),

        (
            "ใช้ตัวอย่างอะไร?",
            "ใช้ตัวอย่างเลือด "
            "โดยเจ้าหน้าที่ทางการแพทย์เป็นผู้เก็บ"
        ),

        (
            "เตรียมตัวก่อนตรวจอย่างไร?",
            "โดยทั่วไปการตรวจ specific IgE "
            "จากเลือดไม่ต้องงดอาหาร "
            "และไม่จำเป็นต้องหยุดยาแก้แพ้ "
            "แต่ควรแจ้งยาที่ใช้อยู่กับเจ้าหน้าที่"
        ),

        (
            "แปลผลอย่างไร?",
            "ผลบวกแสดงถึงการไวต่อสารก่อภูมิแพ้ "
            "ไม่ได้หมายความว่าจะแพ้จริงทุกกรณี "
            "ควรแปลผลร่วมกับอาการและประวัติ "
            "ไม่ควรงดอาหารจากผลตรวจเพียงอย่างเดียว"
        )
    ],

    "3": [

        (
            "HPV คืออะไร?",
            "Human Papillomavirus หรือ HPV "
            "เป็นไวรัสที่บางสายพันธุ์มีความเสี่ยงสูง "
            "และสัมพันธ์กับมะเร็งปากมดลูก"
        ),

        (
            "LBC คืออะไร?",
            "Liquid-Based Cytology "
            "เป็นการตรวจเซลล์ปากมดลูก "
            "เพื่อค้นหาความผิดปกติของเซลล์"
        ),

        (
            "ตรวจร่วมกันมีประโยชน์อย่างไร?",
            "HPV ตรวจหาการติดเชื้อ "
            "ส่วน LBC ตรวจความผิดปกติของเซลล์ "
            "การเลือกตรวจร่วมกันขึ้นอยู่กับอายุ "
            "ประวัติ และแนวทางคัดกรอง"
        ),

        (
            "เตรียมตัวก่อนตรวจอย่างไร?",
            "ควรหลีกเลี่ยงการมีเพศสัมพันธ์ "
            "การสวนล้างช่องคลอด "
            "และการใช้ยาสอดประมาณ 48 ชั่วโมง "
            "หากเป็นไปได้ควรหลีกเลี่ยงช่วงมีประจำเดือน"
        ),

        (
            "ใครควรตรวจ?",
            "ผู้ที่มีปากมดลูกควรเข้ารับการคัดกรอง "
            "ตามช่วงอายุและแนวทางของประเทศ "
            "แม้เคยฉีดวัคซีน HPV แล้ว "
            "ก็ยังควรตรวจตามคำแนะนำ"
        )
    ],

    "4": [

        (
            "ตรวจอะไรได้บ้าง?",
            "ตรวจพิสูจน์ความสัมพันธ์ทางชีวภาพ "
            "เช่น บิดาและบุตร "
            "หรือความสัมพันธ์ทางเครือญาติ "
            "ตามประเภทบริการ"
        ),

        (
            "ใช้ตัวอย่างอะไร?",
            "อาจใช้เซลล์กระพุ้งแก้มหรือเลือด "
            "ขึ้นอยู่กับประเภทการตรวจ "
            "ควรสอบถามเจ้าหน้าที่ก่อนเก็บตัวอย่าง"
        ),

        (
            "ตรวจขณะตั้งครรภ์ได้ไหม?",
            "สามารถตรวจความสัมพันธ์บิดาและทารก "
            "ก่อนคลอดแบบไม่รุกล้ำได้ในบางบริการ "
            "โดยใช้เลือดมารดาและตัวอย่างผู้ที่อาจเป็นบิดา "
            "ต้องตรวจสอบอายุครรภ์และเงื่อนไขก่อนรับบริการ"
        ),

        (
            "ผลตรวจน่าเชื่อถือแค่ไหน?",
            "ความน่าเชื่อถือขึ้นอยู่กับวิธีตรวจ "
            "คุณภาพตัวอย่าง และการวิเคราะห์ทางสถิติ "
            "กรุณาสอบถามรายละเอียดของชุดตรวจที่เลือก"
        ),

        (
            "ใช้ผลทางกฎหมายได้ไหม?",
            "ต้องเลือกบริการที่มีการยืนยันตัวตน "
            "และควบคุมการเก็บส่งตัวอย่าง "
            "ตามข้อกำหนดทางกฎหมาย "
            "การตรวจเพื่อทราบข้อมูลส่วนบุคคล "
            "ไม่ใช่ผลสำหรับใช้ทางกฎหมายโดยอัตโนมัติ"
        )
    ]
}

# ==========================================
# 5. FAQ - LAO
# ==========================================

FAQ_LO = {

    "1": [

        (
            "ກວດຫຍັງແດ່?",
            "NIPT Genome Wide ກວດຄັດກອງ "
            "113 ລາຍການ ຕາມຂອບເຂດຊຸດກວດ "
            "ຄອບຄຸມໂຄໂມໂຊມ 23 ຄູ່ "
            "ແລະ 90 ກຸ່ມອາການ"
        ),

        (
            "ອາຍຸຄັນເທົ່າໃດຈຶ່ງກວດໄດ້?",
            "ກວດໄດ້ຕັ້ງແຕ່ອາຍຸຄັນ "
            "10 ອາທິດຂຶ້ນໄປ "
            "ຄວນຢືນຢັນອາຍຸຄັນດ້ວຍອັນຕຣາຊາວ"
        ),

        (
            "ກະກຽມຕົວກ່ອນກວດແນວໃດ?",
            "ໂດຍທົ່ວໄປບໍ່ຕ້ອງອົດອາຫານ "
            "ຄວນແຈ້ງປະຫວັດການຖືພາແຝດ "
            "IVF ການໃຊ້ໄຂ່ບໍລິຈາກ "
            "ແລະພະຍາດປະຈຳຕົວ"
        ),

        (
            "ລໍຖ້າຜົນຈັກມື້?",
            "ປະມານ 7-10 ມື້ "
            "ຂຶ້ນກັບການຮັບຕົວຢ່າງ "
            "ແລະຄຸນນະພາບຕົວຢ່າງ"
        ),

        (
            "ຜົນກວດມີຄວາມໝາຍແນວໃດ?",
            "ຜົນຄວາມສ່ຽງຕ່ຳ "
            "ບໍ່ສາມາດຕັດຄວາມຜິດປົກກະຕິທັງໝົດ "
            "ຖ້າຄວາມສ່ຽງສູງ ຄວນປຶກສາແພດ "
            "ເພື່ອກວດຢືນຢັນ"
        )
    ],

    "2": [

        (
            "ກວດຫຍັງແດ່?",
            "ກວດການໄວຕໍ່ສານກໍ່ພູມແພ້ "
            "107 ລາຍການ "
            "ກຸ່ມອາຫານ ແລະສິ່ງແວດລ້ອມ"
        ),

        (
            "ໃຜຄວນກວດ?",
            "ຜູ້ທີ່ມີອາການສົງໄສພູມແພ້ "
            "ເຊັ່ນ ຜື່ນຄັນ ຈາມ ນ້ຳມູກໄຫຼ "
            "ຫຼືອາການທີ່ກ່ຽວຂ້ອງກັບອາຫານ"
        ),

        (
            "ໃຊ້ຕົວຢ່າງຫຍັງ?",
            "ໃຊ້ຕົວຢ່າງເລືອດ "
            "ເກັບໂດຍບຸກຄະລາກອນການແພດ"
        ),

        (
            "ກະກຽມຕົວແນວໃດ?",
            "ການກວດ specific IgE ຈາກເລືອດ "
            "ໂດຍທົ່ວໄປບໍ່ຕ້ອງອົດອາຫານ "
            "ຫຼືຢຸດຢາແກ້ແພ້ "
            "ຄວນແຈ້ງຢາທີ່ໃຊ້ຢູ່"
        ),

        (
            "ແປຜົນແນວໃດ?",
            "ຜົນບວກສະແດງເຖິງການໄວຕໍ່ສານ "
            "ບໍ່ໄດ້ໝາຍຄວາມວ່າແພ້ແທ້ທຸກກໍລະນີ "
            "ຄວນແປຜົນຮ່ວມກັບອາການ "
            "ແລະປະຫວັດຄົນເຈັບ"
        )
    ],

    "3": [

        (
            "HPV ແມ່ນຫຍັງ?",
            "HPV ແມ່ນເຊື້ອໄວຣັສ "
            "ບາງສາຍພັນມີຄວາມສ່ຽງສູງ "
            "ກ່ຽວຂ້ອງກັບມະເຮັງປາກມົດລູກ"
        ),

        (
            "LBC ແມ່ນຫຍັງ?",
            "ເປັນການກວດເຊວປາກມົດລູກ "
            "ເພື່ອຊອກຫາເຊວທີ່ຜິດປົກກະຕິ"
        ),

        (
            "ກວດຮ່ວມກັນດີແນວໃດ?",
            "HPV ກວດຫາເຊື້ອ "
            "LBC ກວດຄວາມຜິດປົກກະຕິຂອງເຊວ "
            "ຄວນເລືອກວິທີກວດຕາມອາຍຸ "
            "ແລະຄຳແນະນຳຂອງແພດ"
        ),

        (
            "ກະກຽມຕົວກ່ອນກວດແນວໃດ?",
            "ຄວນຫຼີກລ່ຽງການຮ່ວມເພດ "
            "ການລ້າງຊ່ອງຄອດ "
            "ແລະຢາສອດ 48 ຊົ່ວໂມງ "
            "ຖ້າເປັນໄປໄດ້ຄວນຫຼີກຊ່ວງມີປະຈຳເດືອນ"
        ),

        (
            "ໃຜຄວນກວດ?",
            "ຄວນກວດຄັດກອງຕາມເກນອາຍຸ "
            "ແລະຄຳແນະນຳຂອງແພດ "
            "ເຖິງຈະເຄີຍສັກວັກຊີນ HPV ແລ້ວ "
            "ກໍຍັງຄວນກວດຕາມກຳນົດ"
        )
    ],

    "4": [

        (
            "ກວດຫຍັງໄດ້ແດ່?",
            "ກວດພິສູດສາຍເລືອດ "
            "ລະຫວ່າງພໍ່ ແລະລູກ "
            "ຫຼືຄວາມສຳພັນທາງເຄືອຍາດ"
        ),

        (
            "ໃຊ້ຕົວຢ່າງຫຍັງ?",
            "ອາດໃຊ້ເຊວຈາກກະພຸ້ງແກ້ມ "
            "ຫຼືເລືອດ ຕາມປະເພດການກວດ"
        ),

        (
            "ກວດຕອນຖືພາໄດ້ບໍ?",
            "ບາງບໍລິການສາມາດກວດພິສູດພໍ່ "
            "ແລະລູກກ່ອນເກີດໄດ້ "
            "ໂດຍໃຊ້ເລືອດແມ່ "
            "ແລະຕົວຢ່າງຂອງຜູ້ທີ່ອາດເປັນພໍ່ "
            "ຄວນສອບຖາມເງື່ອນໄຂກ່ອນ"
        ),

        (
            "ຜົນກວດໜ້າເຊື່ອຖືປານໃດ?",
            "ຂຶ້ນກັບວິທີກວດ "
            "ຄຸນນະພາບຕົວຢ່າງ "
            "ແລະການວິເຄາະທາງສະຖິຕິ"
        ),

        (
            "ໃຊ້ຜົນທາງກົດໝາຍໄດ້ບໍ?",
            "ຕ້ອງເລືອກການກວດທີ່ມີ "
            "ການຢືນຢັນຕົວຕົນ "
            "ແລະຄວບຄຸມການເກັບຕົວຢ່າງ "
            "ຕາມຂໍ້ກຳນົດທາງກົດໝາຍ"
        )
    ]
}

# ==========================================
# 6. FAQ - CHINESE
# ==========================================

FAQ_ZH = {

    "1": [
        (
            "可以筛查哪些异常？",
            "NIPT Genome Wide 根据套餐范围筛查113项异常，"
            "覆盖23对染色体及90种综合征。"
        ),
        (
            "怀孕多少周可以检测？",
            "怀孕满10周即可检测，建议通过超声确认孕周。"
        ),
        (
            "检测前需要准备什么？",
            "通常无需空腹。请告知医务人员双胎妊娠、"
            "试管婴儿、供卵及基础疾病等情况。"
        ),
        (
            "多久可以收到报告？",
            "通常约7-10天，具体取决于样本接收及质量。"
        ),
        (
            "如何理解检测结果？",
            "低风险不能排除所有异常。高风险结果应咨询医生，"
            "考虑进一步诊断。NIPT属于筛查而非确诊。"
        )
    ],

    "2": [
        (
            "检测哪些过敏原？",
            "检测107项过敏原致敏情况，"
            "包括食物及环境过敏原，具体以检测清单为准。"
        ),
        (
            "哪些人适合检测？",
            "有皮疹、瘙痒、打喷嚏、流鼻涕或疑似食物过敏症状者，"
            "可咨询医生是否适合检测。"
        ),
        (
            "需要什么样本？",
            "由医务人员采集血液样本。"
        ),
        (
            "检测前需要准备什么？",
            "血液特异性IgE检测通常无需空腹或停用抗组胺药，"
            "但请告知医务人员目前使用的药物。"
        ),
        (
            "如何解读结果？",
            "阳性提示致敏，并不一定代表临床过敏。"
            "应结合症状和病史判断，不宜仅凭结果限制饮食。"
        )
    ],

    "3": [
        (
            "什么是HPV？",
            "HPV是人乳头瘤病毒，部分高危型HPV与宫颈癌有关。"
        ),
        (
            "什么是LBC？",
            "LBC是液基细胞学检查，用于发现宫颈细胞异常。"
        ),
        (
            "联合检测有什么作用？",
            "HPV检测病毒感染，LBC检查细胞异常。"
            "是否联合检测取决于年龄、病史及筛查指南。"
        ),
        (
            "检测前需要准备什么？",
            "建议检查前48小时避免性生活、阴道冲洗和阴道用药，"
            "尽可能避开月经期。"
        ),
        (
            "哪些人需要筛查？",
            "应根据年龄及当地筛查指南进行检查。"
            "即使已接种HPV疫苗，仍需按建议筛查。"
        )
    ],

    "4": [
        (
            "可以检测哪些亲缘关系？",
            "可根据服务类型检测父子关系及其他生物学亲缘关系。"
        ),
        (
            "需要什么样本？",
            "根据检测类型，可使用口腔拭子或血液样本。"
        ),
        (
            "怀孕期间可以检测吗？",
            "部分服务可进行无创产前亲子鉴定，"
            "使用孕妇血液及疑似生父样本。"
            "请先确认孕周和检测条件。"
        ),
        (
            "检测结果有多可靠？",
            "可靠性取决于检测方法、样本质量及统计分析。"
            "请咨询所选检测项目的具体性能。"
        ),
        (
            "报告可以用于法律用途吗？",
            "法律用途需要符合身份核验、样本监管及相关法规。"
            "个人知情检测报告不一定具有法律效力。"
        )
    ]
}

# ==========================================
# 7. FAQ - MYANMAR
# ==========================================

FAQ_MY = {

    "1": [
        (
            "ဘာတွေ စစ်ဆေးနိုင်ပါသလဲ။",
            "NIPT Genome Wide သည် သတ်မှတ်ထားသော "
            "စစ်ဆေးမှုအတိုင်း မူမမှန်မှု ၁၁၃ မျိုး၊ "
            "ခရိုမိုဆုန်း ၂၃ စုံနှင့် "
            "ရောဂါလက္ခဏာစု ၉၀ မျိုးကို စစ်ဆေးပါသည်။"
        ),
        (
            "ကိုယ်ဝန် ဘယ်နှပတ်မှာ စစ်နိုင်ပါသလဲ။",
            "ကိုယ်ဝန် ၁၀ ပတ်မှ စစ်ဆေးနိုင်ပါသည်။ "
            "ကိုယ်ဝန်သက်တမ်းကို အာထရာဆောင်းဖြင့် အတည်ပြုပါ။"
        ),
        (
            "မစစ်ဆေးမီ ဘာပြင်ဆင်ရမလဲ။",
            "ပုံမှန်အားဖြင့် အစာရှောင်ရန် မလိုပါ။ "
            "အမွှာကိုယ်ဝန်၊ IVF၊ မျိုးဥလှူဒါန်းမှုနှင့် "
            "နာတာရှည်ရောဂါများကို အသိပေးပါ။"
        ),
        (
            "အဖြေ ဘယ်နှရက်ကြာပါသလဲ။",
            "ပုံမှန်အားဖြင့် ၇-၁၀ ရက်ခန့် ကြာပါသည်။ "
            "နမူနာလက်ခံမှုနှင့် အရည်အသွေးပေါ် မူတည်ပါသည်။"
        ),
        (
            "ရလဒ်ကို ဘယ်လိုနားလည်ရမလဲ။",
            "အန္တရာယ်နည်းသောရလဒ်သည် မူမမှန်မှုအားလုံးကို "
            "မပယ်ဖျက်နိုင်ပါ။ အန္တရာယ်မြင့်ပါက "
            "ဆရာဝန်နှင့် တိုင်ပင်၍ အတည်ပြုစစ်ဆေးပါ။"
        )
    ],

    "2": [
        (
            "ဘာတွေ စစ်ဆေးပါသလဲ။",
            "အစားအစာနှင့် ပတ်ဝန်းကျင်ဆိုင်ရာ "
            "ဓာတ်မတည့်မှုဖြစ်စေသော အရာ ၁၀၇ မျိုးကို "
            "စစ်ဆေးပါသည်။"
        ),
        (
            "ဘယ်သူတွေ စစ်ဆေးသင့်ပါသလဲ။",
            "ယားယံခြင်း၊ အဖုထခြင်း၊ နှာချေခြင်း၊ "
            "နှာရည်ယိုခြင်းနှင့် အစားအစာဓာတ်မတည့်မှု "
            "သံသယရှိသူများ ဆရာဝန်နှင့် တိုင်ပင်နိုင်ပါသည်။"
        ),
        (
            "ဘယ်နမူနာကို အသုံးပြုပါသလဲ။",
            "ဆေးဘက်ဆိုင်ရာ ဝန်ထမ်းမှ "
            "သွေးနမူနာကို ရယူပါသည်။"
        ),
        (
            "မစစ်မီ ဘာပြင်ဆင်ရမလဲ။",
            "သွေးမှ specific IgE စစ်ဆေးမှုအတွက် "
            "ပုံမှန်အားဖြင့် အစာရှောင်ရန်နှင့် "
            "ဓာတ်မတည့်ဆေး ရပ်ရန် မလိုပါ။ "
            "သောက်နေသောဆေးများကို အသိပေးပါ။"
        ),
        (
            "ရလဒ်ကို ဘယ်လိုဖတ်ရမလဲ။",
            "အပေါင်းရလဒ်သည် ဓာတ်မတည့်နိုင်မှုကို "
            "ပြသသော်လည်း လက်တွေ့ဓာတ်မတည့်မှုကို "
            "အမြဲအတည်မပြုပါ။ ရောဂါလက္ခဏာနှင့် "
            "ဆေးမှတ်တမ်းကို တွဲဖက်သုံးသပ်ပါ။"
        )
    ],

    "3": [
        (
            "HPV ဆိုတာ ဘာလဲ။",
            "HPV သည် ဗိုင်းရပ်စ်တစ်မျိုးဖြစ်ပြီး "
            "အန္တရာယ်မြင့်မျိုးကွဲများသည် "
            "သားအိမ်ခေါင်းကင်ဆာနှင့် ဆက်စပ်ပါသည်။"
        ),
        (
            "LBC ဆိုတာ ဘာလဲ။",
            "သားအိမ်ခေါင်းဆဲလ်များ၏ မူမမှန်မှုကို "
            "ရှာဖွေသော စစ်ဆေးမှုဖြစ်ပါသည်။"
        ),
        (
            "တွဲဖက်စစ်ဆေးခြင်း၏ အကျိုးကျေးဇူးက ဘာလဲ။",
            "HPV သည် ဗိုင်းရပ်စ်ကို စစ်ဆေးပြီး "
            "LBC သည် ဆဲလ်မူမမှန်မှုကို စစ်ဆေးပါသည်။ "
            "အသက်နှင့် ဆရာဝန်၏ အကြံပြုချက်အရ ရွေးချယ်ပါ။"
        ),
        (
            "မစစ်မီ ဘာပြင်ဆင်ရမလဲ။",
            "စစ်ဆေးမှုမတိုင်မီ ၄၈ နာရီအတွင်း "
            "လိင်ဆက်ဆံခြင်း၊ မိန်းမကိုယ်ဆေးကြောခြင်းနှင့် "
            "ထည့်ဆေးအသုံးပြုခြင်းကို ရှောင်ပါ။ "
            "ဖြစ်နိုင်လျှင် ရာသီလာချိန်ကို ရှောင်ပါ။"
        ),
        (
            "ဘယ်သူတွေ စစ်ဆေးသင့်ပါသလဲ။",
            "အသက်အရွယ်နှင့် ဒေသဆိုင်ရာ လမ်းညွှန်ချက်အရ "
            "စစ်ဆေးသင့်ပါသည်။ HPV ကာကွယ်ဆေး "
            "ထိုးထားသူများလည်း စစ်ဆေးရန် လိုအပ်ပါသည်။"
        )
    ],

    "4": [
        (
            "ဘာတွေ စစ်ဆေးနိုင်ပါသလဲ။",
            "ဖခင်နှင့် ကလေးအကြား DNA တော်စပ်မှုနှင့် "
            "အခြားသွေးသားတော်စပ်မှုများကို "
            "ဝန်ဆောင်မှုအမျိုးအစားအလိုက် စစ်ဆေးနိုင်ပါသည်။"
        ),
        (
            "ဘယ်နမူနာကို အသုံးပြုပါသလဲ။",
            "စစ်ဆေးမှုအမျိုးအစားအလိုက် "
            "ပါးစပ်အတွင်းမှ ဆဲလ် သို့မဟုတ် "
            "သွေးနမူနာကို အသုံးပြုနိုင်ပါသည်။"
        ),
        (
            "ကိုယ်ဝန်ဆောင်ချိန်မှာ စစ်နိုင်ပါသလား။",
            "အချို့ဝန်ဆောင်မှုများတွင် မိခင်၏သွေးနှင့် "
            "ဖခင်ဖြစ်နိုင်သူ၏ နမူနာကို အသုံးပြု၍ "
            "မမွေးဖွားမီ ဖခင်တော်စပ်မှုကို စစ်ဆေးနိုင်ပါသည်။ "
            "သတ်မှတ်ချက်များကို ကြိုတင်မေးမြန်းပါ။"
        ),
        (
            "ရလဒ်က ဘယ်လောက် ယုံကြည်ရပါသလဲ။",
            "စစ်ဆေးမှုနည်းလမ်း၊ နမူနာအရည်အသွေးနှင့် "
            "စာရင်းအင်းဆိုင်ရာ သုံးသပ်မှုအပေါ် မူတည်ပါသည်။"
        ),
        (
            "ဥပဒေရေးရာအတွက် အသုံးပြုနိုင်ပါသလား။",
            "ဥပဒေရေးရာ အသုံးပြုမှုအတွက် "
            "ကိုယ်ရေးအထောက်အထား အတည်ပြုခြင်းနှင့် "
            "နမူနာထိန်းချုပ်မှုဆိုင်ရာ သတ်မှတ်ချက်များ "
            "ပြည့်မီရန် လိုအပ်ပါသည်။"
        )
    ]
}

# ==========================================
# 8. FAQ - ENGLISH
# ==========================================

FAQ_EN = {

    "1": [
        (
            "What does the test screen for?",
            "NIPT Genome Wide screens for 113 abnormalities "
            "according to the package scope, covering "
            "23 chromosome pairs and 90 syndromes."
        ),
        (
            "When can I take the test?",
            "From 10 weeks of pregnancy. "
            "Gestational age should be confirmed by ultrasound."
        ),
        (
            "How should I prepare?",
            "Fasting is generally not required. "
            "Inform staff about twins, IVF, donor eggs "
            "and underlying medical conditions."
        ),
        (
            "How long do results take?",
            "Approximately 7-10 days, depending on "
            "sample receipt and sample quality."
        ),
        (
            "What do the results mean?",
            "Low risk does not exclude all abnormalities. "
            "High-risk results require medical consultation "
            "and consideration of confirmatory testing. "
            "NIPT is screening, not diagnosis."
        )
    ],

    "2": [
        (
            "What does the test measure?",
            "Sensitization to 107 allergens, including food "
            "and environmental allergens, according to the panel."
        ),
        (
            "Who should consider testing?",
            "People with suspected allergy symptoms such as "
            "itching, hives, sneezing or food-related symptoms "
            "may consult a doctor."
        ),
        (
            "What sample is required?",
            "A blood sample collected by medical personnel."
        ),
        (
            "How should I prepare?",
            "Blood specific IgE testing generally does not "
            "require fasting or stopping antihistamines. "
            "Inform staff about your medications."
        ),
        (
            "How are results interpreted?",
            "A positive result indicates sensitization, "
            "not necessarily clinical allergy. "
            "Interpret results with symptoms and clinical history."
        )
    ],

    "3": [
        (
            "What is HPV?",
            "Human papillomavirus. Certain high-risk HPV types "
            "are associated with cervical cancer."
        ),
        (
            "What is LBC?",
            "Liquid-based cytology examines cervical cells "
            "for abnormalities."
        ),
        (
            "Why combine HPV and LBC?",
            "HPV detects infection and LBC evaluates cells. "
            "Combined testing depends on age, clinical history "
            "and applicable screening guidelines."
        ),
        (
            "How should I prepare?",
            "Avoid intercourse, vaginal douching and vaginal "
            "medications for approximately 48 hours. "
            "Avoid menstruation when possible."
        ),
        (
            "Who should be screened?",
            "People with a cervix should follow applicable "
            "age-based screening guidelines, even after "
            "HPV vaccination."
        )
    ],

    "4": [
        (
            "What relationships can be tested?",
            "Paternity and other biological relationships, "
            "depending on the selected service."
        ),
        (
            "What samples are required?",
            "Buccal swabs or blood samples may be used, "
            "depending on the test."
        ),
        (
            "Can testing be done during pregnancy?",
            "Some services offer non-invasive prenatal "
            "paternity testing using maternal blood and "
            "a sample from the alleged father. "
            "Confirm eligibility and gestational age with staff."
        ),
        (
            "How reliable are the results?",
            "Reliability depends on the testing method, "
            "sample quality and statistical analysis."
        ),
        (
            "Can results be used legally?",
            "Legal testing requires appropriate identity "
            "verification, chain of custody and compliance "
            "with applicable legal requirements. "
            "Personal-information tests are not automatically "
            "valid for legal purposes."
        )
    ]
}

FAQ = {
    "th": FAQ_TH,
    "lo": FAQ_LO,
    "zh": FAQ_ZH,
    "my": FAQ_MY,
    "en": FAQ_EN
}

# ==========================================
# 9. CONTACT MENU
# ==========================================

CONTACT_QUESTIONS = {
    "th": [
        "ติดต่อผ่าน WhatsApp",
        "ติดต่อผ่าน Messenger"
    ],
    "lo": [
        "ຕິດຕໍ່ຜ່ານ WhatsApp",
        "ຕິດຕໍ່ຜ່ານ Messenger"
    ],
    "zh": [
        "通过 WhatsApp 联系",
        "通过 Messenger 联系"
    ],
    "my": [
        "WhatsApp ဖြင့် ဆက်သွယ်ရန်",
        "Messenger ဖြင့် ဆက်သွယ်ရန်"
    ],
    "en": [
        "Contact via WhatsApp",
        "Contact via Messenger"
    ]
}

# ==========================================
# 10. LANGUAGE DETECTION
# ==========================================

LANGUAGE_COMMANDS = {
    "ไทย": "th",
    "thai": "th",
    "th": "th",
    "ລາວ": "lo",
    "lao": "lo",
    "lo": "lo",
    "中文": "zh",
    "chinese": "zh",
    "zh": "zh",
    "မြန်မာ": "my",
    "myanmar": "my",
    "burmese": "my",
    "my": "my",
    "english": "en",
    "en": "en"
}

MENU_COMMANDS = {
    "0", "menu", "start", "main menu",
    "เมนู", "เมนูหลัก",
    "ເມນູ", "ເມນູຫຼັກ",
    "菜单", "主菜单",
    "မီနူး"
}

SERVICE_KEYWORDS = {
    "1": [
        "nipt", "genome wide", "genome-wide",
        "无创产前"
    ],
    "2": [
        "allergy", "ภูมิแพ้",
        "ພູມແພ້", "过敏", "ဓာတ်မတည့်"
    ],
    "3": [
        "hpv", "lbc", "ปากมดลูก",
        "ປາກມົດລູກ", "宫颈",
        "သားအိမ်ခေါင်း"
    ],
    "4": [
        "dna", "paternity", "สายเลือด",
        "ສາຍເລືອດ", "亲子", "亲缘",
        "သွေးသား"
    ],
    "5": [
        "contact", "staff", "human",
        "เจ้าหน้าที่", "พนักงาน",
        "ພະນັກງານ", "人工客服",
        "工作人员", "ဝန်ထမ်း"
    ]
}


def normalize_text(text):

    text = unicodedata.normalize("NFKC", text)

    result = []

    for char in text:

        if char.isdecimal():
            result.append(
                str(unicodedata.decimal(char))
            )

        elif char not in "\uFE0F\u20E3":
            result.append(char)

    return "".join(result).strip().lower()


def detect_language(text, previous="th"):

    clean = normalize_text(text)

    if clean in LANGUAGE_COMMANDS:
        return LANGUAGE_COMMANDS[clean]

    if clean.isdigit():
        return previous

    if clean in {
        "menu", "start", "nipt",
        "dna", "hpv", "lbc",
        "allergy", "contact",
        "staff", "whatsapp",
        "messenger", "genome wide",
        "allergy 107", "hpv & lbc",
        "dna testing"
    }:
        return previous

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

    if re.search(r"[a-zA-Z]", text):
        return "en"

    return previous

# ==========================================
# 11. BUILD MAIN MENU
# ==========================================


def main_menu(lang):

    ui = UI[lang]

    lines = [
        ui["welcome"],
        ui["intro"],
        "",
        ui["select"],
        ""
    ]

    for index, name in enumerate(SERVICE_NAMES):

        lines.append(
            f"{index + 1}. {name}"
        )

        lines.append(
            ui["labels"][index]
        )

        lines.append("")

    lines.append(
        "🌐 ไทย | ລາວ | 中文 | မြန်မာ | English"
    )

    return "\n".join(lines)

# ==========================================
# 12. BUILD SUBMENU
# ==========================================


def submenu(lang, service):

    ui = UI[lang]

    lines = [
        SERVICE_NAMES[int(service) - 1],
        ui["labels"][int(service) - 1],
        "",
        ui["question"],
        ""
    ]

    if service == "5":

        questions = CONTACT_QUESTIONS[lang]

    else:

        questions = [
            item[0]
            for item in FAQ[lang][service]
        ]

    for index, question in enumerate(questions):

        lines.append(
            f"{index + 1}. {question}"
        )

    lines.append("")
    lines.append(ui["back"])

    return "\n".join(lines)

# ==========================================
# 13. FAQ ANSWER
# ==========================================


def faq_answer(lang, service, number):

    ui = UI[lang]

    index = int(number) - 1

    question, answer = FAQ[lang][service][index]

    return (
        SERVICE_NAMES[int(service) - 1]
        + "\n\n"
        + question
        + "\n\n"
        + answer
        + "\n\n"
        + ui["more"]
        + "\n"
        + ui["back"]
        + "\n"
        + ui["contact"]
    )

# ==========================================
# 14. CONTACT ANSWER
# ==========================================


def contact_answer(lang, number):

    ui = UI[lang]

    if number == "1":

        return (
            "👨‍💼 Atlas Link (Thailand)\n"
            "Thai Medic Link\n\n"
            + ui["staff"]
            + "\n\n"
            + "WhatsApp: "
            + WHATSAPP
            + "\n"
            + WHATSAPP_URL
            + "\n\n"
            + ui["more"]
            + "\n"
            + ui["back"]
        )

    return (
        "👨‍💼 Messenger\n\n"
        + ui["messenger"]
        + "\n\n"
        + ui["back"]
    )

# ==========================================
# 15. REPLY ENGINE
# ==========================================


def reply(text, sender_id):

    clean = normalize_text(text)

    with state_lock:

        state = user_states.setdefault(
            sender_id,
            {
                "lang": "th",
                "service": None,
                "human": False,
                "updated": time.time()
            }
        )

        state["updated"] = time.time()

        lang = detect_language(
            text, state["lang"]
        )

        state["lang"] = lang

        # Change language

        if clean in LANGUAGE_COMMANDS:

            state["service"] = None
            state["human"] = False

            return main_menu(lang)

        # Return to main menu

        if clean in MENU_COMMANDS:

            state["service"] = None
            state["human"] = False

            return main_menu(lang)

        # Pause bot during human contact

        if state["human"]:
            return None

        service = state["service"]

        # Return to FAQ menu

        if clean == "9":

            if service:

                return submenu(lang, service)

            return main_menu(lang)

        # Main menu selection

        if service is None:

            if clean in {"1", "2", "3", "4", "5"}:

                state["service"] = clean

                return submenu(lang, clean)

        # Submenu selection

        else:

            if service == "5":

                if clean in {"1", "2"}:

                    if clean == "2":
                        state["human"] = True

                    return contact_answer(
                        lang, clean
                    )

            elif clean in {"1", "2", "3", "4", "5"}:

                return faq_answer(
                    lang, service, clean
                )

        # Direct service keywords

        for number, words in SERVICE_KEYWORDS.items():

            if any(word in clean for word in words):

                state["service"] = number

                return submenu(lang, number)

        # Unrecognized text inside submenu

        if service:

            return (
                UI[lang]["invalid"]
                + "\n\n"
                + submenu(lang, service)
            )

        # Default welcome menu

        return main_menu(lang)

# ==========================================
# 16. SEND MESSENGER MESSAGE
# ==========================================


def send_message(sender_id, message):

    if not message:
        return

    if not PAGE_ACCESS_TOKEN:

        print(
            "[ERROR] PAGE_ACCESS_TOKEN missing",
            flush=True
        )

        return

    url = (
        "https://graph.facebook.com/"
        + GRAPH_API_VERSION
        + "/me/messages"
    )

    headers = {
        "Authorization":
            f"Bearer {PAGE_ACCESS_TOKEN}"
    }

    payload = {
        "recipient": {
            "id": sender_id
        },
        "messaging_type": "RESPONSE",
        "message": {
            "text": message
        }
    }

    try:

        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=8
        )

        print(
            "[SEND] Status:",
            response.status_code,
            flush=True
        )

        if not response.ok:

            try:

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

            except ValueError:

                print(
                    "[SEND ERROR] Invalid response",
                    flush=True
                )

    except requests.RequestException as error:

        print(
            "[SEND ERROR]",
            type(error).__name__,
            flush=True
        )

# ==========================================
# 17. TEMPORARY DUPLICATE PROTECTION
# ==========================================


def is_duplicate(message_id):

    if not message_id:
        return False

    now = time.time()

    with state_lock:

        expired = [
            key
            for key, value in processed_messages.items()
            if now - value > 86400
        ]

        for key in expired:

            processed_messages.pop(key, None)

        if message_id in processed_messages:

            return True

        processed_messages[message_id] = now

        return False


def cleanup_states():

    now = time.time()

    with state_lock:

        expired = [
            key
            for key, value in user_states.items()
            if now - value["updated"] > 86400
        ]

        for key in expired:

            user_states.pop(key, None)

# ==========================================
# 18. HOME PAGE
# ==========================================


@app.route("/", methods=["GET"])
def home():

    return (
        "Arkemyst AI Python v4 "
        "Multilingual FAQ is running!",
        200
    )

# ==========================================
# 19. WEBHOOK VERIFICATION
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
# 20. WEBHOOK SIGNATURE VERIFICATION
# ==========================================


def verify_signature(raw_body, signature):

    if not APP_SECRET:

        print(
            "[403] APP_SECRET missing",
            flush=True
        )

        return False

    if not re.fullmatch(
        r"sha256=[a-fA-F0-9]{64}",
        signature
    ):

        print(
            "[403] INVALID_SIGNATURE",
            flush=True
        )

        return False

    expected = hmac.new(
        APP_SECRET.encode("utf-8"),
        raw_body,
        hashlib.sha256
    ).digest()

    actual = bytes.fromhex(signature[7:])

    if not hmac.compare_digest(actual, expected):

        print(
            "[403] SIGNATURE_MISMATCH",
            flush=True
        )

        return False

    return True

# ==========================================
# 21. RECEIVE WEBHOOK
# ==========================================


@app.route("/webhook", methods=["POST"])
def receive_webhook():

    print(
        "[WEBHOOK] POST received",
        flush=True
    )

    raw_body = request.get_data()

    signature = request.headers.get(
        "X-Hub-Signature-256", ""
    )

    if not verify_signature(raw_body, signature):

        return "Forbidden", 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return "Invalid JSON", 400

    if data.get("object") != "page":

        return "OK", 200

    cleanup_states()

    for entry in data.get("entry", []):

        for event in entry.get("messaging", []):

            sender_id = event.get(
                "sender", {}
            ).get("id")

            if not sender_id:
                continue

            message = event.get("message", {})

            if message.get("is_echo"):
                continue

            text = message.get("text")

            if not isinstance(text, str):
                continue

            message_id = message.get("mid")

            if is_duplicate(message_id):

                print(
                    "[WEBHOOK] Duplicate ignored",
                    flush=True
                )

                continue

            answer = reply(text, sender_id)

            if answer:

                send_message(sender_id, answer)

    return "EVENT_RECEIVED", 200

# ==========================================
# 22. STARTUP CHECK
# ==========================================

print(
    "[START] Arkemyst AI v4 Multilingual FAQ",
    flush=True
)

print(
    "[CHECK] Languages: TH / LO / ZH / MY / EN",
    flush=True
)

print(
    "[CHECK] Main services: 5",
    flush=True
)

print(
    "[CHECK] Medical FAQ: 20 per language",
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

print(
    "[CHECK] Page token configured:",
    bool(PAGE_ACCESS_TOKEN),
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

