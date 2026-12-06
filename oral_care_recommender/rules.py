"""설명 가능한(해석 가능한) 추천 규칙.

규칙 하나 = (사용자 조건, 제품 특징, 가중치, 근거 문장).
제품 점수 = 조건이 참인 규칙 중 제품이 해당 특징을 가진 규칙들의 가중치 합.
따라서 각 추천은 '어떤 규칙이 몇 점을 기여했는지'로 그대로 해석된다.
음수 가중치는 해당 사용자에게 맞지 않는 특징(주의/금기)을 뜻한다.
"""
from dataclasses import dataclass
from typing import Callable

from user_profile import UserProfile


@dataclass(frozen=True)
class Rule:
    key: str
    condition: Callable[[UserProfile], bool]
    feature: str
    weight: float
    reason: str


def _adult(p: UserProfile) -> bool:
    return p.age_group in ("adult", "senior")


def _child(p: UserProfile) -> bool:
    return p.age_group in ("under6", "child")


RULES: list[Rule] = [
    # ---- 연령 ----
    Rule("kid_paste", lambda p: p.age_group == "under6", "fluoride_kids", 4.0,
         "만 6세 미만은 저불소 치약을 소량(쌀알~완두콩 크기) 사용하는 것이 권장됩니다."),
    Rule("kid_no_high_f", lambda p: p.age_group == "under6", "fluoride_high", -4.0,
         "만 6세 미만은 고불소 치약을 삼킬 위험이 있어 피하는 것이 좋습니다."),
    Rule("kid_no_adult_paste", lambda p: p.age_group == "under6", "fluoride_std", -2.0,
         "성인용 치약은 만 6세 미만에게 불소 농도·맛·자극 면에서 맞지 않습니다."),
    Rule("kid_no_gum", lambda p: p.age_group == "under6", "chewing_gum", -5.0,
         "만 6세 미만은 껌을 삼키거나 목에 걸릴 위험이 있습니다."),
    Rule("kid_no_rinse", lambda p: p.age_group == "under6", "fluoride_rinse", -5.0,
         "만 6세 미만은 가글을 뱉지 못하고 삼킬 수 있어 권장되지 않습니다."),
    Rule("child_easy_floss", lambda p: p.age_group == "child", "easy_grip", 1.0,
         "어린이는 손잡이형 치실이 사용하기 쉽습니다."),
    Rule("child_std_f", lambda p: p.age_group == "child", "fluoride_high", 2.0,
         "만 6세 이상은 성인과 같은 1000~1450ppm 불소치약이 충치 예방에 효과적입니다."),
    Rule("kid_friendly", _child, "kid_friendly", 3.0,
         "어린이 손과 입 크기에 맞는 제품입니다."),
    Rule("kid_no_alcohol", _child, "alcohol", -5.0,
         "어린이는 알코올 함유 가글을 삼킬 수 있어 부적합합니다."),
    Rule("kid_no_chx", _child, "chlorhexidine", -5.0,
         "클로르헥시딘은 어린이에게 일상적으로 사용하지 않습니다."),
    Rule("adult_not_kids", _adult, "kid_friendly", -3.0,
         "성인에게는 어린이용 제품의 불소 농도/크기가 충분하지 않습니다."),
    Rule("adult_not_kids_f", _adult, "fluoride_kids", -3.0,
         "성인은 1000ppm 이상 불소치약이 권장됩니다."),
    Rule("adult_std_f", _adult, "fluoride_std", 1.0,
         "불소는 충치 예방의 기본 성분입니다."),
    Rule("adult_high_f", _adult, "fluoride_high", 1.5,
         "1450ppm 불소는 성인 충치 예방 효과가 가장 잘 입증된 농도입니다."),
    Rule("base_soft", lambda p: True, "soft_bristle", 1.0,
         "부드러운 칫솔모는 잇몸·치아 마모를 줄여 대부분의 사람에게 권장됩니다."),
    Rule("base_floss", lambda p: p.age_group != "under6", "floss", 1.0,
         "칫솔만으로는 치아 사이 면의 약 40%가 닦이지 않아 치간관리가 필요합니다."),

    # ---- 충치 위험 ----
    Rule("caries_high_f", lambda p: p.caries_risk == "high" and p.age_group != "under6",
         "fluoride_high", 2.5, "충치 위험이 높아 고농도 불소가 우선입니다."),
    Rule("caries_rinse", lambda p: p.caries_risk == "high" and p.age_group != "under6",
         "fluoride_rinse", 3.0, "불소 가글을 추가하면 충치 위험이 높은 경우 예방 효과가 커집니다."),
    Rule("caries_xylitol", lambda p: p.caries_risk in ("medium", "high"), "xylitol", 1.5,
         "자일리톨은 충치균(뮤탄스균)의 산 생성을 줄이는 데 도움을 줄 수 있습니다."),

    # ---- 시린이 ----
    Rule("sens_desens", lambda p: p.sensitivity, "desensitizer", 4.0,
         "질산칼륨·불화주석 등 시린이 완화 성분이 신경 자극 전달을 줄여줍니다."),
    Rule("sens_no_abrasive", lambda p: p.sensitivity, "high_abrasive", -4.0,
         "시린이가 있으면 연마도가 높은 미백 치약은 상아질 노출을 악화시킬 수 있습니다."),
    Rule("sens_soft", lambda p: p.sensitivity, "soft_bristle", 1.5,
         "시린이에는 부드러운 칫솔모가 자극을 줄입니다."),
    Rule("sens_no_medium", lambda p: p.sensitivity, "medium_bristle", -2.0,
         "일반모는 시린 부위에 자극이 될 수 있습니다."),
    Rule("sens_pressure", lambda p: p.sensitivity, "pressure_sensor", 1.0,
         "압력센서가 과도한 힘으로 인한 마모를 막아줍니다."),

    # ---- 잇몸 ----
    Rule("gum_care", lambda p: p.gum_issue != "none", "gum_care", 3.5,
         "잇몸 출혈/염증에는 불화주석 등 항염·항균 성분 치약이 도움이 됩니다."),
    Rule("gum_antibac", lambda p: p.gum_issue != "none", "antibacterial", 1.5,
         "치태 세균을 줄이는 항균 성분이 잇몸 염증 완화에 도움이 됩니다."),
    Rule("gum_soft", lambda p: p.gum_issue != "none", "soft_bristle", 1.0,
         "잇몸이 약할 때는 부드러운 칫솔모가 적합합니다."),
    Rule("gum_idb", lambda p: p.gum_issue != "none", "interdental_brush", 2.0,
         "잇몸이 내려가 치아 사이가 벌어진 곳은 치간칫솔이 치실보다 효과적입니다."),
    Rule("perio_chx", lambda p: p.gum_issue == "periodontitis", "chlorhexidine", 2.0,
         "치주염은 치과 처방 하에 클로르헥시딘 가글을 단기간 쓸 수 있습니다(장기 사용 시 착색)."),
    Rule("perio_electric", lambda p: p.gum_issue == "periodontitis", "electric", 1.5,
         "전동칫솔은 수동칫솔보다 치태 제거와 잇몸염증 감소에 다소 유리하다는 연구가 있습니다."),

    # ---- 치간 간격 ----
    Rule("gap_wide", lambda p: p.interdental_gap == "wide", "interdental_brush", 3.0,
         "치아 사이가 넓으면 치간칫솔이 치태 제거에 가장 효과적입니다."),
    Rule("gap_tight", lambda p: p.interdental_gap == "tight", "floss", 2.5,
         "치아 사이가 좁으면 치실이 잘 들어갑니다."),
    Rule("gap_tight_no_idb", lambda p: p.interdental_gap == "tight", "interdental_brush", -1.5,
         "좁은 치간에 치간칫솔을 억지로 넣으면 잇몸을 다칠 수 있습니다."),

    # ---- 교정 / 보철 ----
    Rule("ortho_brush", lambda p: p.orthodontic, "ortho_brush", 4.0,
         "V컷 교정용 칫솔은 브라켓 주변을 효과적으로 닦습니다."),
    Rule("ortho_single", lambda p: p.orthodontic, "single_tuft", 2.0,
         "첨단칫솔은 브라켓·와이어 틈새를 국소적으로 닦기 좋습니다."),
    Rule("ortho_threader", lambda p: p.orthodontic or p.implant_or_bridge, "threader", 3.0,
         "와이어·브릿지 아래로 치실을 통과시키려면 치실 끼우개/슈퍼플로스가 필요합니다."),
    Rule("ortho_water", lambda p: p.orthodontic or p.implant_or_bridge, "water_flosser", 2.5,
         "구강세정기는 교정장치·임플란트 주변 음식물 제거에 보조적으로 유용합니다."),
    Rule("ortho_idb", lambda p: p.orthodontic, "interdental_brush", 1.5,
         "치간칫솔로 브라켓 사이를 닦을 수 있습니다."),
    Rule("ortho_wax", lambda p: p.orthodontic, "ortho_wax", 2.5,
         "교정장치로 입안이 헐 때 교정용 왁스로 보호할 수 있습니다."),
    Rule("ortho_rinse", lambda p: p.orthodontic, "fluoride_rinse", 1.5,
         "교정 중에는 브라켓 주변 탈회(하얀 반점) 예방에 불소 가글이 권장됩니다."),
    Rule("implant_idb", lambda p: p.implant_or_bridge, "interdental_brush", 2.0,
         "임플란트 주변은 치간칫솔로 세심하게 관리해야 임플란트 주위염을 예방합니다."),
    Rule("implant_no_abrasive", lambda p: p.implant_or_bridge, "high_abrasive", -2.0,
         "연마도가 높은 치약은 보철물 표면에 흠집을 낼 수 있습니다."),
    Rule("denture", lambda p: p.denture, "denture_care", 5.0,
         "틀니는 전용 세정제로 매일 세척해야 구취와 칸디다 감염을 예방합니다."),
    Rule("no_denture", lambda p: not p.denture, "denture_care", -10.0,
         "틀니를 사용하지 않으면 필요하지 않습니다."),
    Rule("no_ortho_wax", lambda p: not p.orthodontic, "ortho_wax", -10.0,
         "교정 중이 아니면 필요하지 않습니다."),
    Rule("no_ortho_brush", lambda p: not p.orthodontic, "ortho_brush", -1.0,
         "교정 중이 아니면 일반 칫솔로 충분합니다."),

    # ---- 구취 ----
    Rule("breath_tongue", lambda p: p.bad_breath, "tongue_cleaner", 4.0,
         "구취의 상당 부분은 혀 뒤쪽 설태에서 발생하므로 혀 클리너가 효과적입니다."),
    Rule("breath_rinse", lambda p: p.bad_breath, "breath", 1.5,
         "항균 가글은 구취 원인균을 일시적으로 줄여줍니다."),
    Rule("breath_antibac", lambda p: p.bad_breath, "antibacterial", 1.0,
         "항균 성분이 구취 원인균의 휘발성 황화합물 생성을 줄여줍니다."),

    # ---- 구강건조 ----
    Rule("dry_moist", lambda p: p.dry_mouth, "moisturizing", 4.0,
         "구강건조에는 보습 성분 제품이 점막 자극과 불편감을 줄입니다."),
    Rule("dry_no_alcohol", lambda p: p.dry_mouth, "alcohol", -5.0,
         "알코올 가글은 입안을 더 건조하게 만듭니다."),
    Rule("dry_sls", lambda p: p.dry_mouth, "sls_free", 1.5,
         "SLS(계면활성제)는 건조한 점막을 자극할 수 있어 무SLS 제품이 좋습니다."),
    Rule("dry_saliva", lambda p: p.dry_mouth, "saliva_stimulant", 3.0,
         "무설탕 껌은 침 분비를 촉진합니다."),
    Rule("dry_alcohol_free", lambda p: p.dry_mouth, "alcohol_free", 1.0,
         "무알코올 제품을 선택하세요."),

    # ---- 미백 ----
    Rule("white", lambda p: p.whitening_wish and not p.sensitivity, "whitening", 3.0,
         "미백을 원하면 착색 제거 성분이 있는 치약을 쓸 수 있습니다(주 2~3회 권장)."),
    Rule("white_but_sens", lambda p: p.whitening_wish and p.sensitivity, "whitening", 0.5,
         "미백을 원하지만 시린이가 있어 미백 치약 비중은 낮게 반영했습니다."),

    # ---- 손 사용 불편 ----
    Rule("dex_electric", lambda p: p.dexterity_issue, "electric", 4.0,
         "손 움직임이 불편하면 전동칫솔이 적은 힘으로 효과적인 칫솔질을 돕습니다."),
    Rule("dex_grip", lambda p: p.dexterity_issue, "easy_grip", 3.0,
         "손잡이형 치실·구강세정기는 손 사용이 불편해도 쓰기 쉽습니다."),

    # ---- 선호 ----
    Rule("pref_no_alcohol", lambda p: p.prefers_alcohol_free, "alcohol", -3.0,
         "무알코올 제품을 선호하셨습니다."),
    Rule("chx_daily_penalty", lambda p: p.gum_issue != "periodontitis", "chlorhexidine", -4.0,
         "클로르헥시딘은 치아 착색·미각 변화로 일상용으로는 권장되지 않습니다."),
    Rule("base_alcohol_irritant", lambda p: True, "alcohol", -1.0,
         "알코올은 구강 점막을 자극하고 건조하게 할 수 있습니다."),
    Rule("senior_root_caries", lambda p: p.age_group == "senior", "fluoride_high", 1.0,
         "노년층은 잇몸이 내려가 치아 뿌리면 충치 위험이 높아 고불소가 유리합니다."),
    Rule("base_alcohol_free", lambda p: True, "alcohol_free", 0.5,
         "무알코올 가글은 자극이 적어 일상 사용에 무난합니다."),
]
