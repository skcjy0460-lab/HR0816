"""통합 HTML 보고서 생성 및 저장 (프리미엄 디자인)"""
from datetime import datetime

import streamlit as st

from utils import report_builder as rb
from utils.state import init_state
from utils.styling import inject_global_css, section_header, page_header
from views import (
    dashboard, department, schedule, contract_leave,
    hiring_retirement, labor_cost, performance, payroll,
)

PAGE_LABELS = {
    "dashboard": "경영 대시보드 요약",
    "department": "부서별 인력 현황",
    "schedule": "근무/스케줄 현황",
    "payroll": "급여/수당 분석",
    "contract_leave": "계약/연차 관리 현황",
    "hiring_retirement": "입사/퇴직 관리 현황",
    "labor_cost": "인건비 분석",
    "performance": "직무/성과 관리 현황",
}

PAGE_RENDERERS = {
    "dashboard": dashboard.render,
    "department": department.render,
    "schedule": schedule.render,
    "payroll": payroll.render,
    "contract_leave": contract_leave.render,
    "hiring_retirement": hiring_retirement.render,
    "labor_cost": labor_cost.render,
    "performance": performance.render,
}


def render():
    init_state()
    inject_global_css()

    page_header("📑", "HTML 보고서 생성/저장", "표지·경영진 요약·실제 차트·핵심 강조 문구까지 포함된 프리미엄 리포트를 생성합니다.")

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    section_header("① 데이터 수집", "버튼을 누르면 전체 화면의 최신 데이터를 자동으로 취합합니다.")
    c1, c2 = st.columns([1, 2])
    with c1:
        collect = st.button("🔄 전체 데이터 자동 수집", type="primary", use_container_width=True)
    with c2:
        st.caption("※ 화면을 직접 방문해도 방문한 화면 데이터는 자동으로 최신화됩니다.")
    st.markdown("</div>", unsafe_allow_html=True)

    if collect:
        with st.expander("데이터 수집 로그(자동 실행 결과)", expanded=False):
            for key, fn in PAGE_RENDERERS.items():
                st.markdown(f"**- {PAGE_LABELS[key]} 계산 중...**")
                fn()
        st.success("전체 화면 데이터 수집이 완료되었습니다. 아래에서 보고서를 생성하세요.")

    snippets = st.session_state.get("report_snippets", {})
    if not snippets:
        st.warning("아직 수집된 데이터가 없습니다. 위의 **[전체 데이터 자동 수집]** 버튼을 눌러주세요.")

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    section_header("② 보고서 기본 정보")
    c1, c2 = st.columns(2)
    with c1:
        report_title = st.text_input("보고서 제목", value="병원 인력관리 종합 보고서")
    with c2:
        period_label = st.text_input("대상 기간", value=st.session_state["report_period_label"])
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    section_header("③ 포함할 섹션 선택")
    available_keys = [k for k in PAGE_LABELS if k in snippets]
    selected = st.multiselect(
        "보고서에 포함할 항목 (표지·경영진요약은 자동 포함)",
        options=list(PAGE_LABELS.keys()),
        default=available_keys,
        format_func=lambda k: PAGE_LABELS[k] + ("" if k in snippets else " (데이터 없음 · 자동수집 필요)"),
    )
    st.markdown("</div>", unsafe_allow_html=True)

    kpi_list = st.session_state.get("dashboard_kpis", [])
    exec_highlights = st.session_state.get("dashboard_exec_highlights", [])

    sections = []
    for key in selected:
        if key in snippets:
            s = snippets[key]
            sections.append({
                "heading": s["heading"],
                "body_html": s["body_html"],
                "highlights": s.get("highlights", []),
                "chart_html": s.get("chart_html", ""),
            })

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    section_header("④ 보고서 미리보기 및 저장")

    if sections:
        html_report = rb.build_report(
            title=report_title, period_label=period_label, kpi_list=kpi_list, sections=sections,
            generated_by="MEDIUM GUIDE 인력관리시스템", exec_highlights=exec_highlights,
        )
        st.components.v1.html(html_report, height=750, scrolling=True)

        fname = f"인력관리_프리미엄보고서_{datetime.now().strftime('%Y%m%d_%H%M')}.html"
        st.download_button(
            "💾 프리미엄 HTML 보고서 저장(다운로드)",
            data=html_report.encode("utf-8"),
            file_name=fname,
            mime="text/html",
            type="primary",
            use_container_width=True,
        )
        st.caption("다운로드한 HTML 파일은 웹브라우저에서 열람하거나, 브라우저의 '인쇄 → PDF로 저장' 기능으로 PDF 변환도 가능합니다. "
                   "차트는 클릭/확대 등 인터랙션이 가능한 형태로 그대로 포함됩니다.")
    else:
        st.info("포함할 섹션을 1개 이상 선택해주세요. 데이터가 없다면 위의 자동 수집 버튼을 먼저 눌러주세요.")
    st.markdown("</div>", unsafe_allow_html=True)
