"""엑셀/CSV 업로드 및 템플릿 다운로드 유틸리티."""
import io

import pandas as pd
import streamlit as st

EMP_COLUMNS = [
    "사번", "성명", "부서", "직군", "직급", "고용형태", "성별", "생년월일", "입사일", "퇴사일",
    "재직상태", "퇴사사유", "기본급", "제수당", "초과근무시간", "초과근무수당",
    "사대보험_사업주부담", "총인건비", "계약시작일", "계약종료일", "근무형태",
    "연차발생일수", "연차사용일수", "법정의무교육이수", "성과등급",
    "평가점수", "목표수립여부", "목표달성률",
]

SCHEDULE_COLUMNS = ["날짜", "사번", "성명", "부서", "직군", "근무유형", "근무시간"]

DATE_COLS_EMP = ["생년월일", "입사일", "퇴사일", "계약시작일", "계약종료일"]


def make_employee_template_bytes() -> bytes:
    example = pd.DataFrame([{
        "사번": "EMP1001", "성명": "홍길동", "부서": "간호부", "직군": "간호사", "직급": "간호사",
        "고용형태": "정규직", "성별": "여", "생년월일": "1992-03-15", "입사일": "2021-05-01",
        "퇴사일": "", "재직상태": "재직", "퇴사사유": "해당없음",
        "기본급": 3200000, "제수당": 350000, "초과근무시간": 12.5, "초과근무수당": 280000,
        "사대보험_사업주부담": 355000, "총인건비": 4185000,
        "계약시작일": "2021-05-01", "계약종료일": "", "근무형태": "3교대",
        "연차발생일수": 15, "연차사용일수": 6, "법정의무교육이수": "이수", "성과등급": "A",
        "평가점수": 88.5, "목표수립여부": "완료", "목표달성률": 91.2,
    }])
    example = example[EMP_COLUMNS]
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        example.to_excel(writer, index=False, sheet_name="직원마스터")
    return buf.getvalue()


def make_schedule_template_bytes() -> bytes:
    example = pd.DataFrame([{
        "날짜": "2026-07-01", "사번": "EMP1001", "성명": "홍길동", "부서": "간호부",
        "직군": "간호사", "근무유형": "주간", "근무시간": 8,
    }])
    example = example[SCHEDULE_COLUMNS]
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        example.to_excel(writer, index=False, sheet_name="스케줄")
    return buf.getvalue()


def read_uploaded_table(uploaded_file) -> pd.DataFrame:
    name = uploaded_file.name.lower()
    if name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
    return df


def validate_employee_df(df: pd.DataFrame):
    missing = [c for c in EMP_COLUMNS if c not in df.columns]
    if missing:
        return False, f"필수 컬럼 누락: {', '.join(missing)}"
    for c in DATE_COLS_EMP:
        df[c] = pd.to_datetime(df[c], errors="coerce")
    numeric_cols = ["기본급", "제수당", "초과근무시간", "초과근무수당", "사대보험_사업주부담",
                     "총인건비", "연차발생일수", "연차사용일수", "평가점수", "목표달성률"]
    for c in numeric_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    return True, df


def validate_schedule_df(df: pd.DataFrame):
    missing = [c for c in SCHEDULE_COLUMNS if c not in df.columns]
    if missing:
        return False, f"필수 컬럼 누락: {', '.join(missing)}"
    df["날짜"] = pd.to_datetime(df["날짜"], errors="coerce")
    df["근무시간"] = pd.to_numeric(df["근무시간"], errors="coerce").fillna(0)
    return True, df


def upload_widget(label: str, key: str):
    return st.file_uploader(label, type=["xlsx", "xls", "csv"], key=key)
