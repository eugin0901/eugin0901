"""추천 결과를 사람이 읽을 수 있는 한국어 해석 리포트로 변환."""
from catalog import CATEGORIES
from recommender import ScoredProduct
from user_profile import UserProfile, AGE_GROUPS, LEVELS, GUM, GAPS

DISCLAIMER = ("※ 본 결과는 일반적인 구강위생 지침에 기반한 참고용 정보이며 진단이 아닙니다. "
              "통증·출혈이 지속되면 치과 검진을 받으세요.")


def interpret_profile(p: UserProfile) -> list[str]:
    """사용자 상태 자체에 대한 해석(우선 관리 포인트)."""
    notes = []
    if p.caries_risk == "high" and p.age_group == "under6":
        notes.append("충치 위험 높음(영유아) → 보호자 칫솔질, 단 간식·젖병 수면 줄이기, 치과 불소도포(3~6개월 간격)를 권장합니다.")
    elif p.caries_risk == "high":
        notes.append("충치 위험 높음 → 불소 노출을 늘리는 것이 최우선 (치약 + 불소 가글, 당 섭취 횟수 줄이기).")
    if p.gum_issue == "periodontitis":
        notes.append("치주염 → 가정 관리만으로는 한계가 있어 치과 스케일링·치주치료가 함께 필요합니다.")
    elif p.gum_issue == "bleeding":
        notes.append("잇몸 출혈 → 대개 치태로 인한 치은염 신호입니다. 치간관리를 2주 이상 꾸준히 하면 호전되는 경우가 많습니다.")
    if p.sensitivity:
        notes.append("시린이 → 완화 치약은 2~4주 꾸준히 써야 효과가 나타납니다. 칫솔질 후 바로 헹구지 말고 뱉기만 하세요.")
    if p.orthodontic:
        notes.append("교정 중 → 브라켓 주변 탈회와 잇몸 비대가 흔하므로 교정 전용 도구가 필요합니다.")
    if p.implant_or_bridge:
        notes.append("임플란트/브릿지 → 자연치아보다 염증에 취약하므로 주변 치간 관리가 핵심입니다.")
    if p.dry_mouth:
        notes.append("구강건조 → 침이 줄면 충치·구취 위험이 함께 커집니다. 수분 섭취와 보습 제품을 병행하세요.")
    if p.bad_breath:
        notes.append("구취 → 혀 설태 관리가 1순위, 지속되면 잇몸병·편도결석·위장 문제를 확인하세요.")
    if p.denture:
        notes.append("틀니 → 취침 시 빼서 세정액에 보관하고, 잇몸도 부드럽게 닦아주세요.")
    if not notes:
        notes.append("특별한 위험 요인이 없습니다. 기본 관리(불소치약 하루 2회 2분 + 치간관리 하루 1회)를 유지하세요.")
    return notes


def daily_routine(p: UserProfile, recs: dict[str, list[ScoredProduct]]) -> list[str]:
    def first(cat):
        return recs[cat][0].product["name"] if recs.get(cat) else None

    steps = []
    amount = "쌀알~완두콩 크기" if p.age_group == "under6" else "완두콩 크기~칫솔모 길이"
    steps.append(f"아침·저녁: {first('toothbrush')} + {first('toothpaste')} ({amount}), 2분 이상")
    if p.age_group == "under6":
        steps.append("보호자가 마무리 칫솔질을 해주세요.")
    if first("interdental"):
        steps.append(f"저녁 1회: {first('interdental')}로 치아 사이 청소")
    if any(s.product["id"] == "ex_tongue" for s in recs.get("extra", [])):
        steps.append("칫솔질 후: 혀 클리너로 혀 뒤→앞 방향 3~5회")
    if first("mouthwash"):
        steps.append(f"칫솔질과 다른 시간대(예: 점심 후)에: {first('mouthwash')}")
    steps.append("칫솔질 후 물로 많이 헹구지 말고 거품만 뱉기 (불소 유지)")
    steps.append("칫솔/칫솔모는 3개월마다 교체, 치과 정기검진 6개월~1년마다")
    return steps


def describe_profile(p: UserProfile) -> str:
    flags = {"sensitivity": "시린이", "bad_breath": "구취", "dry_mouth": "구강건조",
             "orthodontic": "교정 중", "implant_or_bridge": "임플란트/브릿지", "denture": "틀니",
             "whitening_wish": "미백 희망", "dexterity_issue": "손 사용 불편",
             "prefers_alcohol_free": "무알코올 선호"}
    on = [v for k, v in flags.items() if getattr(p, k)]
    return (f"연령: {AGE_GROUPS[p.age_group]} | 충치위험: {LEVELS[p.caries_risk]} | "
            f"잇몸: {GUM[p.gum_issue]} | 치아사이: {GAPS[p.interdental_gap]}"
            + (f"\n특이사항: {', '.join(on)}" if on else ""))


def render_report(p: UserProfile, recs: dict[str, list[ScoredProduct]], show_negatives: bool = True) -> str:
    out = ["=" * 60, " 구강관리용품 맞춤 추천 및 해석", "=" * 60,
           "[입력 프로필]", describe_profile(p), "",
           "[상태 해석]"]
    out += [f"  • {n}" for n in interpret_profile(p)]
    out.append("")
    out.append("[추천 제품과 근거]")
    for cat, label in CATEGORIES.items():
        items = recs.get(cat, [])
        if not items:
            continue
        out.append(f"\n■ {label}")
        for rank, s in enumerate(items, 1):
            out.append(f"  {rank}. {s.product['name']}  (점수 {s.score:+.1f})")
            for c in s.positives:
                out.append(f"      + {c.weight:+.1f}  {c.reason}")
            if show_negatives:
                for c in s.negatives:
                    out.append(f"      - {c.weight:+.1f}  {c.reason}")
            if "short_term_only" in s.product["features"]:
                out.append("      ! 치과 의사 지시 하에 1~2주 이내로만 사용하세요.")
    out.append("\n[하루 관리 루틴]")
    out += [f"  {i}. {s}" for i, s in enumerate(daily_routine(p, recs), 1)]
    out += ["", DISCLAIMER]
    return "\n".join(out)


def to_json(p: UserProfile, recs: dict[str, list[ScoredProduct]]) -> dict:
    return {
        "profile": p.to_dict(),
        "interpretation": interpret_profile(p),
        "recommendations": {
            cat: [{"id": s.product["id"], "name": s.product["name"], "score": s.score,
                   "reasons": [{"rule": c.rule_key, "weight": c.weight, "reason": c.reason}
                               for c in s.contributions]}
                  for s in items]
            for cat, items in recs.items()
        },
        "routine": daily_routine(p, recs),
        "disclaimer": DISCLAIMER,
    }
