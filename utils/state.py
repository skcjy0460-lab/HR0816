"""세션 상태 초기화 모듈. 모든 페이지가 공통으로 사용하는 데이터셋을 관리한다."""
from datetime import date

import streamlit as st

from utils import sample_data as sd


def init_state():
    if "data_mode" not in st.session_state:
        st.session_state["data_mode"] = "샘플 데이터"  # or "업로드 데이터"

    if "df_employees" not in st.session_state:
        st.session_state["df_employees"] = sd.generate_employee_master()

    if "df_schedule" not in st.session_state:
        st.session_state["df_schedule"] = sd.generate_schedule(st.session_state["df_employees"])

    if "df_labor_trend" not in st.session_state:
        st.session_state["df_labor_trend"] = sd.generate_monthly_labor_trend(st.session_state["df_employees"])

    if "df_quota" not in st.session_state:
        st.session_state["df_quota"] = sd.department_quota()

    if "df_attendance" not in st.session_state:
        st.session_state["df_attendance"] = sd.generate_today_attendance(st.session_state["df_employees"])

    if "df_leave_history" not in st.session_state:
        st.session_state["df_leave_history"] = sd.generate_leave_history(st.session_state["df_employees"])

    if "df_leave_trend" not in st.session_state:
        st.session_state["df_leave_trend"] = sd.generate_monthly_leave_trend(st.session_state["df_employees"])

    if "df_budget" not in st.session_state:
        st.session_state["df_budget"] = sd.department_budget(st.session_state["df_quota"])

    if "df_perf_trend" not in st.session_state:
        st.session_state["df_perf_trend"] = sd.generate_monthly_performance_trend()

    if "monthly_revenue" not in st.session_state:
        last_row = st.session_state["df_labor_trend"].iloc[-1]
        st.session_state["monthly_revenue"] = int(last_row["매출액"])

    if "gemini_api_key" not in st.session_state:
        st.session_state["gemini_api_key"] = ""

    if "report_snippets" not in st.session_state:
        st.session_state["report_snippets"] = {}  # {page_key: {"heading":..,"body_html":..}}

    if "report_period_label" not in st.session_state:
        today = date.today()
        st.session_state["report_period_label"] = today.strftime("%Y년 %m월")


def get_active_df():
    df = st.session_state["df_employees"]
    return df[df["재직상태"] == "재직"].copy()


def save_report_snippet(page_key: str, heading: str, body_html: str,
                         highlights=None, chart_html: str = ""):
    """페이지별 보고서 스니펫 저장.
    highlights: 핵심 강조 문장 리스트(HTML <strong> 포함 가능)
    chart_html: report_builder.fig_to_html_div()로 생성한 차트 블록
    """
    st.session_state["report_snippets"][page_key] = {
        "heading": heading,
        "body_html": body_html,
        "highlights": highlights or [],
        "chart_html": chart_html or "",
    }
