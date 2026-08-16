"""2. 근무/스케줄 관리 (레퍼런스 이미지 레이아웃 반영)"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import report_builder as rb
from utils.data_loader import make_schedule_template_bytes, read_uploaded_table, validate_schedule_df, upload_widget
from utils.state import init_state, save_report_snippet
from utils.styling import inject_global_css, section_header, stat_icon_card, alert_item, donut_with_center, page_header

SHIFT_COLOR = {"주간": "🟢", "야간": "🔵", "휴무": "⚪", "연차": "🟡"}
STATUS_BADGE = {"근무중": "badge-ok", "퇴근": "badge-info", "지각": "badge-warn", "결근": "badge-danger"}


def _staffing_badge(rate):
    if rate < 100:
        return "🔴 부족"
    elif rate <= 110:
        return "🟢 적정"
    else:
        return "🟠 과다"


def render():
    init_state()
    inject_global_css()

    page_header("🗓️", "근무/스케줄 관리", "근태 현황, 스케줄 배치, 근무 리포트를 한 화면에서 관리합니다.")

    with st.expander("📤 스케줄 데이터 업로드 / 템플릿 다운로드", expanded=False):
        cA, cB = st.columns([1, 1])
        with cA:
            st.download_button("📥 업로드 템플릿(.xlsx) 다운로드", data=make_schedule_template_bytes(),
                                file_name="schedule_template.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        with cB:
            up = upload_widget("스케줄 파일 업로드", key="upload_schedule")
            if up is not None:
                raw = read_uploaded_table(up)
                ok, result = validate_schedule_df(raw)
                if ok:
                    st.session_state["df_schedule"] = result
                    st.success(f"{len(result)}건 업로드 완료.")
                else:
                    st.error(result)

    df_sch = st.session_state["df_schedule"].copy()
    df_emp = st.session_state["df_employees"]
    df_quota = st.session_state["df_quota"]
    df_att = st.session_state["df_attendance"]
    df_active = df_emp[df_emp["재직상태"] == "재직"]

    if df_sch.empty:
        st.info("스케줄 데이터가 없습니다. 템플릿을 다운로드하여 업로드해주세요.")
        return
    df_sch["날짜"] = pd.to_datetime(df_sch["날짜"])

    tab1, tab2, tab3 = st.tabs(["🕒 근태 현황", "🗓️ 스케줄 관리", "📊 근무 리포트"])

    # ================= 근태 현황 =================
    with tab1:
        n_working = int((df_att["상태"] == "근무중").sum())
        n_left = int((df_att["상태"] == "퇴근").sum())
        n_late = int((df_att["상태"] == "지각").sum())
        n_absent = int((df_att["상태"] == "결근").sum())
        n_checked_in = n_working + n_left + n_late
        avg_work_rate = round((n_checked_in / len(df_att)) * 100, 1) if len(df_att) else 0

        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            stat_icon_card("✅", "green", "출근 인원", f"{n_checked_in}", "명", delta=f"전체 {len(df_att)}명")
        with c2:
            stat_icon_card("⏰", "red", "지각 인원", f"{n_late}", "명",
                            delta=f"{(n_late/len(df_att)*100):.1f}%" if len(df_att) else "0%")
        with c3:
            stat_icon_card("📅", "blue", "결근 인원", f"{n_absent}", "명",
                            delta=f"{(n_absent/len(df_att)*100):.1f}%" if len(df_att) else "0%")
        with c4:
            stat_icon_card("👤", "purple", "근무중", f"{n_working}", "명")
        with c5:
            stat_icon_card("📈", "teal", "금일 출근율", f"{avg_work_rate}", "%")

        st.write("")
        c1, c2 = st.columns([1.3, 1])
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("실시간 근태 현황")
            att_show = df_att[["성명", "부서", "직급", "출근", "퇴근", "근무시간", "상태"]].copy()
            att_show["상태_표시"] = att_show["상태"].apply(
                lambda s: f'<span class="{STATUS_BADGE.get(s,"badge-info")}">{s}</span>'
            )
            st.markdown(
                att_show.drop(columns=["상태"]).rename(columns={"상태_표시": "상태"}).to_html(
                    index=False, escape=False, classes="rpt-table", border=0
                ), unsafe_allow_html=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("스케줄 캘린더", "이번 주")
            dept_list_cal = ["전체"] + sorted(df_sch["부서"].unique().tolist())
            sel_dept_cal = st.selectbox("부서", dept_list_cal, key="cal_dept")
            view_cal = df_sch if sel_dept_cal == "전체" else df_sch[df_sch["부서"] == sel_dept_cal]
            pivot_cal = view_cal.pivot_table(index="부서" if sel_dept_cal == "전체" else "성명",
                                              columns="날짜", values="근무유형",
                                              aggfunc=lambda x: x.value_counts().idxmax() if sel_dept_cal == "전체" else "first")
            pivot_cal.columns = [c.strftime("%m/%d(%a)") for c in pivot_cal.columns]
            disp_cal = pivot_cal.map(lambda v: f"{SHIFT_COLOR.get(v,'')} {v}" if pd.notna(v) else "-")
            st.dataframe(disp_cal, use_container_width=True, height=min(38 * (len(disp_cal) + 1), 320))
            st.caption("🟢 주간 · 🔵 야간 · 🟡 연차 · ⚪ 휴무")
            st.markdown("</div>", unsafe_allow_html=True)

    # ================= 스케줄 관리 =================
    with tab2:
        dept_list = ["전체"] + sorted(df_sch["부서"].unique().tolist())
        sel_dept = st.selectbox("부서 필터", dept_list, key="sch_dept")
        view_sch = df_sch if sel_dept == "전체" else df_sch[df_sch["부서"] == sel_dept]

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("주간 근무 배치표",
                       f"{view_sch['날짜'].min().strftime('%m/%d')} ~ {view_sch['날짜'].max().strftime('%m/%d')}")
        pivot = view_sch.pivot_table(index="성명", columns="날짜", values="근무유형", aggfunc="first")
        pivot.columns = [c.strftime("%m/%d(%a)") for c in pivot.columns]
        display_pivot = pivot.map(lambda v: f"{SHIFT_COLOR.get(v,'')} {v}" if pd.notna(v) else "-")
        st.dataframe(display_pivot, use_container_width=True, height=min(38 * (len(display_pivot) + 1), 500))
        sched_table_html = rb.df_to_html_table(display_pivot.reset_index())
        st.markdown("</div>", unsafe_allow_html=True)

        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("일자별 배치 인력 규모")
            daily = view_sch[view_sch["근무유형"].isin(["주간", "야간"])].groupby(["날짜", "근무유형"]).size().reset_index(name="인원")
            daily["날짜"] = daily["날짜"].dt.strftime("%m/%d(%a)")
            fig = go.Figure()
            for shift, color in [("주간", "#60a5fa"), ("야간", "#1e3a8a")]:
                sub = daily[daily["근무유형"] == shift]
                fig.add_bar(x=sub["날짜"], y=sub["인원"], name=shift, marker_color=color)
            fig.update_layout(barmode="stack", height=300, margin=dict(l=10, r=10, t=10, b=10),
                               legend=dict(orientation="h", y=1.12))
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("부서별 인력 배치 적정성", "당일 근무인원(주간+야간) / 정원 x 100")
            working = df_sch[df_sch["근무유형"].isin(["주간", "야간"])]
            dept_daily_avg = working.groupby(["부서", "날짜"]).size().reset_index(name="배치인원")
            dept_avg = dept_daily_avg.groupby("부서")["배치인원"].mean().reset_index()
            dept_avg = df_quota.merge(dept_avg, on="부서", how="left").fillna(0)
            dept_avg["배치율"] = dept_avg.apply(lambda r: round(r["배치인원"] / r["정원"] * 100, 1) if r["정원"] else 0, axis=1)
            dept_avg["상태"] = dept_avg["배치율"].apply(_staffing_badge)
            dept_avg["배치인원"] = dept_avg["배치인원"].round(1)
            st.dataframe(dept_avg[["부서", "정원", "배치인원", "배치율", "상태"]], use_container_width=True, hide_index=True, height=260)
            st.markdown("</div>", unsafe_allow_html=True)

    # ================= 근무 리포트 =================
    with tab3:
        total_work_h = round(df_active["초과근무시간"].sum() + len(df_active) * 160, 0)  # 기준근로 + 초과근무 데모 추정
        ot_total = round(df_active["초과근무시간"].sum(), 1)
        night_h = round(df_sch[df_sch["근무유형"] == "야간"]["근무시간"].sum(), 0)
        holiday_h = round(df_sch[(df_sch["날짜"].dt.weekday >= 5) & (df_sch["근무유형"].isin(["주간", "야간"]))]["근무시간"].sum(), 0)

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            stat_icon_card("⏱️", "blue", "총 근무시간", f"{total_work_h:,.0f}", "h")
        with c2:
            stat_icon_card("📈", "orange", "연장 근무시간", f"{ot_total:,.1f}", "h")
        with c3:
            stat_icon_card("🌙", "purple", "야간 근무시간", f"{night_h:,.0f}", "h")
        with c4:
            stat_icon_card("📅", "teal", "휴일 근무시간", f"{holiday_h:,.0f}", "h")

        st.write("")
        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("근무 타입 비율")
            type_stat = df_sch.groupby("근무유형").size().reset_index(name="건수")
            fig2 = donut_with_center(type_stat["건수"], type_stat["근무유형"], f"{len(df_active)}명", "전체 인원",
                                       colors=["#16a34a", "#2563eb", "#94a3b8", "#f59e0b"])
            st.plotly_chart(fig2, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("초과근무 상위 인원")
            top_ot = df_active.sort_values("초과근무시간", ascending=False).head(8)[["성명", "부서", "직급", "초과근무시간"]]
            fig3 = go.Figure(go.Bar(x=top_ot["초과근무시간"], y=top_ot["성명"], orientation="h", marker_color="#f59e0b"))
            fig3.update_layout(height=280, margin=dict(l=10, r=10, t=10, b=10), yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig3, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("알림")
        alert_item("⏰", "red", "지각 다발자 관리 필요", f"금일 기준 지각 인원 {n_late}명이 확인되었습니다.")
        alert_item("📋", "blue", "이번 주 스케줄 등록 완료", f"{df_sch['날짜'].min().strftime('%m/%d')}~{df_sch['날짜'].max().strftime('%m/%d')} 스케줄이 반영되어 있습니다.")
        st.markdown("</div>", unsafe_allow_html=True)

    schedule_chart_html = rb.fig_to_html_div(fig, "일자별 배치 인력 규모(주간/야간)")
    sched_highlights = []
    if len(dept_avg):
        worst_row = dept_avg.sort_values("배치율").iloc[0]
        worst_dept = worst_row["부서"]
        worst_rate = worst_row["배치율"]
        tag_fn = rb.hl_neg if worst_rate < 100 else rb.hl
        sched_highlights.append(f"배치율이 가장 낮은 부서는 {rb.hl(worst_dept)}로 {tag_fn(f'{worst_rate}%')}입니다.")
    if len(top_ot):
        top1_name = top_ot.iloc[0]["성명"]
        top1_dept = top_ot.iloc[0]["부서"]
        top1_hours = top_ot.iloc[0]["초과근무시간"]
        sched_highlights.append(
            f"초과근무 최다 인원은 {rb.hl(f'{top1_name}({top1_dept})')}로 {rb.hl_neg(f'{top1_hours}시간')}입니다."
        )
    sched_highlights.append(f"금일 출근율은 {rb.hl(f'{avg_work_rate}%')}이며, 지각 {rb.hl_neg(f'{n_late}명')}·결근 {rb.hl_neg(f'{n_absent}명')}이 확인되었습니다.")

    body_html = f"""
    <p style="font-size:13px;color:#475467;font-weight:600;margin-bottom:8px;">부서별 인력 배치 적정성</p>
    {rb.df_to_html_table(dept_avg[['부서','정원','배치인원','배치율','상태']])}
    <p style="font-size:13px;color:#475467;font-weight:600;margin-top:16px;margin-bottom:8px;">초과근무 상위 인원</p>
    {rb.df_to_html_table(top_ot)}
    """
    save_report_snippet("schedule", "근무/스케줄 현황", body_html,
                          highlights=sched_highlights, chart_html=schedule_chart_html)
