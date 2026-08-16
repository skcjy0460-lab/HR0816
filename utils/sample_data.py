"""데모/샘플 데이터 생성 모듈.
실사용시에는 데이터 업로드(엑셀) 또는 직접입력으로 대체됩니다.
"""
import random
from datetime import date, timedelta

import numpy as np
import pandas as pd

random.seed(42)
np.random.seed(42)

DEPARTMENTS = {
    "진료부(의사)": {"직군": "의사", "정원": 8, "직급목록": ["과장", "전문의", "전공의"]},
    "간호부": {"직군": "간호사", "정원": 22, "직급목록": ["수간호사", "책임간호사", "간호사"]},
    "원무/행정": {"직군": "행정직", "정원": 12, "직급목록": ["팀장", "주임", "사원"]},
    "검사/방사선": {"직군": "의료기사", "정원": 8, "직급목록": ["파트장", "방사선사", "임상병리사"]},
    "약제/재무/기타": {"직군": "약제/재무", "정원": 7, "직급목록": ["팀장", "약사", "사원"]},
}

DEPT_CURRENT = {"진료부(의사)": 7, "간호부": 21, "원무/행정": 13, "검사/방사선": 7, "약제/재무/기타": 7}

LAST_NAMES = list("김이박최정강조윤장임")
FIRST_1 = list("민서지현우진태호수아영")
FIRST_2 = list("준연아윤원빈서희준")

EMPLOY_TYPES = ["정규직", "정규직", "정규직", "계약직", "파트타임"]
SHIFT_TYPES = {"의사": "주간", "간호사": "3교대", "행정직": "주간", "의료기사": "주간", "약제/재무": "주간"}
GRADES = ["S", "A", "A", "B", "B", "B", "C", "D"]
RESIGN_REASONS = ["이직(타병원)", "이직(타업종)", "결혼/육아", "건강", "정년퇴직", "계약만료", "권고사직"]


def _random_name():
    return random.choice(LAST_NAMES) + random.choice(FIRST_1) + random.choice(FIRST_2)


def _random_date(start_year, end_year):
    start = date(start_year, 1, 1)
    end = date(end_year, 12, 28)
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, max(delta, 1)))


def generate_employee_master(today: date = None) -> pd.DataFrame:
    if today is None:
        today = date.today()
    rows = []
    emp_id = 1000
    for dept, meta in DEPARTMENTS.items():
        n_active = DEPT_CURRENT[dept]
        # 약간의 최근 퇴직자도 포함 (부서별 1명 내외)
        n_resigned = 1 if dept in ["간호부", "원무/행정"] else 0
        n_total = n_active + n_resigned
        for i in range(n_total):
            emp_id += 1
            직군 = meta["직군"]
            직급 = random.choice(meta["직급목록"])
            고용형태 = random.choice(EMPLOY_TYPES) if 직군 != "의사" else random.choice(["정규직", "정규직", "계약직"])
            birth = _random_date(1965, 1999)
            age = today.year - birth.year
            join_date = _random_date(max(2015, today.year - 12), today.year)
            is_resigned = i >= n_active
            if is_resigned:
                resign_date = today - timedelta(days=random.randint(5, 75))
                if resign_date <= join_date:
                    resign_date = join_date + timedelta(days=200)
                status = "퇴직"
                resign_reason = random.choice(RESIGN_REASONS)
            else:
                resign_date = pd.NaT
                status = "재직"
                resign_reason = "해당없음"

            base_pay_map = {
                "의사": random.randint(700, 1400) * 10000,
                "간호사": random.randint(280, 420) * 10000,
                "행정직": random.randint(240, 380) * 10000,
                "의료기사": random.randint(260, 380) * 10000,
                "약제/재무": random.randint(280, 420) * 10000,
            }
            기본급 = base_pay_map[직군]
            제수당 = int(기본급 * random.uniform(0.08, 0.18))
            초과근무시간 = round(random.uniform(2, 28), 1) if status == "재직" else round(random.uniform(0, 10), 1)
            초과근무수당 = int(초과근무시간 * (기본급 / 209) * 1.5)
            사대보험부담 = int(기본급 * 0.111)
            총인건비 = 기본급 + 제수당 + 초과근무수당 + 사대보험부담

            계약직여부 = 고용형태 in ["계약직", "파트타임"]
            계약시작일 = join_date
            계약종료일 = (join_date + timedelta(days=365)) if 계약직여부 else pd.NaT
            # 갱신 반영: 오늘 이후로 미룸
            while 계약직여부 and not pd.isna(계약종료일) and 계약종료일 < today:
                계약종료일 = 계약종료일 + timedelta(days=365)

            연차발생 = 15 if (today - join_date).days > 365 else max(0, int((today - join_date).days / 30))
            연차발생 = min(연차발생, 25)
            연차사용 = random.randint(0, 연차발생) if 연차발생 > 0 else 0

            법정의무교육 = random.choices(["이수", "미이수"], weights=[85, 15])[0]
            성과등급 = random.choice(GRADES) if status == "재직" else random.choice(GRADES)
            grade_score_base = {"S": 93, "A": 87, "B": 79, "C": 68, "D": 58}[성과등급]
            평가점수 = round(grade_score_base + random.uniform(-3, 3), 1)
            목표수립여부 = random.choices(["완료", "미완료"], weights=[80, 20])[0]
            목표달성률 = round(max(min(평가점수 + random.uniform(-8, 5), 100), 40), 1) if 목표수립여부 == "완료" else 0.0

            rows.append({
                "사번": f"EMP{emp_id}",
                "성명": _random_name(),
                "부서": dept,
                "직군": 직군,
                "직급": 직급,
                "고용형태": 고용형태,
                "성별": random.choice(["남", "여"]),
                "생년월일": birth,
                "입사일": join_date,
                "퇴사일": resign_date,
                "재직상태": status,
                "퇴사사유": resign_reason,
                "연락처": f"010-{random.randint(1000,9999)}-{random.randint(1000,9999)}",
                "기본급": 기본급,
                "제수당": 제수당,
                "초과근무시간": 초과근무시간,
                "초과근무수당": 초과근무수당,
                "사대보험_사업주부담": 사대보험부담,
                "총인건비": 총인건비,
                "계약시작일": 계약시작일,
                "계약종료일": 계약종료일,
                "근무형태": SHIFT_TYPES[직군],
                "연차발생일수": 연차발생,
                "연차사용일수": 연차사용,
                "법정의무교육이수": 법정의무교육,
                "성과등급": 성과등급,
                "평가점수": 평가점수,
                "목표수립여부": 목표수립여부,
                "목표달성률": 목표달성률,
            })
    df = pd.DataFrame(rows)
    for c in ["생년월일", "입사일", "퇴사일", "계약시작일", "계약종료일"]:
        df[c] = pd.to_datetime(df[c])
    return df


def generate_schedule(df_emp: pd.DataFrame, today: date = None) -> pd.DataFrame:
    """이번 주 월~일 근무 스케줄 (재직자 대상)"""
    if today is None:
        today = date.today()
    monday = today - timedelta(days=today.weekday())
    active = df_emp[df_emp["재직상태"] == "재직"]
    rows = []
    for _, emp in active.iterrows():
        for d in range(7):
            cur = monday + timedelta(days=d)
            if emp["직군"] == "간호사":
                shift = np.random.choice(["주간", "야간", "휴무"], p=[0.45, 0.35, 0.20])
            elif cur.weekday() == 6:
                shift = np.random.choice(["휴무", "주간"], p=[0.85, 0.15])
            elif cur.weekday() == 5:
                shift = np.random.choice(["주간", "휴무"], p=[0.55, 0.45])
            else:
                shift = np.random.choice(["주간", "연차", "휴무"], p=[0.90, 0.05, 0.05])
            hours = {"주간": 8, "야간": 10, "휴무": 0, "연차": 0}[shift]
            rows.append({
                "날짜": cur, "사번": emp["사번"], "성명": emp["성명"], "부서": emp["부서"],
                "직군": emp["직군"], "근무유형": shift, "근무시간": hours,
            })
    return pd.DataFrame(rows)


def generate_monthly_labor_trend(df_emp: pd.DataFrame, months: int = 6, today: date = None) -> pd.DataFrame:
    if today is None:
        today = date.today()
    active_total = int(df_emp[df_emp["재직상태"] == "재직"]["총인건비"].sum())
    rows = []
    cur = active_total
    revenue_base = int(active_total / 0.312)
    for i in range(months - 1, -1, -1):
        m = (today.replace(day=1) - pd.DateOffset(months=i))
        factor = 1 + np.random.uniform(-0.02, 0.03)
        cur = int(cur * factor) if i != 0 else active_total
        revenue = int(revenue_base * (1 + np.random.uniform(-0.03, 0.02)))
        rows.append({"연월": m.strftime("%Y-%m"), "인건비": cur, "매출액": revenue})
    df = pd.DataFrame(rows)
    df["인건비율"] = (df["인건비"] / df["매출액"] * 100).round(1)
    return df


def department_quota() -> pd.DataFrame:
    rows = [{"부서": d, "정원": meta["정원"]} for d, meta in DEPARTMENTS.items()]
    return pd.DataFrame(rows)


def generate_today_attendance(df_emp: pd.DataFrame, today: date = None) -> pd.DataFrame:
    """오늘자 실시간 근태 현황 (출근/퇴근/근무시간/상태)."""
    if today is None:
        today = date.today()
    active = df_emp[df_emp["재직상태"] == "재직"].copy()
    rows = []
    for _, emp in active.iterrows():
        roll = random.random()
        if roll < 0.03:
            status, checkin, checkout, work_h = "결근", None, None, 0.0
        elif roll < 0.08:
            checkin_h = random.randint(9, 10)
            checkin_m = random.randint(1, 40)
            status, checkin, checkout, work_h = "지각", f"{checkin_h:02d}:{checkin_m:02d}", None, 0.0
        elif roll < 0.85:
            checkin_h = random.randint(7, 8)
            checkin_m = random.randint(30, 59)
            status, checkin, checkout, work_h = "근무중", f"{checkin_h:02d}:{checkin_m:02d}", None, 0.0
        else:
            checkin_h = random.randint(7, 8)
            checkin_m = random.randint(30, 59)
            checkout_h = random.randint(16, 19)
            checkout_m = random.randint(0, 59)
            work_h = round(checkout_h + checkout_m / 60 - (checkin_h + checkin_m / 60), 1)
            status = "퇴근"
            checkin, checkout = f"{checkin_h:02d}:{checkin_m:02d}", f"{checkout_h:02d}:{checkout_m:02d}"
        rows.append({
            "사번": emp["사번"], "성명": emp["성명"], "부서": emp["부서"], "직급": emp["직급"],
            "출근": checkin or "-", "퇴근": checkout or "-", "근무시간": work_h, "상태": status,
        })
    return pd.DataFrame(rows)


def generate_leave_history(df_emp: pd.DataFrame, today: date = None, n: int = 40) -> pd.DataFrame:
    """최근 연차 사용 내역 (개별 신청 단위)."""
    if today is None:
        today = date.today()
    active = df_emp[df_emp["재직상태"] == "재직"]
    types = ["연차", "연차", "연차(반차)", "병가", "경조사"]
    status_pool = ["승인", "승인", "승인", "신청"]
    rows = []
    for _ in range(n):
        emp = active.sample(1).iloc[0]
        use_days = random.choice([0.5, 1, 1, 1, 2, 3])
        start = today - timedelta(days=random.randint(0, 45))
        rows.append({
            "사번": emp["사번"], "성명": emp["성명"], "부서": emp["부서"],
            "사용기간": start.strftime("%Y-%m-%d"), "사용일수": use_days,
            "유형": random.choice(types), "상태": random.choice(status_pool),
            "신청일": (start - timedelta(days=random.randint(1, 10))).strftime("%Y-%m-%d"),
        })
    df = pd.DataFrame(rows).sort_values("사용기간", ascending=False).reset_index(drop=True)
    return df


def generate_monthly_leave_trend(df_emp: pd.DataFrame, months: int = 6, today: date = None) -> pd.DataFrame:
    if today is None:
        today = date.today()
    total_granted = int(df_emp[df_emp["재직상태"] == "재직"]["연차발생일수"].sum())
    rows = []
    cum_rate = 32.0
    for i in range(months - 1, -1, -1):
        m = (pd.Timestamp(today).replace(day=1) - pd.DateOffset(months=i))
        cum_rate += random.uniform(1.5, 3.2)
        used_days = int(total_granted * cum_rate / 100)
        rows.append({"연월": m.strftime("%Y-%m"), "사용률": round(cum_rate, 1), "사용일수": used_days})
    return pd.DataFrame(rows)


def department_budget(df_quota: pd.DataFrame) -> pd.DataFrame:
    """부서별 인건비 예산(월). 데모용으로 정원 기반 산정."""
    budget_per_head = {
        "진료부(의사)": 12000000, "간호부": 4200000, "원무/행정": 3600000,
        "검사/방사선": 3800000, "약제/재무/기타": 4000000,
    }
    rows = []
    for _, r in df_quota.iterrows():
        rows.append({"부서": r["부서"], "예산": int(r["정원"] * budget_per_head.get(r["부서"], 4000000))})
    return pd.DataFrame(rows)


def generate_monthly_performance_trend(months: int = 6, today: date = None) -> pd.DataFrame:
    if today is None:
        today = date.today()
    rows = []
    score = 82.0
    for i in range(months - 1, -1, -1):
        m = (pd.Timestamp(today).replace(day=1) - pd.DateOffset(months=i))
        score += random.uniform(0.3, 1.4)
        rows.append({"연월": m.strftime("%Y-%m"), "평균점수": round(min(score, 95), 1)})
    return pd.DataFrame(rows)


def allowance_breakdown(total_allowance: float) -> pd.DataFrame:
    """제수당 총액을 항목별로 분해 (데모)."""
    shares = {"야간수당": 0.36, "휴일수당": 0.24, "연장근로수당": 0.17, "직책수당": 0.12, "기타수당": 0.11}
    rows = [{"항목": k, "금액": int(total_allowance * v)} for k, v in shares.items()]
    return pd.DataFrame(rows)


def handover_status(n_resigned: int) -> dict:
    if n_resigned == 0:
        return {"완료": 0, "진행중": 0, "미진행": 0}
    완료 = max(int(n_resigned * 0.7), 0)
    진행중 = max(int(n_resigned * 0.2), 0)
    미진행 = max(n_resigned - 완료 - 진행중, 0)
    return {"완료": 완료, "진행중": 진행중, "미진행": 미진행}
