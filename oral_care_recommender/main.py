"""구강관리용품 추천 및 해석 - 실행 진입점.

사용법:
    python main.py                 # 대화형 설문
    python main.py --demo          # 예시 프로필 3종 결과 출력
    python main.py --demo --json   # JSON 출력
    python main.py --sensitivity --gum bleeding --gap wide   # 옵션으로 바로 입력
"""
import argparse
import json
import sys

from explain import render_report, to_json
from recommender import recommend
from user_profile import UserProfile, AGE_GROUPS, LEVELS, GUM, GAPS

DEMOS = {
    "시린이 + 잇몸출혈 성인": UserProfile(sensitivity=True, gum_issue="bleeding", interdental_gap="wide"),
    "교정 중 청소년(충치위험 높음)": UserProfile(orthodontic=True, caries_risk="high", whitening_wish=True),
    "임플란트·구강건조 어르신": UserProfile(age_group="senior", implant_or_bridge=True, dry_mouth=True,
                                    dexterity_issue=True, bad_breath=True),
}


def ask_choice(q, options):
    keys = list(options)
    print(f"\n{q}")
    for i, k in enumerate(keys, 1):
        print(f"  {i}) {options[k]}")
    while True:
        a = input("번호 선택: ").strip()
        if a.isdigit() and 1 <= int(a) <= len(keys):
            return keys[int(a) - 1]
        print("  올바른 번호를 입력하세요.")


def ask_yn(q):
    while True:
        a = input(f"{q} (y/n): ").strip().lower()
        if a in ("y", "yes", "ㅛ", "예", "네"):
            return True
        if a in ("n", "no", "ㅜ", "아니오", "아니요"):
            return False


def interactive() -> UserProfile:
    print("구강 상태 설문을 시작합니다.")
    return UserProfile(
        age_group=ask_choice("연령대는?", AGE_GROUPS),
        caries_risk=ask_choice("충치 위험(최근 1~2년 새 충치·단 음식 빈도)?", LEVELS),
        gum_issue=ask_choice("잇몸 상태는?", GUM),
        interdental_gap=ask_choice("치아 사이 간격은?", GAPS),
        sensitivity=ask_yn("찬물·단 음식에 이가 시린가요?"),
        bad_breath=ask_yn("입 냄새가 신경 쓰이나요?"),
        dry_mouth=ask_yn("입이 자주 마르나요?"),
        orthodontic=ask_yn("교정 장치를 하고 있나요?"),
        implant_or_bridge=ask_yn("임플란트나 브릿지가 있나요?"),
        denture=ask_yn("틀니를 사용하나요?"),
        whitening_wish=ask_yn("치아 미백을 원하나요?"),
        dexterity_issue=ask_yn("손 사용(칫솔질)이 불편한가요?"),
        prefers_alcohol_free=ask_yn("무알코올 제품을 선호하나요?"),
    )


def parse_args(argv):
    ap = argparse.ArgumentParser(description="구강관리용품 추천 및 해석")
    ap.add_argument("--demo", action="store_true", help="예시 프로필 결과 출력")
    ap.add_argument("--json", action="store_true", help="JSON 형식 출력")
    ap.add_argument("--top", type=int, default=2, help="카테고리별 추천 개수")
    ap.add_argument("--age", choices=AGE_GROUPS)
    ap.add_argument("--caries", choices=LEVELS)
    ap.add_argument("--gum", choices=GUM)
    ap.add_argument("--gap", choices=GAPS)
    for flag in ["sensitivity", "bad-breath", "dry-mouth", "orthodontic", "implant-or-bridge",
                 "denture", "whitening-wish", "dexterity-issue", "prefers-alcohol-free"]:
        ap.add_argument(f"--{flag}", action="store_true")
    return ap.parse_args(argv)


def profile_from_args(a) -> UserProfile | None:
    fields = dict(age_group=a.age, caries_risk=a.caries, gum_issue=a.gum, interdental_gap=a.gap)
    given = {k: v for k, v in fields.items() if v}
    for f in ["sensitivity", "bad_breath", "dry_mouth", "orthodontic", "implant_or_bridge",
              "denture", "whitening_wish", "dexterity_issue", "prefers_alcohol_free"]:
        if getattr(a, f):
            given[f] = True
    return UserProfile(**given) if given else None


def output(profile, args, title=None):
    recs = recommend(profile, top_k=args.top)
    if args.json:
        data = to_json(profile, recs)
        if title:
            data["title"] = title
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        if title:
            print(f"\n\n### 예시: {title}")
        print(render_report(profile, recs))


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    if args.demo:
        for title, p in DEMOS.items():
            output(p, args, title)
        return
    profile = profile_from_args(args) or interactive()
    output(profile, args)


if __name__ == "__main__":
    main()
