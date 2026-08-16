"""4. 퇴직/입사 관리 (레퍼런스 이미지5 레이아웃 반영)"""
from datetime import date

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import calculations as calc
from utils import sample_data as sd
from utils import report_builder as rb
from utils.state import init_state, save_report_snippet
from utils.styling import inject_global_css, section_header, stat_icon_card, alert_item, donut_with_center, step_progress, page_header


def render():
    init_state()
    inject_global_css()

    page_header("🔄", "퇴직/입사 관리", "입사부터 퇴직까지 전 과정을 체계적으로 기록하고 관리합니다.")

    df = st.session_state["df_employees"].copy()
    today = pd.Timestamp(date.today())

    resigns_month = df[(df["재직상태"] == "퇴직") & (df["퇴사일"] >= today - pd.DateOffset(months=1))]
    hires_month = df[df["입사일"] >= today - pd.DateOffset(months=1)]
    active_now = len(df[df["재직상태"] == "재직"])
    resigns_12m = df[(df["재직상태"] == "퇴직") & (df["퇴사일"] >= today - pd.DateOffset(months=12))]
    avg_headcount_12m = active_now + len(resigns_12m) / 2
    resign_rate = calc.ratio_pct(len(resigns_12m), avg_headcount_12m)

    df_active_t = df[df["재직상태"] == "재직"].copy()
    df_active_t["근속연수"] = df_active_t["입사일"].apply(lambda x: calc.tenure_years(x))
    avg_tenure_years = df_active_t["근속연수"].mean() if len(df_active_t) else 0
    avg_tenure_y = int(avg_tenure_years)
    avg_tenure_m = int(round((avg_tenure_years - avg_tenure_y) * 12))

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        stat_icon_card("👤", "red", "퇴사 인원(이번 달)", f"{len(resigns_month)}", "명")
    with c2:
        stat_icon_card("➕", "green", "입사 인원(이번 달)", f"{len(hires_month)}", "명")
    with c3:
        stat_icon_card("🔁", "blue", "퇴사율(누적 12개월)", f"{resign_rate}", "%")
    with c4:
        stat_icon_card("👥", "purple", "재직 인원", f"{active_now}", "명", delta=f"전체의 {calc.ratio_pct(active_now, len(df))}%")
    with c5:
        stat_icon_card("⏱️", "teal", "평균 재직 기간", f"{avg_tenure_y}년 {avg_tenure_m}개월")

    st.write("")
    tab1, tab2, tab3 = st.tabs(["📉 퇴사 관리", "📈 입사 관리", "🧭 퇴직 사유 분석"])

    # ---------------- 퇴사 관리 ----------------
    with tab1:
        c1, c2 = st.columns([1.3, 1])
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("최근 퇴사자 목록")
            recent_resigns = df[df["재직상태"] == "퇴직"].sort_values("퇴사일", ascending=False).head(10).copy()
            recent_resigns["재직기간"] = recent_resigns.apply(
                lambda r: f"{int(calc.tenure_years(r['입사일'], r['퇴사일']))}년 "
                          f"{int(round((calc.tenure_years(r['입사일'], r['퇴사일']) % 1) * 12))}개월", axis=1)
            recent_resigns["퇴사일_표시"] = recent_resigns["퇴사일"].dt.strftime("%Y-%m-%d")
            show = recent_resigns[["퇴사일_표시", "성명", "부서", "직급", "재직기간", "퇴사사유"]].rename(
                columns={"퇴사일_표시": "퇴사일"})
            st.dataframe(show, use_container_width=True, hide_index=True, height=340)
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("퇴사 추이", "최근 6개월 퇴사율(%)")
            months = pd.date_range(today - pd.DateOffset(months=5), today, freq="MS").strftime("%Y-%m")
            rates = []
            for m in months:
                m_ts = pd.Timestamp(m)
                r_cnt = len(df[(df["재직상태"] == "퇴직") & (df["퇴사일"].dt.strftime("%Y-%m") == m)])
                rates.append(calc.ratio_pct(r_cnt, active_now + r_cnt))
            fig = go.Figure(go.Scatter(x=list(months), y=rates, mode="lines+markers",
                                        line=dict(color="#2563eb", width=2), marker=dict(size=7)))
            fig.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10), yaxis=dict(title="%"))
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("인수인계 현황", "최근 12개월 퇴사자 기준(데모 추정)")
        hs = sd.handover_status(len(resigns_12m))
        c3, c4 = st.columns([1, 1.6])
        with c3:
            fig_h = donut_with_center([hs["완료"], hs["진행중"], hs["미진행"]], ["완료", "진행중", "미진행"],
                                        f"{hs['완료']+hs['진행중']+hs['미진행']}명", "대상 인원",
                                        colors=["#16a34a", "#2563eb", "#f59e0b"], height=240)
            st.plotly_chart(fig_h, use_container_width=True)
        with c4:
            st.markdown(f"""
                <div style="display:flex;gap:24px;padding-top:30px;">
                    <div><div style="font-size:12px;color:#667085;">완료</div><div style="font-size:22px;font-weight:800;color:#16a34a;">{hs['완료']}명</div></div>
                    <div><div style="font-size:12px;color:#667085;">진행중</div><div style="font-size:22px;font-weight:800;color:#2563eb;">{hs['진행중']}명</div></div>
                    <div><div style="font-size:12px;color:#667085;">미진행</div><div style="font-size:22px;font-weight:800;color:#d97706;">{hs['미진행']}명</div></div>
                </div>
            """, unsafe_allow_html=True)
            st.caption("퇴사 처리 절차: 퇴사 의사 확인 → 퇴사 서류 접수 → 인수인계 계획 수립 → 퇴사 처리 및 정산 → 퇴사 완료")
            step_progress(["의사확인", "서류접수", "인수인계", "처리/정산", "완료"], done_count=3)
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------- 입사 관리 ----------------
    with tab2:
        c1, c2 = st.columns([1.3, 1])
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("최근 입사자 목록")
            recent_hires = df.sort_values("입사일", ascending=False).head(10).copy()
            recent_hires["입사일_표시"] = recent_hires["입사일"].dt.strftime("%Y-%m-%d")
            recent_hires["수습상태"] = recent_hires["입사일"].apply(
                lambda d: "수습중" if (today - d).days <= 90 else "수습완료"
            )
            show2 = recent_hires[["입사일_표시", "성명", "부서", "직급", "고용형태", "수습상태"]].rename(
                columns={"입사일_표시": "입사일"})
            st.dataframe(show2, use_container_width=True, hide_index=True, height=340)
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("신규입사자 적응관리", "입사 90일 이내 재직자")
            onboarding = df[(df["재직상태"] == "재직") & ((today - df["입사일"]).dt.days <= 90)].copy()
            if len(onboarding):
                onboarding["경과일"] = (today - onboarding["입사일"]).dt.days
                onboarding["단계"] = onboarding["경과일"].apply(
                    lambda d: "1단계(~30일)" if d <= 30 else ("2단계(~60일)" if d <= 60 else "3단계(~90일)")
                )
                ob_show = onboarding[["성명", "부서", "경과일", "단계"]].sort_values("경과일")
                st.dataframe(ob_show, use_container_width=True, hide_index=True, height=340)
            else:
                st.info("입사 90일 이내 신규 인원이 없습니다.")
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("월별 입사 추이", "최근 6개월")
        months2 = pd.date_range(today - pd.DateOffset(months=5), today, freq="MS").strftime("%Y-%m")
        hires_m = df.copy()
        hires_m["연월"] = hires_m["입사일"].dt.strftime("%Y-%m")
        h_cnt = hires_m.groupby("연월").size().reindex(months2, fill_value=0)
        fig2 = go.Figure(go.Bar(x=list(months2), y=h_cnt.values, marker_color="#2563eb",
                                 text=h_cnt.values, textposition="outside"))
        fig2.update_layout(height=260, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------- 퇴직 사유 분석 ----------------
    with tab3:
        resigns_12 = df[(df["재직상태"] == "퇴직") & (df["퇴사일"] >= today - pd.DateOffset(months=12))]
        c1, c2 = st.columns([1, 1.3])
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("퇴사 사유 분석", "최근 12개월")
            if len(resigns_12):
                reason_stat = resigns_12.groupby("퇴사사유").size().reset_index(name="건수").sort_values("건수", ascending=False)
                fig3 = donut_with_center(reason_stat["건수"], reason_stat["퇴사사유"], f"총 {len(resigns_12)}명", "퇴사자",
                                           colors=["#2563eb", "#16a34a", "#7c3aed", "#f59e0b", "#dc2626", "#94a3b8"])
                st.plotly_chart(fig3, use_container_width=True)
                reason_table_html = rb.df_to_html_table(reason_stat)
            else:
                st.info("최근 12개월 퇴직자가 없습니다.")
                reason_table_html = "<p>최근 12개월 퇴직자가 없습니다.</p>"
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("부서별 이직률", "최근 12개월 연환산")
            rows = []
            for dept in df["부서"].unique():
                dept_active = len(df[(df["부서"] == dept) & (df["재직상태"] == "재직")])
                dept_resign = len(resigns_12[resigns_12["부서"] == dept])
                avg_h = dept_active + dept_resign / 2
                rate = calc.annualized_turnover_rate(dept_resign, avg_h, 12)
                rows.append({"부서": dept, "퇴직자수": dept_resign, "이직률": rate})
            dept_turnover = pd.DataFrame(rows).sort_values("이직률", ascending=False)
            fig4 = go.Figure(go.Bar(x=dept_turnover["부서"], y=dept_turnover["이직률"], marker_color="#dc2626"))
            fig4.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10), yaxis=dict(title="%"))
            st.plotly_chart(fig4, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("알림")
        n_upcoming_contract = len(df[(df["재직상태"] == "재직") & (df["계약종료일"].notna()) &
                                       ((df["계약종료일"] - today).dt.days.between(0, 30))])
        alert_item("⚠️", "amber", "계약 만료 예정자", f"{n_upcoming_contract}명의 계약 서류 작성이 필요합니다.")
        alert_item("👤", "blue", "수습 기간 만료 예정", f"{len(df[(df['재직상태']=='재직') & ((today - df['입사일']).dt.days.between(80,90))])}명이 수습 만료 예정입니다.")
        st.markdown("</div>", unsafe_allow_html=True)

    hr_chart_html = rb.fig_to_html_div(fig4, "부서별 이직률 (최근 12개월)")
    hr_highlights = [
        f"당월 입사 {rb.hl(f'{len(hires_month)}명')} · 퇴사 {rb.hl(f'{len(resigns_month)}명')}, "
        f"최근 12개월 누적 퇴사율은 {(rb.hl_neg if resign_rate > 15 else rb.hl)(f'{resign_rate}%')}입니다.",
        f"평균 재직 기간은 {rb.hl(f'{avg_tenure_y}년 {avg_tenure_m}개월')}입니다.",
    ]
    if len(resigns_12):
        top_reason_name = reason_stat.iloc[0]["퇴사사유"]
        top_reason_count = reason_stat.iloc[0]["건수"]
        hr_highlights.append(f"최근 12개월 가장 많은 퇴직 사유는 {rb.hl_neg(top_reason_name)}({rb.hl(f'{top_reason_count}건')})입니다.")

    body_html = f"""
    <p style="font-size:13px;color:#475467;font-weight:600;">퇴사율(누적12개월) {resign_rate}% · 재직 인원 {active_now}명</p>
    <p style="font-size:13px;color:#475467;font-weight:600;margin-top:10px;">퇴직 사유 분석(최근 12개월)</p>
    {reason_table_html}
    """
    save_report_snippet("hiring_retirement", "입사/퇴직 관리 현황", body_html,
                          highlights=hr_highlights, chart_html=hr_chart_html)
