"""경영 대시보드: 인력 현황 전체 요약 (레퍼런스 이미지 레이아웃 반영)."""
from datetime import date

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import calculations as calc
from utils import report_builder as rb
from utils.ai_insight import generate_ai_insights
from utils.state import init_state, save_report_snippet
from utils.styling import (
    inject_global_css, section_header, stat_icon_card, alert_item, donut_with_center, page_header,
)


def render():
    init_state()
    inject_global_css()

    df = st.session_state["df_employees"]
    df_active = df[df["재직상태"] == "재직"].copy()
    df_quota = st.session_state["df_quota"]
    df_trend = st.session_state["df_labor_trend"]
    revenue = st.session_state["monthly_revenue"]
    today = pd.Timestamp(date.today())

    page_header("📊", "인력관리 대시보드", f"병원 인력 운영의 효율성과 생산성을 한눈에 관리하세요 · 데이터 소스: {st.session_state['data_mode']}",
                right_label="기준일", right_value=today.strftime("%Y-%m-%d"))

    # ---------- 기본 집계 ----------
    total_headcount = len(df_active)
    regular = int((df_active["고용형태"] == "정규직").sum())
    contract = int((df_active["고용형태"] == "계약직").sum())
    parttime = int((df_active["고용형태"] == "파트타임").sum())

    total_labor = df_active["총인건비"].sum()
    labor_ratio = calc.labor_cost_ratio(total_labor, revenue)
    labor_ratio_prev = df_trend.iloc[-2]["인건비율"] if len(df_trend) >= 2 else labor_ratio
    ratio_delta = round(labor_ratio - labor_ratio_prev, 1)
    labor_prev_amt = df_trend.iloc[-2]["인건비"] if len(df_trend) >= 2 else total_labor
    labor_delta_pct = calc.ratio_pct(total_labor - labor_prev_amt, labor_prev_amt) if labor_prev_amt else 0

    hires_last_month = len(df[df["입사일"] >= today - pd.DateOffset(months=1)])
    resigns_last_month = len(df[(df["재직상태"] == "퇴직") & (df["퇴사일"] >= today - pd.DateOffset(months=1))])
    head_delta = hires_last_month - resigns_last_month

    # ---------- KPI 카드 (6개, 아이콘형) ----------
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        stat_icon_card("👥", "blue", "전체 직원 수", f"{total_headcount}", "명",
                        delta=f"전월 대비 {head_delta:+d}명", delta_dir="up" if head_delta > 0 else ("down" if head_delta < 0 else "flat"))
    with c2:
        stat_icon_card("🧑‍⚕️", "green", "정규직", f"{regular}", "명",
                        delta=f"{calc.ratio_pct(regular, total_headcount)}%", delta_dir="flat")
    with c3:
        stat_icon_card("📋", "orange", "계약직", f"{contract}", "명",
                        delta=f"{calc.ratio_pct(contract, total_headcount)}%", delta_dir="flat")
    with c4:
        stat_icon_card("🧩", "purple", "파트/기타", f"{parttime}", "명",
                        delta=f"{calc.ratio_pct(parttime, total_headcount)}%", delta_dir="flat")
    with c5:
        stat_icon_card("💰", "red", "인건비 총액", f"{total_labor/1e8:.2f}", "억원",
                        delta=f"전월 대비 {labor_delta_pct:+.1f}%", delta_dir="up" if labor_delta_pct > 0 else "down")
    with c6:
        stat_icon_card("🥧", "teal", "인건비율", f"{labor_ratio}", "%",
                        delta=f"전월 대비 {ratio_delta:+.1f}%p", delta_dir="up" if ratio_delta > 0 else ("down" if ratio_delta < 0 else "flat"))

    st.write("")

    # ---------- 인력현황요약 + 주요알림 ----------
    left, right = st.columns([1.7, 1])
    with left:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("인력 현황 요약")
        cc1, cc2 = st.columns(2)
        with cc1:
            st.markdown("**직군별 현황**")
            job_stat = df_active.groupby("직군").size().reset_index(name="인원").sort_values("인원", ascending=False)
            fig_job = donut_with_center(job_stat["인원"], job_stat["직군"], f"{total_headcount}명", "전체",
                                          colors=["#2563eb", "#16a34a", "#f59e0b", "#7c3aed", "#94a3b8"])
            st.plotly_chart(fig_job, use_container_width=True)
        with cc2:
            st.markdown("**고용형태별 현황**")
            emp_stat = df_active.groupby("고용형태").size().reset_index(name="인원").sort_values("인원")
            fig_type = go.Figure(go.Bar(
                x=emp_stat["인원"], y=emp_stat["고용형태"], orientation="h",
                marker_color="#3b82f6", text=emp_stat["인원"].astype(str) + "명", textposition="outside",
            ))
            fig_type.update_layout(height=280, margin=dict(l=10, r=30, t=10, b=10),
                                    xaxis=dict(title=""), plot_bgcolor="white")
            st.plotly_chart(fig_type, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("주요 알림")
        contract_df = df_active[df_active["계약종료일"].notna()].copy()
        contract_df["잔여일수"] = (contract_df["계약종료일"] - today).dt.days
        n_contract_soon = int(((contract_df["잔여일수"] >= 0) & (contract_df["잔여일수"] <= 30)).sum())
        n_edu_pending = int((df_active["법정의무교육이수"] != "이수").sum())
        n_onboarding = int(((today - df_active["입사일"]).dt.days <= 90).sum())
        n_leave_low = int((df_active["연차사용일수"] / df_active["연차발생일수"].replace(0, 1) < 0.3).sum())

        alert_item("⚠️", "amber", "계약 만료 예정", f"{n_contract_soon}명의 계약이 30일 이내 만료 예정입니다.", n_contract_soon)
        alert_item("🎓", "red", "법정의무교육 미이수", f"{n_edu_pending}명이 교육을 이수하지 않았습니다.", n_edu_pending)
        alert_item("👤", "blue", "신규입사 적응관리", f"입사 90일 이내 인원이 {n_onboarding}명 있습니다.", n_onboarding)
        alert_item("🌴", "green", "연차 소진 저조", f"연차 사용률 30% 미만 인원이 {n_leave_low}명 있습니다.", n_leave_low)
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------- 인건비 분석 + 입퇴사 현황 + 인건비 비중 ----------
    c1, c2, c3 = st.columns([1.1, 1.1, 0.9])
    with c1:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("인건비 분석", "최근 6개월")
        fig = go.Figure()
        fig.add_bar(x=df_trend["연월"], y=df_trend["인건비"] / 1e8, name="인건비(억원)",
                    marker_color="#93c5fd", yaxis="y1")
        fig.add_trace(go.Scatter(x=df_trend["연월"], y=df_trend["인건비율"], name="인건비율(%)",
                                  mode="lines+markers", line=dict(color="#16a34a", width=2), yaxis="y2"))
        fig.update_layout(
            height=290, margin=dict(l=10, r=10, t=10, b=10),
            yaxis=dict(title="억원"), yaxis2=dict(title="%", overlaying="y", side="right", showgrid=False),
            legend=dict(orientation="h", y=1.15), plot_bgcolor="white",
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("입·퇴사 현황", "최근 6개월")
        months = pd.date_range(today - pd.DateOffset(months=5), today, freq="MS").strftime("%Y-%m")
        hires_m = df.copy()
        hires_m["연월"] = hires_m["입사일"].dt.strftime("%Y-%m")
        resigns_m = df[df["재직상태"] == "퇴직"].copy()
        resigns_m["연월"] = resigns_m["퇴사일"].dt.strftime("%Y-%m")
        h_cnt = hires_m.groupby("연월").size().reindex(months, fill_value=0)
        r_cnt = resigns_m.groupby("연월").size().reindex(months, fill_value=0)
        fig_hr = go.Figure()
        fig_hr.add_bar(x=months, y=h_cnt.values, name="입사", marker_color="#2563eb")
        fig_hr.add_bar(x=months, y=r_cnt.values, name="퇴사", marker_color="#16a34a")
        fig_hr.update_layout(barmode="group", height=290, margin=dict(l=10, r=10, t=10, b=10),
                              legend=dict(orientation="h", y=1.15), plot_bgcolor="white")
        st.plotly_chart(fig_hr, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c3:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("인건비 비중 분석")
        dept_cost = df_active.groupby("부서")["총인건비"].sum().reset_index().sort_values("총인건비", ascending=False)
        fig_pie = donut_with_center(
            dept_cost["총인건비"], dept_cost["부서"], f"{total_labor/1e8:.2f}억원", "총 인건비",
            colors=["#2563eb", "#16a34a", "#f59e0b", "#7c3aed", "#94a3b8"], height=290,
        )
        st.plotly_chart(fig_pie, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------- AI 인력 인사이트 ----------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    section_header("🤖 AI 인력 인사이트")
    with st.expander("Gemini API 키 설정 (선택)", expanded=False):
        st.text_input("Google Gemini API Key", type="password", key="gemini_api_key",
                       help="입력하지 않으면 규칙기반 분석으로 자동 제공됩니다.")
    dept_stat_full = df_active.groupby("부서").agg(현재=("사번", "count")).reset_index()
    dept_stat_full = df_quota.merge(dept_stat_full, on="부서", how="left").fillna(0)
    understaffed = dept_stat_full[dept_stat_full["현재"] < dept_stat_full["정원"]]["부서"].tolist()
    resigned_recent = df[(df["재직상태"] == "퇴직") & (df["퇴사일"] >= today - pd.DateOffset(months=3))]
    avg_headcount = total_headcount + len(resigned_recent) / 2
    turnover = calc.annualized_turnover_rate(len(resigned_recent), avg_headcount, 3)
    avg_overtime = round(df_active["초과근무시간"].mean(), 1) if total_headcount else 0.0
    usage_rate = calc.leave_usage_rate(df_active["연차사용일수"].sum(), df_active["연차발생일수"].sum())

    stats_summary = {
        "labor_cost_ratio": labor_ratio, "labor_cost_ratio_delta": ratio_delta, "turnover_rate": turnover,
        "understaffed_departments": understaffed, "leave_usage_rate": usage_rate,
        "avg_overtime_hours": avg_overtime, "total_headcount": total_headcount,
    }
    insights = generate_ai_insights(stats_summary, st.session_state["gemini_api_key"] or None)
    ic1, ic2 = st.columns(2)
    level_class = {"danger": "badge-danger", "warn": "badge-warn", "ok": "badge-ok", "info": "badge-info"}
    for idx, ins in enumerate(insights):
        target = ic1 if idx % 2 == 0 else ic2
        with target:
            st.markdown(
                f"""<div class="ai-box">
                        <div class="ai-box-title">
                            <span class="{level_class.get(ins['level'],'badge-info')}">{ins['level'].upper()}</span>
                            &nbsp;{ins['title']}
                        </div>
                        <div class="ai-box-body">{ins['body']}</div>
                    </div>""",
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

    # ---------- 직원 목록 ----------
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    section_header(f"직원 목록 (전체 {len(df)}명)")
    fc1, fc2, fc3, fc4 = st.columns([1, 1, 1, 1.4])
    with fc1:
        f_dept = st.selectbox("부서", ["전체 부서"] + sorted(df["부서"].unique().tolist()))
    with fc2:
        f_job = st.selectbox("직군", ["전체 직군"] + sorted(df["직군"].unique().tolist()))
    with fc3:
        f_status = st.selectbox("재직 상태", ["전체", "재직", "퇴직"])
    with fc4:
        f_query = st.text_input("이름/사번 검색", placeholder="이름 또는 사번을 입력하세요")

    view = df.copy()
    if f_dept != "전체 부서":
        view = view[view["부서"] == f_dept]
    if f_job != "전체 직군":
        view = view[view["직군"] == f_job]
    if f_status != "전체":
        view = view[view["재직상태"] == f_status]
    if f_query:
        view = view[view["성명"].str.contains(f_query, na=False) | view["사번"].str.contains(f_query, na=False)]

    page_size = st.selectbox("표시 개수", [10, 20, 50], index=0, key="dash_page_size", label_visibility="collapsed")
    total_rows = len(view)
    total_pages = max((total_rows - 1) // page_size + 1, 1)
    if "dash_page_num" not in st.session_state:
        st.session_state["dash_page_num"] = 1
    st.session_state["dash_page_num"] = min(st.session_state["dash_page_num"], total_pages)

    view_disp = view.copy()
    view_disp["입사일"] = view_disp["입사일"].dt.strftime("%Y-%m-%d")
    view_disp["계약만료일"] = view_disp["계약종료일"].dt.strftime("%Y-%m-%d").fillna("-")
    start_idx = (st.session_state["dash_page_num"] - 1) * page_size
    page_df = view_disp.iloc[start_idx:start_idx + page_size][
        ["사번", "성명", "부서", "직군", "직급", "근무형태", "입사일", "재직상태", "계약만료일", "연락처"]
    ]
    st.dataframe(page_df, use_container_width=True, hide_index=True)

    nav1, nav2, nav3 = st.columns([1, 2, 1])
    with nav1:
        if st.button("◀ 이전", disabled=st.session_state["dash_page_num"] <= 1):
            st.session_state["dash_page_num"] -= 1
            st.rerun()
    with nav2:
        st.markdown(f"<div style='text-align:center;color:#667085;font-size:13px;padding-top:6px;'>"
                    f"전체 {total_rows}명 · {st.session_state['dash_page_num']} / {total_pages} 페이지</div>", unsafe_allow_html=True)
    with nav3:
        if st.button("다음 ▶", disabled=st.session_state["dash_page_num"] >= total_pages):
            st.session_state["dash_page_num"] += 1
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    # ---------- 보고서 스니펫 저장 ----------
    kpi_html_list = [
        {"label": "전체 직원 수", "value": f"{total_headcount}", "unit": "명"},
        {"label": "정규직", "value": f"{regular}", "unit": "명"},
        {"label": "인건비 총액", "value": f"{total_labor/1e8:.2f}", "unit": "억원"},
        {"label": "인건비율(매출대비)", "value": f"{labor_ratio}", "unit": "%",
         "tone": "danger" if labor_ratio > 35 else ("warn" if labor_ratio > 32 else "ok")},
        {"label": "이직률(연환산)", "value": f"{turnover}", "unit": "%",
         "tone": "danger" if turnover > 15 else ("warn" if turnover > 8 else "ok")},
    ]
    exec_highlights = [
        f"전체 재직 인원은 {rb.hl(f'{total_headcount}명')}(정규직 {rb.hl(f'{regular}명')}·계약직 {rb.hl(f'{contract}명')}·파트/기타 {rb.hl(f'{parttime}명')})이며, "
        f"월 인건비 총액은 {rb.hl(f'{total_labor/1e8:.2f}억원')}(매출대비 {rb.hl(f'{labor_ratio}%')})입니다.",
        f"연환산 이직률은 {(rb.hl_neg if turnover > 15 else rb.hl_pos)(f'{turnover}%')}로 "
        + ("업계 평균 대비 높은 수준이니 원인 분석이 필요합니다." if turnover > 15 else "안정적인 수준입니다."),
    ]
    if understaffed:
        exec_highlights.append(f"{rb.hl_neg(', '.join(understaffed))} 부서가 정원 대비 인력이 부족한 상태입니다.")
    exec_highlights.append(f"연차 사용률은 {rb.hl(f'{usage_rate:.0f}%')}이며, 미사용자(30% 미만)는 {rb.hl(f'{n_leave_low}명')}입니다.")

    dashboard_chart_html = rb.fig_to_html_div(fig, "인건비 추이 및 인건비율 (최근 6개월)")
    dept_table_html = rb.df_to_html_table(dept_cost.rename(columns={"총인건비": "인건비"}).assign(
        인건비=lambda d: d["인건비"].apply(calc.format_man_won) + "만원"))
    body_html = f"""
    <p style="font-size:13px;color:#475467;font-weight:600;margin-bottom:8px;">부서별 인건비 현황</p>
    {dept_table_html}
    <p style="font-size:13px;color:#475467;font-weight:600;margin-top:16px;margin-bottom:8px;">AI 인력 인사이트</p>
    {rb.build_insight_block(insights)}
    """
    save_report_snippet("dashboard", "경영 대시보드 요약", body_html,
                          highlights=exec_highlights[:3], chart_html=dashboard_chart_html)
    st.session_state["dashboard_kpis"] = kpi_html_list
    st.session_state["dashboard_exec_highlights"] = exec_highlights
