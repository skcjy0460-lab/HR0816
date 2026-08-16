"""6. 직무/성과 관리 (레퍼런스 이미지7 레이아웃 반영)"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import calculations as calc
from utils import report_builder as rb
from utils.state import init_state, save_report_snippet
from utils.styling import inject_global_css, section_header, stat_icon_card, donut_with_center, page_header

GRADE_ORDER = ["S", "A", "B", "C", "D"]
GRADE_COLOR = {"S": "#1d4ed8", "A": "#16a34a", "B": "#f59e0b", "C": "#ef4444", "D": "#b91c1c"}
GRADE_LABEL = {"S": "S (우수)", "A": "A (우수)", "B": "B (보통)", "C": "C (미흡)", "D": "D (매우미흡)"}


def render():
    init_state()
    inject_global_css()

    page_header("🎯", "직무/성과 관리", "직무 목표 설정부터 평가, 피드백, 성과 등급까지 체계적으로 관리합니다.")

    df = st.session_state["df_employees"]
    df_active = df[df["재직상태"] == "재직"].copy()
    df_active["근속연수"] = df_active["입사일"].apply(lambda x: calc.tenure_years(x))

    goal_set = df_active[df_active["목표수립여부"] == "완료"]
    avg_achieve = round(goal_set["목표달성률"].mean(), 1) if len(goal_set) else 0.0
    avg_score = round(df_active["평가점수"].mean(), 1) if len(df_active) else 0.0
    s_grade_cnt = int((df_active["성과등급"] == "S").sum())

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        stat_icon_card("👥", "blue", "평가 대상 인원", f"{len(df_active)}", "명")
    with c2:
        stat_icon_card("🎯", "green", "목표 수립 완료", f"{len(goal_set)}", "명",
                        delta=f"완료율 {calc.ratio_pct(len(goal_set), len(df_active))}%")
    with c3:
        stat_icon_card("🟢", "teal", "평균 달성률", f"{avg_achieve}", "%")
    with c4:
        stat_icon_card("⭐", "purple", "평균 점수", f"{avg_score}", "점")
    with c5:
        stat_icon_card("🏅", "amber", "S등급 인원", f"{s_grade_cnt}", "명",
                        delta=f"전체의 {calc.ratio_pct(s_grade_cnt, len(df_active))}%")

    st.write("")
    tab1, tab2, tab3 = st.tabs(["📊 성과 대시보드", "🧭 목표 달성 현황", "🎓 법정의무교육/승진후보"])

    # ================= 성과 대시보드 =================
    with tab1:
        c1, c2, c3 = st.columns([1, 1.1, 1])
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("성과 등급 분포")
            grade_stat = df_active["성과등급"].value_counts().reindex(GRADE_ORDER, fill_value=0).reset_index()
            grade_stat.columns = ["등급", "인원"]
            grade_stat["등급라벨"] = grade_stat["등급"].map(GRADE_LABEL)
            fig = donut_with_center(grade_stat["인원"], grade_stat["등급라벨"], f"{len(df_active)}명", "평가 완료 인원",
                                      colors=[GRADE_COLOR[g] for g in GRADE_ORDER])
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("직무별 평균 달성률")
            job_achieve = goal_set.groupby("직군")["목표달성률"].mean().round(1).reset_index().sort_values("목표달성률", ascending=True)
            fig2 = go.Figure(go.Bar(x=job_achieve["목표달성률"], y=job_achieve["직군"], orientation="h",
                                     marker_color="#3b82f6", text=job_achieve["목표달성률"].astype(str) + "%",
                                     textposition="outside"))
            fig2.update_layout(height=280, margin=dict(l=10, r=40, t=10, b=10), xaxis=dict(range=[0, 110]))
            st.plotly_chart(fig2, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c3:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("월별 평균 점수 추이")
            perf_trend = st.session_state["df_perf_trend"]
            fig3 = go.Figure(go.Scatter(x=perf_trend["연월"], y=perf_trend["평균점수"], mode="lines+markers",
                                         line=dict(color="#2563eb", width=2)))
            fig3.update_layout(height=280, margin=dict(l=10, r=10, t=10, b=10), yaxis=dict(range=[70, 100]))
            st.plotly_chart(fig3, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        c4, c5, c6 = st.columns(3)
        with c4:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("상위 성과자 TOP 5")
            top5 = df_active.sort_values("평가점수", ascending=False).head(5)[["성명", "부서", "직급", "평가점수", "성과등급"]]
            top5 = top5.reset_index(drop=True)
            top5.index = top5.index + 1
            st.dataframe(top5, use_container_width=True, height=230)
            st.markdown("</div>", unsafe_allow_html=True)

        with c5:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("개선 필요자 체크", "평가점수 하위 5명")
            low5 = df_active.sort_values("평가점수").head(5)[["성명", "부서", "직급", "평가점수", "성과등급"]]
            st.dataframe(low5, use_container_width=True, hide_index=True, height=230)
            st.markdown("</div>", unsafe_allow_html=True)

        with c6:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("부서별 성과평가 등급 분포")
            cross = pd.crosstab(df_active["부서"], df_active["성과등급"]).reindex(columns=GRADE_ORDER, fill_value=0)
            fig4 = go.Figure()
            for g in GRADE_ORDER:
                fig4.add_bar(x=cross.index, y=cross[g], name=g, marker_color=GRADE_COLOR[g])
            fig4.update_layout(barmode="stack", height=230, margin=dict(l=10, r=10, t=10, b=10),
                                legend=dict(orientation="h", y=1.2), xaxis=dict(tickfont=dict(size=9)))
            st.plotly_chart(fig4, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

    # ================= 목표 달성 현황 =================
    with tab2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("직무별 목표 달성 현황")
        rows = []
        for job in df_active["직군"].unique():
            sub = goal_set[goal_set["직군"] == job]
            n_total = len(sub)
            n_done = int((sub["목표달성률"] >= 90).sum())
            n_partial = int(((sub["목표달성률"] >= 60) & (sub["목표달성률"] < 90)).sum())
            n_fail = n_total - n_done - n_partial
            avg = round(sub["목표달성률"].mean(), 1) if n_total else 0
            rows.append({"직무": job, "목표 수": n_total,
                         "달성": f"{n_done} ({calc.ratio_pct(n_done, n_total) if n_total else 0}%)",
                         "부분 달성": f"{n_partial} ({calc.ratio_pct(n_partial, n_total) if n_total else 0}%)",
                         "미달성": f"{n_fail} ({calc.ratio_pct(n_fail, n_total) if n_total else 0}%)",
                         "평균 달성률": f"{avg}%"})
        goal_table = pd.DataFrame(rows)
        st.dataframe(goal_table, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("목표 미수립자 명단")
            not_set = df_active[df_active["목표수립여부"] != "완료"][["성명", "부서", "직급"]]
            if len(not_set):
                st.dataframe(not_set, use_container_width=True, hide_index=True, height=260)
            else:
                st.success("전 직원 목표 수립이 완료되었습니다.")
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("목표 달성률 분포")
            bins = [0, 60, 75, 90, 100.1]
            labels = ["60% 미만", "60~75%", "75~90%", "90% 이상"]
            goal_set_copy = goal_set.copy()
            goal_set_copy["구간"] = pd.cut(goal_set_copy["목표달성률"], bins=bins, labels=labels, right=False)
            dist = goal_set_copy["구간"].value_counts().reindex(labels).reset_index()
            dist.columns = ["구간", "인원"]
            fig5 = go.Figure(go.Bar(x=dist["구간"], y=dist["인원"], marker_color="#60a5fa"))
            fig5.update_layout(height=260, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig5, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

    # ================= 법정의무교육/승진후보 =================
    with tab3:
        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("법정의무교육 이수 현황", "부서별 이수율")
            edu_stat = df_active.groupby("부서").apply(
                lambda g: calc.ratio_pct((g["법정의무교육이수"] == "이수").sum(), len(g))
            ).reset_index(name="이수율")
            fig6 = go.Figure(go.Bar(x=edu_stat["부서"], y=edu_stat["이수율"], marker_color="#16a34a"))
            fig6.update_layout(height=260, margin=dict(l=10, r=10, t=10, b=10), yaxis=dict(range=[0, 100], title="%"))
            st.plotly_chart(fig6, use_container_width=True)
            edu_rate = calc.ratio_pct((df_active["법정의무교육이수"] == "이수").sum(), len(df_active))
            non_completed = df_active[df_active["법정의무교육이수"] != "이수"][["성명", "부서", "직급"]]
            if len(non_completed):
                with st.expander(f"미이수자 명단 ({len(non_completed)}명)"):
                    st.dataframe(non_completed, use_container_width=True, hide_index=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            section_header("승진/승급 추천 후보자", "근속 3년 이상 & 성과등급 S 또는 A")
            promo_candidates = len(df_active[(df_active["근속연수"] >= 3) & (df_active["성과등급"].isin(["S", "A"]))])
            promo_list = df_active[
                (df_active["근속연수"] >= 3) & (df_active["성과등급"].isin(["S", "A"]))
            ].sort_values(["성과등급", "근속연수"], ascending=[True, False])
            if len(promo_list):
                st.dataframe(promo_list[["성명", "부서", "직급", "근속연수", "성과등급"]],
                              use_container_width=True, hide_index=True, height=310)
            else:
                st.info("현재 조건을 충족하는 승진 후보자가 없습니다.")
            st.markdown("</div>", unsafe_allow_html=True)

    perf_chart_html = rb.fig_to_html_div(fig4, "부서별 성과평가 등급 분포")
    top_grade = int(df_active["성과등급"].isin(["S", "A"]).sum())
    low_grade = int((df_active["성과등급"] == "D").sum())
    perf_highlights = [
        f"우수인재(S/A 등급)는 {rb.hl_pos(f'{top_grade}명')}, 저성과자(D 등급)는 "
        f"{(rb.hl_neg if low_grade > 0 else rb.hl)(f'{low_grade}명')}입니다.",
        f"평균 목표 달성률은 {rb.hl(f'{avg_achieve}%')}, 평균 평가점수는 {rb.hl(f'{avg_score}점')}입니다.",
        f"법정의무교육 이수율은 {(rb.hl_neg if edu_rate < 90 else rb.hl_pos)(f'{edu_rate}%')}입니다.",
        f"승진/승급 추천 후보자는 {rb.hl(f'{promo_candidates}명')}입니다.",
    ]
    top_list_html = rb.df_to_html_table(top5)
    body_html = f"""
    <p style="font-size:13px;color:#475467;font-weight:600;">우수인재(S/A) {top_grade}명 · 저성과자(D) {low_grade}명 ·
    법정의무교육 이수율 {edu_rate}%</p>
    <p style="font-size:13px;color:#475467;font-weight:600;margin-top:10px;">상위 성과자 TOP 5</p>
    {top_list_html}
    """
    save_report_snippet("performance", "직무/성과 관리 현황", body_html,
                          highlights=perf_highlights, chart_html=perf_chart_html)
