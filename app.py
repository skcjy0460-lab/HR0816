"""
병원 인력관리시스템 (Hospital HR Management System)
- 부서별 인력 현황 / 근무·스케줄 관리 / 계약·연차 관리 / 입사·퇴직 관리 / 인건비 분석 / 직무·성과 관리
- HTML 통합 보고서 저장 기능 포함
- 개발: Streamlit + Plotly + (선택)Google Gemini API
"""
import sys
from pathlib import Path

import streamlit as st

# 로컬 패키지 우선 참조 (Streamlit Cloud 환경에서의 섀도잉 이슈 방지)
sys.path.insert(0, str(Path(__file__).parent))

from utils.state import init_state  # noqa: E402
from utils.styling import inject_global_css, sidebar_logo  # noqa: E402
from views import (  # noqa: E402
    dashboard, department, schedule, contract_leave,
    hiring_retirement, labor_cost, performance, payroll, report_page,
)

st.set_page_config(
    page_title="MEDIUM GUIDE | 인력관리시스템",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_state()
inject_global_css()

with st.sidebar:
    sidebar_logo()

    mode = st.radio("데이터 소스", ["샘플 데이터로 체험", "업로드 데이터 사용"],
                     index=0 if st.session_state["data_mode"] == "샘플 데이터" else 1)
    st.session_state["data_mode"] = "샘플 데이터" if mode == "샘플 데이터로 체험" else "업로드 데이터"
    st.caption("※ 실 데이터는 각 화면의 '데이터 업로드' 영역에서 반영하세요.")
    st.divider()

pg = st.navigation(
    {
        "개요": [
            st.Page(dashboard.render, title="경영 대시보드", icon="📊", default=True, url_path="dashboard"),
        ],
        "인력관리": [
            st.Page(department.render, title="부서별 인력 현황", icon="🏢", url_path="department"),
            st.Page(schedule.render, title="근무/스케줄 관리", icon="🗓️", url_path="schedule"),
            st.Page(payroll.render, title="급여/수당 분석", icon="💳", url_path="payroll"),
            st.Page(contract_leave.render, title="계약/연차 관리", icon="📄", url_path="contract_leave"),
            st.Page(hiring_retirement.render, title="퇴직/입사 관리", icon="🔄", url_path="hiring_retirement"),
            st.Page(labor_cost.render, title="인건비 분석", icon="💰", url_path="labor_cost"),
            st.Page(performance.render, title="직무/성과 관리", icon="🎯", url_path="performance"),
        ],
        "보고서": [
            st.Page(report_page.render, title="HTML 보고서 생성/저장", icon="📑", url_path="report"),
        ],
    }
)
pg.run()

with st.sidebar:
    st.divider()
    st.caption("© MEDIUM GUIDE · 병원 인력관리시스템 v1.0")
