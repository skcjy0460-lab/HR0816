"""정밀 계산 유틸리티 (Decimal 기반).
금액/비율 계산은 부동소수점 오차를 피하기 위해 Decimal 사용을 원칙으로 한다.
"""
from decimal import Decimal, ROUND_HALF_UP
from datetime import date

import pandas as pd


def D(value) -> Decimal:
    if pd.isna(value):
        return Decimal("0")
    return Decimal(str(value))


def round2(d: Decimal, ndigits: int = 1) -> Decimal:
    q = Decimal("1." + "0" * ndigits) if ndigits > 0 else Decimal("1")
    return d.quantize(q, rounding=ROUND_HALF_UP)


def ratio_pct(numerator, denominator, ndigits: int = 1) -> float:
    num, den = D(numerator), D(denominator)
    if den == 0:
        return 0.0
    return float(round2((num / den) * Decimal("100"), ndigits))


def sum_decimal(series: pd.Series) -> Decimal:
    total = Decimal("0")
    for v in series:
        total += D(v)
    return total


def tenure_years(join_date, end_date=None, ref_date: date = None) -> float:
    """근속연수 (소수 1자리). end_date(퇴사일)가 있으면 해당 기준, 없으면 ref_date(기본 오늘) 기준."""
    if pd.isna(join_date):
        return 0.0
    ref = end_date if (end_date is not None and not pd.isna(end_date)) else (ref_date or date.today())
    if isinstance(ref, pd.Timestamp):
        ref = ref.date()
    if isinstance(join_date, pd.Timestamp):
        join_date = join_date.date()
    days = (ref - join_date).days
    return round(max(days, 0) / 365.25, 1)


def age_years(birth_date, ref_date: date = None) -> int:
    if pd.isna(birth_date):
        return 0
    ref = ref_date or date.today()
    if isinstance(birth_date, pd.Timestamp):
        birth_date = birth_date.date()
    years = ref.year - birth_date.year - ((ref.month, ref.day) < (birth_date.month, birth_date.day))
    return years


def annualized_turnover_rate(resigned_count: int, avg_headcount: float, period_months: int) -> float:
    """연환산 이직률(%) = (해당기간 퇴직자수 / 평균재직인원) x (12/기간개월) x 100"""
    if avg_headcount <= 0 or period_months <= 0:
        return 0.0
    rate = (resigned_count / avg_headcount) * (12 / period_months) * 100
    return round(rate, 1)


def leave_usage_rate(used, granted, ndigits: int = 0) -> float:
    return ratio_pct(used, granted, ndigits)


def labor_cost_ratio(total_labor_cost, revenue, ndigits: int = 1) -> float:
    return ratio_pct(total_labor_cost, revenue, ndigits)


def per_head_cost(total_labor_cost, headcount) -> float:
    if headcount == 0:
        return 0.0
    return float(round2(D(total_labor_cost) / D(headcount), 0))


def format_won(value) -> str:
    """원 단위 정수를 콤마 포맷 문자열로."""
    try:
        return f"{int(round(float(value))):,}"
    except (ValueError, TypeError):
        return "0"


def format_man_won(value) -> str:
    """만원 단위로 변환하여 콤마 포맷."""
    try:
        return f"{int(round(float(value) / 10000)):,}"
    except (ValueError, TypeError):
        return "0"
