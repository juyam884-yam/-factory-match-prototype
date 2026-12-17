"""V-1 public demonstration matching core.

The included factories are entirely fictional. Actual factory suitability is unverified.
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "demo_factories.csv"
VALID_UNITS = ("장", "개", "병", "팩", "kg", "m", "대")

# Explicit aliases checked against ONLY the fictitious demo rows below.
# They are illustrative product names, not verified real-world manufacturer capabilities.
PRODUCT_TERMS: dict[str, tuple[str, ...]] = {
    "D-01": ("향초", "캔들"),
    "D-02": ("캠핑 머그컵", "머그컵"),
    "D-03": ("캔버스 파우치", "파우치", "에코백"),
    "D-04": ("수제비누", "비누"),
}


@dataclass(frozen=True)
class Factory:
    factory_id: str
    region: str
    industry: str
    products_process: str
    minimum_order: str
    prototype: str
    export_experience: str


@dataclass(frozen=True)
class Candidate:
    factory: Factory
    matched_term: str
    minimum_quantity: int
    minimum_unit: str
    reason: tuple[str, ...]


@dataclass(frozen=True)
class MatchResult:
    candidates: tuple[Candidate, ...]
    product_matches: int
    unit_matches: int
    quantity_matches: int
    material_confirmed: bool  # Always false: sample contains no material capability field.


def load_factories(path: Path = DATA_PATH) -> list[Factory]:
    with Path(path).open("r", encoding="utf-8-sig", newline="") as f:
        raw = list(csv.DictReader(f))
    factories = []
    for row in raw:
        factories.append(Factory(
            factory_id=row["공장ID"].strip(),
            region=row["지역(시·도)"].strip(),
            industry=row["업종"].strip(),
            products_process=row["주요 제품·가능 공정"].strip(),
            minimum_order=row["최소 주문 수량(가상값)"].strip(),
            prototype=row["소량 시제품(가상값)"].strip(),
            export_experience=row["해외 거래 경험(가상값)"].strip(),
        ))
    return factories


def normalized(text: str) -> str:
    return re.sub(r"[^0-9a-z가-힣]+", "", text.casefold())


def parse_minimum_order(value: str) -> tuple[int, str]:
    m = re.fullmatch(r"\s*([\d,]+)\s*(장|개|병|팩|kg|m|대)\s*", value)
    if not m:
        raise ValueError(f"인식할 수 없는 최소 주문 수량: {value!r}")
    return int(m.group(1).replace(",", "")), m.group(2)


def matched_product_term(factory: Factory, product: str) -> str | None:
    query = normalized(product)
    if len(query) < 2:
        return None
    for term in sorted(PRODUCT_TERMS.get(factory.factory_id, ()), key=len, reverse=True):
        term_norm = normalized(term)
        if term_norm in query or (len(query) >= 2 and query in term_norm):
            return term
    return None


def recommend_factories(
    factories: list[Factory], product: str, quantity: int, unit: str, material: str = ""
) -> MatchResult:
    if not product.strip():
        raise ValueError("제작 제품을 입력해 주세요.")
    if quantity <= 0:
        raise ValueError("주문 수량은 1 이상이어야 합니다.")
    if unit not in VALID_UNITS:
        raise ValueError("지원되지 않는 주문 단위입니다.")
    matches = []
    product_matches = unit_matches = quantity_matches = 0
    for factory in factories:
        term = matched_product_term(factory, product)
        if not term:
            continue
        product_matches += 1
        minimum, minimum_unit = parse_minimum_order(factory.minimum_order)
        # '장', '개', '병', '팩', 'kg', 'm', '대' are NOT assumed convertible.
        if minimum_unit != unit:
            continue
        unit_matches += 1
        if quantity < minimum:
            continue
        quantity_matches += 1
        reasons = (
            f"제품 근거: '{term}' 관련 항목이 자료에 명시됨 — {factory.products_process}",
            f"수량 충족: 요청 {quantity:,}{unit} / 최소 주문 {factory.minimum_order} (자료상 가상값)",
            f"해외 거래 경험: {factory.export_experience} (자료상 가상값)",
            f"소량 시제품: {factory.prototype} (자료상 가상값)",
        )
        matches.append(Candidate(factory, term, minimum, minimum_unit, reasons))
    # Overseas experience and prototype capacity are tie-breakers, NOT proven quality ratings.
    matches.sort(key=lambda c: (
        c.factory.export_experience != "있음",
        c.factory.prototype != "가능",
        c.minimum_quantity,
        c.factory.factory_id,
    ))
    return MatchResult(tuple(matches[:3]), product_matches, unit_matches, quantity_matches, False)
