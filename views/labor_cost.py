"""5. 인건비 분석 (레퍼런스 이미지6 레이아웃 반영, Decimal 기반 정밀 계산)"""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import calculations as calc
from utils import report_builder as rb
from utils.state import init_state, save_report_snippet
from utils.styling import inject_global_css, section_header, stat_icon_card, donut_with_center, page_header


def render():
    init_state()
    inject_global_css()

    page_header("💰", "인건비 분석", "인건비 현황과 변동 추이, 부서/항목별 비중을 분석하고 예산 대비 실적을 확인합니다.")

    df = st.session_state["df_employees"]
    df_active = df[df["재직상태"] == "재직"].copy()
    df_trend = st.session_state["df_labor_trend"]
    df_budget = st.session_state["df_budget"]

    with st.expander("💵 매출/예산 정보 입력", expanded=False):
        cA, cB = st.columns(2)
        with cA:
            revenue = st.number_input("당월 매출액(원)", min_value=0,
                                       value=int(st.session_state["monthly_revenue"]), step=1000000, format="%d")
            st.session_state["monthly_revenue"] = revenue
        with cB:
            st.caption("부서별 예산은 샘플 기준 값이 적용되어 있습니다. 필요 시 통계/분석 팀과 협의해 조정하세요.")

    total_labor = int(calc.sum_decimal(df_active["총인건비"]))
    labor_ratio = calc.labor_cost_ratio(total_labor, revenue)
    base_total = int(calc.sum_decimal(df_active["기본급"]))
    allowance_total = int(calc.sum_decimal(df_active["제수당"]))
    ot_total = int(calc.sum_decimal(df_active["초과근무수당"]))
    insurance_total = int(calc.sum_decimal(df_active["사대보험_사업주부담"]))
    total_budget = int(df_budget["예산"].sum())
    budget_diff = total_labor - total_budget
    achieve_rate = calc.ratio_pct(total_labor, total_budget) if total_budget else 0

    tab1, tab2, tab3, tab4 = st.tabs(["💰 인건비 현황", "📦 항목별 분석", "🏢 부서별 분석", "📊 예산 대비 분석"])

    # ================= 인건비 현황 =================
    with tab1:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("인건비 요약")
            comp = pd.DataFrame({
                "항목": ["기본급", "수당", "초과근무수당", "4대보험(사업주)"],
                "금액": [base_total, allowance_total, ot_total, insurance_total],
            })
            fig = donut_with_center(comp["금액"], comp["항목"], f"{total_labor/1e8:.2f}억원", "총 인건비",
                                      colors=["#2563eb", "#16a34a", "#f59e0b", "#7c3aed"], height=250)
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("인건비 추이", "최근 6개월(억원)")
            fig2 = go.Figure(go.Scatter(x=df_trend["연월"], y=df_trend["인건비"] / 1e8, mode="lines+markers",
                                         line=dict(color="#2563eb", width=2), fill="tozeroy",
                                         fillcolor="rgba(37,99,235,0.08)"))
            fig2.update_layout(height=250, margin=dict(l=10, r=10, t=10, b=10), yaxis=dict(title="억원"))
            st.plotly_chart(fig2, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c3:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("예산 대비 실적")
            st.markdown(f"""
                <div style="font-size:12.5px;color:#667085;margin-bottom:4px;">예산</div>
                <div style="font-size:18px;font-weight:800;color:#101828;margin-bottom:10px;">{total_budget/1e8:.2f}억원</div>
                <div style="font-size:12.5px;color:#667085;margin-bottom:4px;">실적</div>
                <div style="font-size:18px;font-weight:800;color:#101828;margin-bottom:10px;">{total_labor/1e8:.2f}억원</div>
                <div style="font-size:12.5px;color:#667085;margin-bottom:4px;">차이</div>
                <div style="font-size:16px;font-weight:800;color:{'#dc2626' if budget_diff>0 else '#16a34a'};margin-bottom:12px;">
                    {'+' if budget_diff>0 else ''}{budget_diff/1e8:.2f}억원
                </div>
                <div style="font-size:12.5px;color:#667085;margin-bottom:4px;">달성률</div>
                <div style="background:#eef1f6;border-radius:8px;height:16px;overflow:hidden;">
                    <div style="background:{'#dc2626' if achieve_rate>105 else '#2563eb'};height:16px;width:{min(achieve_rate,130)}%;"></div>
                </div>
                <div style="font-size:12px;color:#98a2b3;margin-top:4px;">{achieve_rate}%</div>
            """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c4:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("인력 현황")
            regular = int((df_active["고용형태"] == "정규직").sum())
            contract = int((df_active["고용형태"] == "계약직").sum())
            parttime = int((df_active["고용형태"] == "파트타임").sum())
            for label, val, color in [("정규직", regular, "#2563eb"), ("계약직", contract, "#f59e0b"),
                                       ("파트타임", parttime, "#94a3b8"), ("총 인원", len(df_active), "#101828")]:
                st.markdown(f"""<div style="display:flex;justify-content:space-between;padding:8px 2px;border-bottom:1px solid #f0f2f5;">
                        <span style="font-size:13px;color:#475467;">{label}</span>
                        <span style="font-size:14px;font-weight:800;color:{color};">{val}명</span>
                    </div>""", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

    # ================= 항목별 분석 =================
    with tab2:
        c1, c2 = st.columns([1, 1.3])
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("항목별 인건비 현황")
            comp["비중"] = comp["금액"].apply(lambda x: calc.ratio_pct(x, total_labor))
            fig3 = donut_with_center(comp["금액"], comp["항목"], f"{total_labor/1e8:.2f}억원", "총 인건비",
                                       colors=["#2563eb", "#16a34a", "#f59e0b", "#7c3aed"])
            st.plotly_chart(fig3, use_container_width=True)
            comp_show = comp.copy()
            comp_show["금액(만원)"] = comp_show["금액"].apply(calc.format_man_won)
            comp_show["비중"] = comp_show["비중"].astype(str) + "%"
            st.dataframe(comp_show[["항목", "금액(만원)", "비중"]], use_container_width=True, hide_index=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("인건비 변동 추이", "항목별 스택 + 총 인건비 라인")
            # 항목별 6개월 추이를 총액 비율 기준으로 역산(데모)
            item_trend = df_trend.copy()
            for col, share in [("기본급", base_total / max(total_labor, 1)), ("수당", allowance_total / max(total_labor, 1)),
                                ("초과근무수당", ot_total / max(total_labor, 1)), ("4대보험", insurance_total / max(total_labor, 1))]:
                item_trend[col] = item_trend["인건비"] * share
            fig4 = go.Figure()
            for col, color in [("기본급", "#2563eb"), ("수당", "#16a34a"), ("초과근무수당", "#f59e0b"), ("4대보험", "#7c3aed")]:
                fig4.add_bar(x=item_trend["연월"], y=item_trend[col] / 10000, name=col, marker_color=color)
            fig4.add_trace(go.Scatter(x=item_trend["연월"], y=item_trend["인건비"] / 10000, name="총 인건비",
                                       mode="lines+markers", line=dict(color="#101828", width=2)))
            fig4.update_layout(barmode="stack", height=340, margin=dict(l=10, r=10, t=10, b=10),
                                legend=dict(orientation="h", y=1.15), yaxis=dict(title="만원"))
            st.plotly_chart(fig4, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

    # ================= 부서별 분석 =================
    with tab3:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("부서별 인건비 현황")
        dept_detail = df_active.groupby(["부서", "직군"]).agg(
            인원=("사번", "count"), 기본급=("기본급", "sum"), 제수당=("제수당", "sum"),
            초과근무수당=("초과근무수당", "sum"), 총인건비=("총인건비", "sum"),
        ).reset_index()
        dept_detail["1인당인건비"] = dept_detail.apply(lambda r: calc.per_head_cost(r["총인건비"], r["인원"]), axis=1)
        dept_simple = dept_detail.groupby("부서").agg(총인건비=("총인건비", "sum")).reset_index().sort_values("총인건비", ascending=False)
        dept_simple["비중"] = dept_simple["총인건비"].apply(lambda x: calc.ratio_pct(x, total_labor))

        c1, c2 = st.columns([1.4, 1])
        with c1:
            fig5 = go.Figure(go.Bar(x=dept_simple["총인건비"] / 1e8, y=dept_simple["부서"], orientation="h",
                                     marker_color="#3b82f6", text=dept_simple["비중"].astype(str) + "%",
                                     textposition="outside"))
            fig5.update_layout(height=280, margin=dict(l=10, r=40, t=10, b=10), xaxis=dict(title="억원"))
            st.plotly_chart(fig5, use_container_width=True)
        with c2:
            for col in ["기본급", "제수당", "초과근무수당", "총인건비", "1인당인건비"]:
                dept_detail[col + "(만원)"] = dept_detail[col].apply(calc.format_man_won)
            st.dataframe(
                dept_detail[["부서", "직군", "인원", "총인건비(만원)", "1인당인건비(만원)"]],
                use_container_width=True, hide_index=True, height=280,
            )
        st.markdown("</div>", unsafe_allow_html=True)
        dept_detail_html = rb.df_to_html_table(dept_detail[["부서", "직군", "인원", "총인건비(만원)", "1인당인건비(만원)"]])

    # ================= 예산 대비 분석 =================
    with tab4:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("예산 대비 인건비 비교 (부서별)")
        budget_compare = df_budget.merge(dept_simple[["부서", "총인건비"]], on="부서", how="left").fillna(0)
        budget_compare["차이"] = budget_compare["총인건비"] - budget_compare["예산"]
        budget_compare["달성률"] = budget_compare.apply(
            lambda r: calc.ratio_pct(r["총인건비"], r["예산"]) if r["예산"] else 0, axis=1)
        fig6 = go.Figure()
        fig6.add_bar(x=budget_compare["부서"], y=budget_compare["예산"] / 10000, name="예산(만원)", marker_color="#e5e7eb")
        fig6.add_bar(x=budget_compare["부서"], y=budget_compare["총인건비"] / 10000, name="실적(만원)", marker_color="#2563eb")
        fig6.update_layout(barmode="group", height=320, margin=dict(l=10, r=10, t=10, b=10),
                            legend=dict(orientation="h", y=1.12))
        st.plotly_chart(fig6, use_container_width=True)

        show_budget = budget_compare.copy()
        for c in ["예산", "총인건비", "차이"]:
            show_budget[c] = show_budget[c].apply(calc.format_man_won) + "만원"
        show_budget["달성률"] = budget_compare["달성률"].astype(str) + "%"
        st.dataframe(show_budget[["부서", "예산", "총인건비", "차이", "달성률"]], use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

        # ---------- 다음달 예측 ----------
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("인건비 예측", "최근 6개월 선형추세 기반 다음달 예측")
        y = df_trend["인건비"].values
        x = np.arange(len(y))
        if len(y) >= 2:
            coef = np.polyfit(x, y, 1)
            next_val = coef[0] * len(y) + coef[1]
            next_label = pd.Period(pd.Timestamp(df_trend["연월"].iloc[-1]) + pd.DateOffset(months=1), freq="M").strftime("%Y-%m")
            pred_ratio = calc.labor_cost_ratio(next_val, revenue)
        else:
            next_val, pred_ratio, next_label = total_labor, labor_ratio, "-"
        st.info(f"📈 **{next_label}** 예상 인건비: **{calc.format_man_won(next_val)}만원** "
                f"(예상 인건비율 약 {pred_ratio}%, 선형추세 기반 추정치)")
        st.markdown("</div>", unsafe_allow_html=True)

    labor_chart_html = rb.fig_to_html_div(fig6, "예산 대비 인건비 비교 (부서별)")
    labor_highlights = [
        f"현재 인건비율은 {(rb.hl_neg if labor_ratio > 35 else rb.hl)(f'{labor_ratio}%')}이며, "
        f"예산 대비 달성률은 {(rb.hl_neg if achieve_rate>105 else rb.hl)(f'{achieve_rate}%')}입니다.",
        f"다음달({next_label}) 예상 인건비는 {rb.hl(f'{calc.format_man_won(next_val)}만원')}으로 전망됩니다.",
        f"인건비 구성 중 기본급 비중이 {rb.hl(f'{calc.ratio_pct(base_total, total_labor)}%')}로 가장 큽니다.",
    ]
    body_html = f"""
    <p style="font-size:13px;color:#475467;font-weight:600;">인건비 구성: 기본급 {calc.format_man_won(base_total)}만원 ·
    제수당 {calc.format_man_won(allowance_total)}만원 · 초과근무수당 {calc.format_man_won(ot_total)}만원 ·
    4대보험 {calc.format_man_won(insurance_total)}만원</p>
    {dept_detail_html}
    """
    save_report_snippet("labor_cost", "인건비 분석", body_html,
                          highlights=labor_highlights, chart_html=labor_chart_html)
