"""규칙 기반 점수화 + 기여도 분해(해석)."""
from dataclasses import dataclass, field

from catalog import PRODUCTS, CATEGORIES

_ORDER = {p["id"]: i for i, p in enumerate(PRODUCTS)}
from rules import RULES, Rule
from user_profile import UserProfile


@dataclass
class Contribution:
    rule_key: str
    feature: str
    weight: float
    reason: str


@dataclass
class ScoredProduct:
    product: dict
    score: float
    contributions: list[Contribution] = field(default_factory=list)

    @property
    def positives(self):
        return sorted((c for c in self.contributions if c.weight > 0), key=lambda c: -c.weight)

    @property
    def negatives(self):
        return sorted((c for c in self.contributions if c.weight < 0), key=lambda c: c.weight)


def active_rules(profile: UserProfile, rules: list[Rule] = RULES) -> list[Rule]:
    return [r for r in rules if r.condition(profile)]


def score_product(product: dict, rules: list[Rule]) -> ScoredProduct:
    contribs = [Contribution(r.key, r.feature, r.weight, r.reason)
                for r in rules if r.feature in product["features"]]
    return ScoredProduct(product, round(sum(c.weight for c in contribs), 2), contribs)


def recommend(profile: UserProfile, top_k: int = 2, min_score: float = 1.0) -> dict[str, list[ScoredProduct]]:
    """카테고리별 상위 top_k 제품. min_score 미만은 '필요 없음'으로 보고 제외한다.

    치약·칫솔은 필수이므로 점수가 낮아도 최소 1개는 추천한다.
    """
    rules = active_rules(profile)
    scored = [score_product(p, rules) for p in PRODUCTS]
    result: dict[str, list[ScoredProduct]] = {}
    for cat in CATEGORIES:
        items = sorted((s for s in scored if s.product["category"] == cat),
                       key=lambda s: (-s.score, _ORDER[s.product["id"]]))
        picked = [s for s in items if s.score >= min_score][:top_k]
        if not picked and cat in ("toothpaste", "toothbrush"):
            picked = items[:1]
        result[cat] = picked
    return result


def all_scores(profile: UserProfile) -> list[ScoredProduct]:
    """전체 제품 점수 (디버깅/분석용)."""
    rules = active_rules(profile)
    return sorted((score_product(p, rules) for p in PRODUCTS), key=lambda s: -s.score)
