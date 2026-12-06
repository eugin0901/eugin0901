"""사용자 구강 상태 프로필."""
from dataclasses import dataclass, field, asdict

AGE_GROUPS = {"under6": "만 6세 미만", "child": "만 6~12세", "adult": "청소년·성인", "senior": "65세 이상"}
LEVELS = {"low": "낮음", "medium": "보통", "high": "높음"}
GUM = {"none": "없음", "bleeding": "잇몸 출혈/염증", "periodontitis": "치주염(잇몸 내려감)"}
GAPS = {"tight": "좁음", "wide": "넓음", "unknown": "모름"}


@dataclass
class UserProfile:
    age_group: str = "adult"          # under6 | child | adult | senior
    caries_risk: str = "low"          # low | medium | high
    gum_issue: str = "none"           # none | bleeding | periodontitis
    interdental_gap: str = "unknown"  # tight | wide | unknown
    sensitivity: bool = False
    bad_breath: bool = False
    dry_mouth: bool = False
    orthodontic: bool = False
    implant_or_bridge: bool = False
    denture: bool = False
    whitening_wish: bool = False
    dexterity_issue: bool = False
    prefers_alcohol_free: bool = False

    def __post_init__(self):
        checks = [("age_group", AGE_GROUPS), ("caries_risk", LEVELS),
                  ("gum_issue", GUM), ("interdental_gap", GAPS)]
        for name, allowed in checks:
            if getattr(self, name) not in allowed:
                raise ValueError(f"{name}={getattr(self, name)!r} (허용값: {list(allowed)})")

    def to_dict(self) -> dict:
        return asdict(self)
