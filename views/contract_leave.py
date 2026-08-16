"""3. 계약/연차 관리 (레퍼런스 이미지4 레이아웃 반영)"""
from datetime import date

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

    page_header("📄", "계약/연차 관리", "계약 기간, 갱신 알림과 연차 부여·사용 현황을 한눈에 관리합니다.")

    df = st.session_state["df_employees"]
    df_active = df[df["재직상태"] == "재직"].copy()
    today = pd.Timestamp(date.today())
    df_active["근속연수"] = df_active["입사일"].apply(lambda x: calc.tenure_years(x))
    df_active["연차잔여"] = df_active["연차발생일수"] - df_active["연차사용일수"]
    df_active["연차사용률"] = df_active.apply(lambda r: calc.leave_usage_rate(r["연차사용일수"], r["연차발생일수"]), axis=1)

    granted = int(df_active["연차발생일수"].sum())
    used = int(df_active["연차사용일수"].sum())
    remain = granted - used
    usage_rate = calc.leave_usage_rate(used, granted)

    contract_df = df_active[df_active["계약종료일"].notna()].copy()
    contract_df["잔여일수"] = (contract_df["계약종료일"] - today).dt.days
    n_contract_soon = int(((contract_df["잔여일수"] >= 0) & (contract_df["잔여일수"] <= 30)).sum())

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        stat_icon_card("👤", "blue", "계약 인원", f"{len(df_active)}", "명", delta="전체 인력의 100%")
    with c2:
        stat_icon_card("📅", "red", "계약 만료 예정", f"{n_contract_soon}", "명", delta="30일 이내 만료")
    with c3:
        stat_icon_card("🔄", "green", "연차 부여 총 일수", f"{granted:,}", "일")
    with c4:
        stat_icon_card("✈️", "purple", "연차 사용률", f"{usage_rate:.1f}", "%", delta=f"사용 {used}일 / 잔여 {remain}일")
    with c5:
        stat_icon_card("🥧", "amber", "미사용 연차", f"{remain:,}", "일",
                        delta=f"1인 평균 {round(remain/len(df_active),1) if len(df_active) else 0}일")

    st.write("")
    tab1, tab2, tab3, tab4 = st.tabs(["📑 계약 관리", "🌴 연차 관리", "📋 연차 사용 내역", "📊 통계 및 분석"])

    # ---------------- 계약 관리 ----------------
    with tab1:
        c1, c2 = st.columns([1.4, 1])
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("계약 만료 예정자")
            near = contract_df[(contract_df["잔여일수"] >= 0) & (contract_df["잔여일수"] <= 90)].sort_values("잔여일수")
            if len(near):
                near_show = near[["성명", "부서", "직급", "고용형태", "계약종료일", "잔여일수"]].copy()
                near_show["계약종료일"] = near_show["계약종료일"].dt.strftime("%Y-%m-%d")
                near_show["D-Day"] = near_show["잔여일수"].apply(lambda d: f"D-{d}")
                near_show["상태"] = near_show["잔여일수"].apply(
                    lambda d: "🔴 긴급" if d <= 30 else ("🟠 검토 필요" if d <= 60 else "🟡 관찰")
                )
                st.dataframe(near_show[["성명", "부서", "직급", "고용형태", "계약종료일", "D-Day", "상태"]],
                              use_container_width=True, hide_index=True, height=320)
                contract_table_html = rb.df_to_html_table(near_show[["성명", "부서", "직급", "계약종료일", "D-Day", "상태"]])
            else:
                st.success("90일 이내 계약 만료 예정자가 없습니다.")
                contract_table_html = "<p>90일 이내 계약 만료 예정자가 없습니다.</p>"
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("고용형태별 인원")
            emp_type = df_active.groupby("고용형태").size().reset_index(name="인원")
            fig = donut_with_center(emp_type["인원"], emp_type["고용형태"], f"{len(df_active)}명", "전체",
                                      colors=["#2563eb", "#f59e0b", "#94a3b8"])
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("부서별 정규직/계약직 비중")
        cross = pd.crosstab(df_active["부서"], df_active["고용형태"])
        fig2 = go.Figure()
        colors = {"정규직": "#2563eb", "계약직": "#f59e0b", "파트타임": "#94a3b8"}
        for col in cross.columns:
            fig2.add_bar(x=cross.index, y=cross[col], name=col, marker_color=colors.get(col, "#a3a3a3"))
        fig2.update_layout(barmode="stack", height=280, margin=dict(l=10, r=10, t=10, b=10),
                            legend=dict(orientation="h", y=1.12))
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------- 연차 관리 ----------------
    with tab2:
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("연차 사용 현황(전체)")
            st.markdown(f"""
                <div style="font-size:13px;color:#667085;margin-bottom:6px;">총 부여일수 <b>{granted:,}일</b> ·
                사용일수 <b>{used:,}일</b> · 잔여일수 <b>{remain:,}일</b></div>
                <div style="background:#eef1f6;border-radius:8px;height:18px;overflow:hidden;margin-bottom:4px;">
                    <div style="background:#16a34a;height:18px;width:{usage_rate}%;"></div>
                </div>
                <div style="font-size:12px;color:#98a2b3;">사용률 {usage_rate:.1f}%</div>
            """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("부서별 연차 사용 요약")
            dept_leave = df_active.groupby("부서").apply(
                lambda g: pd.Series({
                    "총부여일수": int(g["연차발생일수"].sum()),
                    "사용일수": int(g["연차사용일수"].sum()),
                    "잔여일수": int(g["연차발생일수"].sum() - g["연차사용일수"].sum()),
                    "사용률": calc.leave_usage_rate(g["연차사용일수"].sum(), g["연차발생일수"].sum()),
                })
            ).reset_index()
            dept_leave["사용률"] = dept_leave["사용률"].astype(str) + "%"
            st.dataframe(dept_leave, use_container_width=True, hide_index=True, height=230)
            st.markdown("</div>", unsafe_allow_html=True)

        with c3:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("연차 소진 촉진 대상자", "사용률 30% 미만")
            low_users = df_active[df_active["연차사용률"] < 30].sort_values("연차사용률")
            low_show = low_users[["성명", "부서", "연차발생일수", "연차사용일수", "연차사용률"]].copy()
            low_show["연차사용률"] = low_show["연차사용률"].astype(str) + "%"
            st.dataframe(low_show, use_container_width=True, hide_index=True, height=230)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("전 직원 연차 현황")
        full_leave = df_active[["사번", "성명", "부서", "직급", "연차발생일수", "연차사용일수", "연차잔여", "연차사용률"]].copy()
        full_leave["연차사용률"] = full_leave["연차사용률"].astype(str) + "%"
        st.dataframe(full_leave.sort_values("연차사용률"), use_container_width=True, hide_index=True, height=320)
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------- 연차 사용 내역 ----------------
    with tab3:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("연차 사용 내역 (최근 신청 건)")
        leave_hist = st.session_state["df_leave_history"].copy()
        f1, f2 = st.columns([1, 1])
        with f1:
            f_dept = st.selectbox("부서 필터", ["전체"] + sorted(leave_hist["부서"].unique().tolist()))
        with f2:
            f_status = st.selectbox("상태 필터", ["전체", "승인", "신청"])
        view_hist = leave_hist.copy()
        if f_dept != "전체":
            view_hist = view_hist[view_hist["부서"] == f_dept]
        if f_status != "전체":
            view_hist = view_hist[view_hist["상태"] == f_status]
        view_hist_disp = view_hist.copy()
        view_hist_disp["상태"] = view_hist_disp["상태"].apply(
            lambda s: f'<span class="badge-ok">{s}</span>' if s == "승인" else f'<span class="badge-warn">{s}</span>'
        )
        st.markdown(view_hist_disp.to_html(index=False, escape=False, classes="rpt-table", border=0),
                    unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ---------------- 통계 및 분석 (정규직 전환 후보 포함) ----------------
    with tab4:
        c1, c2 = st.columns([1.3, 1])
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("연차 사용 추이", "최근 6개월 (누적 사용률 / 사용일수)")
            leave_trend = st.session_state["df_leave_trend"]
            fig3 = go.Figure()
            fig3.add_bar(x=leave_trend["연월"], y=leave_trend["사용일수"], name="사용일수(일)", marker_color="#93c5fd", yaxis="y1")
            fig3.add_trace(go.Scatter(x=leave_trend["연월"], y=leave_trend["사용률"], name="사용률(%)",
                                       mode="lines+markers", line=dict(color="#2563eb", width=2), yaxis="y2"))
            fig3.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10),
                                yaxis=dict(title="일"), yaxis2=dict(title="%", overlaying="y", side="right", showgrid=False),
                                legend=dict(orientation="h", y=1.12))
            st.plotly_chart(fig3, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("정규직 전환 후보자", "계약직/파트타임 중 근속 2년↑ & 성과 B↑")
            candidates = df_active[
                (df_active["고용형태"].isin(["계약직", "파트타임"])) &
                (df_active["근속연수"] >= 2) &
                (df_active["성과등급"].isin(["S", "A", "B"]))
            ].sort_values("근속연수", ascending=False)
            if len(candidates):
                st.dataframe(candidates[["성명", "부서", "고용형태", "근속연수", "성과등급"]],
                              use_container_width=True, hide_index=True, height=300)
            else:
                st.info("현재 조건을 충족하는 전환 후보자가 없습니다.")
            st.markdown("</div>", unsafe_allow_html=True)

    leave_chart_html = rb.fig_to_html_div(fig3, "연차 사용 추이 (최근 6개월)")
    cl_highlights = []
    if len(near):
        cl_highlights.append(f"90일 이내 계약 만료 예정자는 {rb.hl_neg(f'{len(near)}명')}입니다. 사전 재계약 협의가 필요합니다.")
    else:
        cl_highlights.append("90일 이내 계약 만료 예정자가 없어 안정적입니다.")
    tag_fn = rb.hl_neg if usage_rate < 50 else rb.hl
    cl_highlights.append(f"전체 연차 사용률은 {tag_fn(f'{usage_rate}%')}이며, 사용률 30% 미만 인원은 {rb.hl(f'{len(low_users)}명')}입니다.")
    if len(candidates):
        cl_highlights.append(f"정규직 전환 요건을 충족하는 인원은 {rb.hl_pos(f'{len(candidates)}명')}입니다.")

    body_html = f"""
    <p style="font-size:13px;color:#475467;font-weight:600;margin-bottom:8px;">계약 만료 임박자(90일 이내)</p>
    {contract_table_html}
    <p style="font-size:13px;color:#475467;font-weight:600;margin-top:16px;margin-bottom:8px;">연차 소진 촉진 대상자(사용률 30% 미만)</p>
    {rb.df_to_html_table(low_show)}
    """
    save_report_snippet("contract_leave", "계약/연차 관리 현황", body_html,
                          highlights=cl_highlights, chart_html=leave_chart_html)
