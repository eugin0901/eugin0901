"""구강관리용품 카탈로그.

특정 브랜드가 아닌 '성분/형태' 기준의 일반 제품 유형으로 구성했다.
각 제품은 category 와 features(특징 태그) 집합을 가진다.
추천 규칙(rules.py)은 이 features 를 기준으로 점수를 매긴다.
"""

CATEGORIES = {
    "toothpaste": "치약",
    "toothbrush": "칫솔",
    "interdental": "치간관리",
    "mouthwash": "구강세정제",
    "extra": "보조용품",
}

PRODUCTS = [
    # ---------------- 치약 ----------------
    {"id": "tp_basic", "name": "일반 불소치약 (1000~1450ppm)", "category": "toothpaste",
     "features": {"fluoride_std", "low_abrasive"}},
    {"id": "tp_high_f", "name": "고불소 충치예방 치약 (1450ppm)", "category": "toothpaste",
     "features": {"fluoride_high", "low_abrasive"}},
    {"id": "tp_sensitive", "name": "시린이 완화 치약 (질산칼륨/불화주석 + 불소)", "category": "toothpaste",
     "features": {"fluoride_high", "desensitizer", "low_abrasive"}},
    {"id": "tp_gum", "name": "잇몸 케어 치약 (불화주석/항염 성분 + 불소)", "category": "toothpaste",
     "features": {"fluoride_high", "antibacterial", "gum_care", "low_abrasive"}},
    {"id": "tp_white", "name": "미백 치약 (연마제/과산화물)", "category": "toothpaste",
     "features": {"fluoride_std", "whitening", "high_abrasive"}},
    {"id": "tp_kids", "name": "어린이 저불소 치약 (500~1000ppm)", "category": "toothpaste",
     "features": {"fluoride_kids", "low_abrasive", "kid_friendly"}},
    {"id": "tp_dry", "name": "구강건조 완화 치약 (자일리톨/저자극, 무SLS)", "category": "toothpaste",
     "features": {"fluoride_std", "moisturizing", "sls_free", "low_abrasive", "xylitol"}},

    # ---------------- 칫솔 ----------------
    {"id": "tb_soft", "name": "부드러운 미세모 칫솔", "category": "toothbrush",
     "features": {"soft_bristle", "small_head"}},
    {"id": "tb_medium", "name": "일반모 칫솔", "category": "toothbrush",
     "features": {"medium_bristle"}},
    {"id": "tb_ortho", "name": "교정용 V컷 칫솔", "category": "toothbrush",
     "features": {"ortho_brush", "soft_bristle"}},
    {"id": "tb_electric", "name": "회전/음파 전동칫솔 (압력센서)", "category": "toothbrush",
     "features": {"electric", "pressure_sensor", "soft_bristle"}},
    {"id": "tb_kids", "name": "어린이용 소형 칫솔", "category": "toothbrush",
     "features": {"kid_friendly", "soft_bristle", "small_head"}},
    {"id": "tb_single", "name": "첨단(싱글턴프트) 칫솔", "category": "toothbrush",
     "features": {"single_tuft", "soft_bristle"}},

    # ---------------- 치간관리 ----------------
    {"id": "id_floss", "name": "치실 (왁스 코팅)", "category": "interdental",
     "features": {"floss"}},
    {"id": "id_floss_holder", "name": "손잡이형 치실 (Y자/F자)", "category": "interdental",
     "features": {"floss", "easy_grip"}},
    {"id": "id_brush", "name": "치간칫솔 (SSS~L 사이즈)", "category": "interdental",
     "features": {"interdental_brush"}},
    {"id": "id_superfloss", "name": "슈퍼플로스 / 치실 끼우개", "category": "interdental",
     "features": {"floss", "threader"}},
    {"id": "id_water", "name": "구강세정기 (워터플로서)", "category": "interdental",
     "features": {"water_flosser", "easy_grip"}},

    # ---------------- 구강세정제 ----------------
    {"id": "mw_f", "name": "불소 함유 가글 (무알코올)", "category": "mouthwash",
     "features": {"fluoride_rinse", "alcohol_free"}},
    {"id": "mw_cpc", "name": "CPC 항균 가글 (무알코올)", "category": "mouthwash",
     "features": {"antibacterial", "alcohol_free", "breath"}},
    {"id": "mw_alcohol", "name": "에센셜오일 가글 (알코올 함유)", "category": "mouthwash",
     "features": {"antibacterial", "breath", "alcohol"}},
    {"id": "mw_chx", "name": "클로르헥시딘 가글 (치과 지시 하 단기 사용)", "category": "mouthwash",
     "features": {"chlorhexidine", "antibacterial", "short_term_only"}},
    {"id": "mw_dry", "name": "구강보습 젤/스프레이", "category": "mouthwash",
     "features": {"moisturizing", "alcohol_free"}},

    # ---------------- 보조용품 ----------------
    {"id": "ex_tongue", "name": "혀 클리너", "category": "extra",
     "features": {"tongue_cleaner", "breath"}},
    {"id": "ex_xylitol", "name": "자일리톨 껌 (100%)", "category": "extra",
     "features": {"xylitol", "saliva_stimulant", "chewing_gum"}},
    {"id": "ex_denture", "name": "의치 세정제", "category": "extra",
     "features": {"denture_care"}},
    {"id": "ex_wax", "name": "교정용 왁스", "category": "extra",
     "features": {"ortho_wax"}},
]
