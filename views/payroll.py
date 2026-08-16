"""7. 급여/수당 분석 (레퍼런스 이미지3 레이아웃 반영, 통계/분석 전용)"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import calculations as calc
from utils import sample_data as sd
from utils import report_builder as rb
from utils.state import init_state, save_report_snippet
from utils.styling import inject_global_css, section_header, stat_icon_card, donut_with_center, page_header


def render():
    init_state()
    inject_global_css()

    page_header("💳", "급여/수당 분석", "급여 지급 현황과 수당 구성을 분석합니다 · 통계 조회 전용 화면입니다.")

    df = st.session_state["df_employees"]
    df_active = df[df["재직상태"] == "재직"].copy()
    df_trend = st.session_state["df_labor_trend"]

    base_total = int(calc.sum_decimal(df_active["기본급"]))
    allowance_total = int(calc.sum_decimal(df_active["제수당"]))
    ot_total = int(calc.sum_decimal(df_active["초과근무수당"]))
    insurance_total = int(calc.sum_decimal(df_active["사대보험_사업주부담"]))
    gross_total = base_total + allowance_total + ot_total
    deduction_est = int(gross_total * 0.088)  # 4대보험 근로자부담+세금 개략 추정(데모)
    net_total = gross_total - deduction_est
    avg_pay = calc.per_head_cost(gross_total, len(df_active))

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        stat_icon_card("👤", "blue", "지급 인원", f"{len(df_active)}", "명")
    with c2:
        stat_icon_card("💵", "green", "지급액(실지급 기준)", f"{net_total:,.0f}", "원")
    with c3:
        stat_icon_card("👛", "purple", "평균 급여", f"{avg_pay:,.0f}", "원")
    with c4:
        stat_icon_card("⭐", "amber", "총 수당", f"{allowance_total:,.0f}", "원")

    st.write("")
    c1, c2 = st.columns([1, 1.3])
    with c1:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("급여 항목 요약")
        comp = pd.DataFrame({
            "항목": ["기본급", "기타수당", "초과근무수당", "공제액(추정)"],
            "금액": [base_total, allowance_total, ot_total, -deduction_est],
        })
        pie_df = comp[comp["금액"] > 0]
        fig = donut_with_center(pie_df["금액"], pie_df["항목"], f"{gross_total:,.0f}", "총 지급액(원, 세전)",
                                  colors=["#2563eb", "#f59e0b", "#16a34a"])
        st.plotly_chart(fig, use_container_width=True)
        comp_show = comp.copy()
        comp_show["비중"] = comp_show["금액"].apply(lambda x: calc.ratio_pct(abs(x), gross_total))
        comp_show["금액"] = comp_show["금액"].apply(lambda x: f"{x:,.0f}원")
        comp_show["비중"] = comp_show["비중"].astype(str) + "%"
        st.dataframe(comp_show, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("급여 지급 현황", "최근 6개월 (지급액 / 수당 추정 비교)")
        pay_trend = df_trend.copy()
        pay_trend["지급액"] = pay_trend["인건비"] * (gross_total / max(base_total + allowance_total + ot_total + insurance_total, 1))
        pay_trend["수당"] = pay_trend["지급액"] * calc.ratio_pct(allowance_total, gross_total) / 100
        fig2 = go.Figure()
        fig2.add_bar(x=pay_trend["연월"], y=pay_trend["지급액"] / 1e8, name="지급액(억원)", marker_color="#2563eb")
        fig2.add_bar(x=pay_trend["연월"], y=pay_trend["수당"] / 1e8, name="수당(억원)", marker_color="#16a34a")
        fig2.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=1.12))
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    c3, c4 = st.columns([1.5, 1])
    with c3:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("부서별 급여 현황")
        dept_pay = df_active.groupby("부서").agg(
            인원=("사번", "count"), 기본급=("기본급", "sum"), 제수당=("제수당", "sum"), 초과근무수당=("초과근무수당", "sum"),
        ).reset_index()
        dept_pay["총지급액"] = dept_pay["기본급"] + dept_pay["제수당"] + dept_pay["초과근무수당"]
        dept_pay["평균급여"] = dept_pay.apply(lambda r: calc.per_head_cost(r["총지급액"], r["인원"]), axis=1)
        show = dept_pay.copy()
        for c in ["기본급", "제수당", "초과근무수당", "총지급액", "평균급여"]:
            show[c] = show[c].apply(lambda x: f"{x:,.0f}원")
        st.dataframe(show, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c4:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("주요 수당 항목")
        allw_df = sd.allowance_breakdown(allowance_total).sort_values("금액", ascending=False)
        for _, r in allw_df.iterrows():
            st.markdown(
                f"""<div style="display:flex;justify-content:space-between;padding:8px 2px;border-bottom:1px solid #f0f2f5;">
                        <span style="font-size:13px;color:#475467;">{r['항목']}</span>
                        <span style="font-size:13px;font-weight:700;color:#101828;">{r['금액']:,.0f}원</span>
                    </div>""",
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    section_header("월별 급여 지급 이력 (최근 6개월, 추정치)")
    hist = pay_trend.copy()
    hist["공제액(추정)"] = hist["지급액"] * 0.088
    hist["실지급액"] = hist["지급액"] - hist["공제액(추정)"]
    hist_show = hist[["연월", "지급액", "공제액(추정)", "실지급액"]].copy()
    for c in ["지급액", "공제액(추정)", "실지급액"]:
        hist_show[c] = hist_show[c].apply(lambda x: f"{x:,.0f}원")
    st.dataframe(hist_show, use_container_width=True, hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)

    payroll_chart_html = rb.fig_to_html_div(fig2, "급여 지급 현황 (최근 6개월)")
    payroll_highlights = [
        f"세전 총 지급액은 {rb.hl(f'{gross_total:,.0f}원')}이며, 1인당 평균 급여는 {rb.hl(f'{avg_pay:,.0f}원')}입니다.",
        f"기본급 비중은 {rb.hl(f'{calc.ratio_pct(base_total, gross_total)}%')}, 수당 비중은 "
        f"{rb.hl(f'{calc.ratio_pct(allowance_total, gross_total)}%')}입니다.",
    ]
    body_html = f"""
    <p style="font-size:13px;color:#475467;font-weight:600;">부서별 급여 현황</p>
    {rb.df_to_html_table(show)}
    """
    save_report_snippet("payroll", "급여/수당 분석", body_html,
                          highlights=payroll_highlights, chart_html=payroll_chart_html)
