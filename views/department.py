"""1. 부서별 인력 현황"""
import plotly.graph_objects as go
import streamlit as st

from utils import calculations as calc
from utils import report_builder as rb
from utils.data_loader import make_employee_template_bytes, read_uploaded_table, validate_employee_df, upload_widget
from utils.state import init_state, save_report_snippet
from utils.styling import inject_global_css, section_header, stat_icon_card, donut_with_center, page_header


def render():
    init_state()
    inject_global_css()

    page_header("🏢", "부서별 인력 현황", "부서/직군별 정원 대비 현원, 인건비 비중, 연령·근속 구조를 확인합니다.")

    with st.expander("📤 직원 마스터 데이터 업로드 / 템플릿 다운로드", expanded=False):
        cA, cB = st.columns([1, 1])
        with cA:
            st.download_button("📥 업로드 템플릿(.xlsx) 다운로드", data=make_employee_template_bytes(),
                                file_name="employee_master_template.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        with cB:
            up = upload_widget("직원 마스터 파일 업로드", key="upload_emp_dept")
            if up is not None:
                raw = read_uploaded_table(up)
                ok, result = validate_employee_df(raw)
                if ok:
                    st.session_state["df_employees"] = result
                    st.session_state["data_mode"] = "업로드 데이터"
                    st.success(f"{len(result)}건 업로드 완료. 전체 화면에 반영됩니다.")
                else:
                    st.error(result)

    df = st.session_state["df_employees"]
    df_active = df[df["재직상태"] == "재직"].copy()
    df_quota = st.session_state["df_quota"]
    df_active["근속연수"] = df_active["입사일"].apply(lambda x: calc.tenure_years(x))
    df_active["연령"] = df_active["생년월일"].apply(lambda x: calc.age_years(x))

    dept_stat = df_active.groupby("부서").agg(
        현재=("사번", "count"), 인건비=("총인건비", "sum"),
        평균연령=("연령", "mean"), 평균근속=("근속연수", "mean"),
    ).reset_index()
    dept_stat = df_quota.merge(dept_stat, on="부서", how="left").fillna(0)
    dept_stat["부족/초과"] = (dept_stat["현재"] - dept_stat["정원"]).astype(int)
    dept_stat["충원율"] = dept_stat.apply(lambda r: calc.ratio_pct(r["현재"], r["정원"]) if r["정원"] else 0, axis=1)
    dept_stat["평균연령"] = dept_stat["평균연령"].round(1)
    dept_stat["평균근속"] = dept_stat["평균근속"].round(1)
    total_labor_all = dept_stat["인건비"].sum()
    dept_stat["인건비율"] = dept_stat["인건비"].apply(lambda x: calc.ratio_pct(x, total_labor_all))

    total_quota = int(dept_stat["정원"].sum())
    total_current = int(dept_stat["현재"].sum())
    fill_rate = calc.ratio_pct(total_current, total_quota) if total_quota else 0
    short_dept_cnt = int((dept_stat["부족/초과"] < 0).sum())
    top_dept_row = dept_stat.sort_values("인건비율", ascending=False).iloc[0]

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        stat_icon_card("🏢", "blue", "부서 수", f"{len(dept_stat)}", "개")
    with k2:
        stat_icon_card("👥", "green", "정원 충원율", f"{fill_rate}", "%", delta=f"정원 {total_quota}명 / 현재 {total_current}명")
    with k3:
        stat_icon_card("⚠️", "red" if short_dept_cnt > 0 else "green", "인력 부족 부서", f"{short_dept_cnt}", "개")
    with k4:
        stat_icon_card("💰", "purple", "인건비 최다 부서", top_dept_row["부서"], "", delta=f"{top_dept_row['인건비율']}%")

    st.write("")
    c1, c2 = st.columns([1.4, 1])
    with c1:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("부서별 정원 대비 현원")
        fig = go.Figure()
        fig.add_bar(x=dept_stat["부서"], y=dept_stat["정원"], name="정원", marker_color="#e5e7eb")
        fig.add_bar(x=dept_stat["부서"], y=dept_stat["현재"], name="현재인원", marker_color="#2563eb")
        fig.update_layout(barmode="group", height=320, margin=dict(l=10, r=10, t=10, b=10),
                           legend=dict(orientation="h", y=1.12))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header("부서별 인건비 비중")
        fig2 = donut_with_center(dept_stat["인건비"], dept_stat["부서"], f"{total_labor_all/1e8:.2f}억원", "총 인건비",
                                   colors=["#2563eb", "#16a34a", "#f59e0b", "#7c3aed", "#94a3b8"], height=320)
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    section_header("부서별 종합 현황표")
    show = dept_stat.copy()
    show["인건비(만원)"] = show["인건비"].apply(calc.format_man_won)
    show["충원율"] = show["충원율"].astype(str) + "%"
    show["인건비율"] = show["인건비율"].astype(str) + "%"
    show["평균연령"] = show["평균연령"].astype(str) + "세"
    show["평균근속"] = show["평균근속"].astype(str) + "년"
    display_cols = ["부서", "정원", "현재", "부족/초과", "충원율", "인건비(만원)", "인건비율", "평균연령", "평균근속"]
    st.dataframe(show[display_cols], use_container_width=True, hide_index=True)
    dept_table_html = rb.df_to_html_table(show[display_cols])
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    section_header("부서 상세 조회 (직급별 인원 · 개인별 리스트)")
    sel_dept = st.selectbox("부서 선택", dept_stat["부서"].tolist())
    df_sel = df_active[df_active["부서"] == sel_dept]

    cc1, cc2 = st.columns([1, 1.6])
    with cc1:
        grade_stat = df_sel.groupby("직급").size().reset_index(name="인원")
        fig3 = go.Figure(go.Bar(x=grade_stat["직급"], y=grade_stat["인원"], marker_color="#93c5fd"))
        fig3.update_layout(height=260, margin=dict(l=10, r=10, t=30, b=10), title="직급별 인원")
        st.plotly_chart(fig3, use_container_width=True)
    with cc2:
        view = df_sel[["사번", "성명", "직급", "고용형태", "근속연수", "총인건비", "성과등급"]].copy()
        view["총인건비"] = view["총인건비"].apply(calc.format_man_won) + "만원"
        st.dataframe(view.sort_values("성과등급"), use_container_width=True, hide_index=True, height=260)
    st.markdown("</div>", unsafe_allow_html=True)

    dept_chart_html = rb.fig_to_html_div(fig, "부서별 정원 대비 현원")
    top_cost_dept_row = dept_stat.sort_values("인건비율", ascending=False).iloc[0]
    top_cost_name = top_cost_dept_row["부서"]
    top_cost_ratio = top_cost_dept_row["인건비율"]
    dept_highlights = [
        f"전체 {rb.hl(f'{len(df_active)}명')} 중 인건비 비중이 가장 큰 부서는 "
        f"{rb.hl(top_cost_name)}({rb.hl(f'{top_cost_ratio}%')})입니다.",
    ]
    short = dept_stat[dept_stat["부족/초과"] < 0]
    if len(short):
        exceed_txt = ", ".join([f"{r['부서']}({r['부족/초과']:+d}명)" for _, r in short.iterrows()])
        dept_highlights.append(f"정원 대비 인력 부족 부서: {rb.hl_neg(exceed_txt)}")
    else:
        dept_highlights.append("모든 부서가 정원을 충족하고 있습니다.")

    save_report_snippet("department", "부서별 인력 현황", dept_table_html,
                          highlights=dept_highlights, chart_html=dept_chart_html)
