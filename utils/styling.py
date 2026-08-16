"""공통 스타일 (CSS) 모듈 - MEDIUM GUIDE 프리미엄 톤앤매너"""
import streamlit as st


def inject_global_css():
    st.markdown(
        """
        <style>
        @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');

        html, body, [class*="css"]  {
            font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        :root {
            --mg-navy: #0b1220;
            --mg-navy-2: #101a2e;
            --mg-blue: #2563eb;
            --mg-blue-2: #3b82f6;
            --mg-blue-light: #eff4ff;
            --mg-green: #16a34a;
            --mg-red: #dc2626;
            --mg-amber: #d97706;
            --mg-gray: #667085;
            --mg-border: #e6e9f0;
        }

        .stApp { background: #f4f6fb; }
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 3rem;
            max-width: 1440px;
        }

        /* ---------- 페이지 헤더 ---------- */
        .mg-page-header {
            display:flex; justify-content:space-between; align-items:flex-end;
            padding-bottom: 16px; margin-bottom: 18px; border-bottom: 1px solid var(--mg-border);
        }
        .mg-page-header .left { display:flex; align-items:center; gap:12px; }
        .mg-page-header .icon-box {
            width:42px; height:42px; border-radius:12px;
            background: linear-gradient(135deg, var(--mg-blue) 0%, #1d4ed8 100%);
            display:flex; align-items:center; justify-content:center; font-size:20px;
            box-shadow: 0 4px 10px rgba(37,99,235,0.28);
        }
        .mg-page-header h1 { font-size: 22px; font-weight: 800; color: var(--mg-navy); margin:0; letter-spacing:-0.3px;}
        .mg-page-header .sub { font-size: 12.8px; color: var(--mg-gray); margin-top:2px;}
        .mg-page-header .badge-premium {
            background: linear-gradient(135deg,#059669,#10b981); color:#fff; font-size:10.5px; font-weight:800;
            border-radius:999px; padding:3px 10px; margin-left:8px; vertical-align:middle; letter-spacing:.3px;
        }
        .mg-page-header .right { text-align:right; font-size:12px; color:#98a2b3; }
        .mg-page-header .right .date { font-size:13px; font-weight:700; color:#344054; }

        /* ---------- KPI 카드 ---------- */
        .kpi-card {
            background: linear-gradient(180deg, #ffffff 0%, #fbfcff 100%);
            border: 1px solid var(--mg-border);
            border-radius: 16px;
            padding: 18px 20px 15px 20px;
            box-shadow: 0 1px 2px rgba(16,24,40,0.03), 0 8px 20px -14px rgba(16,24,40,0.18);
            height: 100%;
            transition: box-shadow .15s ease;
        }
        .kpi-label { font-size: 12.6px; color: var(--mg-gray); font-weight: 600; margin-bottom: 7px; letter-spacing:.1px;}
        .kpi-value { font-size: 26px; font-weight: 800; color: var(--mg-navy); line-height: 1.2; letter-spacing:-0.3px;}
        .kpi-unit { font-size: 13.5px; font-weight: 600; color: var(--mg-gray); margin-left: 2px;}
        .kpi-delta-up { font-size: 12px; color: var(--mg-red); font-weight: 700; margin-top: 5px;}
        .kpi-delta-down { font-size: 12px; color: var(--mg-blue); font-weight: 700; margin-top: 5px;}
        .kpi-delta-flat { font-size: 12px; color: var(--mg-gray); font-weight: 700; margin-top: 5px;}

        /* ---------- 섹션 카드 ---------- */
        .section-card {
            background: #ffffff;
            border: 1px solid var(--mg-border);
            border-radius: 16px;
            padding: 22px 24px;
            box-shadow: 0 1px 2px rgba(16,24,40,0.03), 0 10px 24px -18px rgba(16,24,40,0.20);
            margin-bottom: 18px;
        }
        .section-title {
            font-size: 15.5px;
            font-weight: 800;
            color: var(--mg-navy);
            margin-bottom: 2px;
            letter-spacing: -0.1px;
        }
        .section-sub { font-size: 12.3px; color: var(--mg-gray); margin-bottom: 14px;}

        /* ---------- AI 인사이트 카드 ---------- */
        .ai-box {
            background: linear-gradient(135deg,#eef2ff 0%,#eff6ff 100%);
            border: 1px solid #dbeafe;
            border-radius: 14px;
            padding: 13px 15px;
            margin-bottom: 10px;
        }
        .ai-box-title { font-weight: 800; font-size: 13.3px; color: #1e3a8a; margin-bottom: 4px;}
        .ai-box-body { font-size: 12.6px; color: #334155; line-height: 1.55;}

        .badge-danger {background:#fef2f2;color:#b91c1c;border-radius:7px;padding:2.5px 9px;font-size:11.3px;font-weight:800;}
        .badge-warn {background:#fffbeb;color:#b45309;border-radius:7px;padding:2.5px 9px;font-size:11.3px;font-weight:800;}
        .badge-ok {background:#f0fdf4;color:#15803d;border-radius:7px;padding:2.5px 9px;font-size:11.3px;font-weight:800;}
        .badge-info {background:#eff4ff;color:#1d4ed8;border-radius:7px;padding:2.5px 9px;font-size:11.3px;font-weight:800;}

        /* ---------- 탭 ---------- */
        .stTabs [data-baseweb="tab-list"] { gap: 2px; border-bottom: 1px solid var(--mg-border); }
        .stTabs [data-baseweb="tab"] {
            height: 42px; padding: 0 18px; border-radius: 10px 10px 0 0; font-weight: 600; font-size: 13.5px;
        }
        .stTabs [aria-selected="true"] {
            background: linear-gradient(180deg, #eff4ff 0%, #ffffff 100%) !important;
            color: var(--mg-blue) !important; font-weight: 800 !important;
        }

        /* ---------- 버튼 ---------- */
        .stButton > button, .stDownloadButton > button {
            border-radius: 10px !important; font-weight: 700 !important; font-size: 13.3px !important;
        }
        .stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
            background: linear-gradient(135deg, var(--mg-blue-2) 0%, var(--mg-blue) 100%) !important;
            border: none !important;
            box-shadow: 0 6px 14px -6px rgba(37,99,235,0.55) !important;
        }

        /* ---------- 데이터프레임 ---------- */
        [data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; border: 1px solid var(--mg-border); }

        /* ---------- 사이드바 ---------- */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, var(--mg-navy) 0%, var(--mg-navy-2) 100%);
        }
        section[data-testid="stSidebar"] * { color: #e5e7eb !important; }
        section[data-testid="stSidebar"] .stMarkdown p { color: #94a3b8 !important; }
        section[data-testid="stSidebar"] [data-testid="stRadio"] label {
            font-size: 13px !important;
        }
        .mg-sidebar-logo {
            display:flex; align-items:center; gap:10px; padding: 4px 0 6px 0;
        }
        .mg-sidebar-logo .cube {
            width:36px; height:36px; border-radius:10px;
            background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 60%, #1e3a8a 100%);
            display:flex; align-items:center; justify-content:center; font-size:18px;
            box-shadow: 0 4px 12px rgba(37,99,235,0.4);
        }
        .mg-sidebar-logo .word { line-height:1.15; }
        .mg-sidebar-logo .word .m1 { font-size:15px; font-weight:800; color:#fff !important; letter-spacing:0.2px;}
        .mg-sidebar-logo .word .m2 { font-size:9.5px; font-weight:700; color:#7fa8f7 !important; letter-spacing:2.2px;}
        .mg-sidebar-tagline { font-size:11px; color:#64748b !important; margin: 2px 0 16px 0;}

        /* ---------- 스크롤바 ---------- */
        ::-webkit-scrollbar { width: 9px; height: 9px; }
        ::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 8px; }
        ::-webkit-scrollbar-track { background: transparent; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(icon: str, title: str, subtitle: str = "", right_label: str = "", right_value: str = "",
                 premium: bool = True):
    """상단 페이지 헤더 (아이콘 뱃지 + 타이틀 + 부제 + 우측 정보)."""
    premium_html = '<span class="badge-premium">PREMIUM</span>' if premium else ""
    right_html = ""
    if right_label or right_value:
        right_html = f'<div class="right">{right_label}<div class="date">{right_value}</div></div>'
    st.markdown(
        f"""
        <div class="mg-page-header">
            <div class="left">
                <div class="icon-box">{icon}</div>
                <div>
                    <h1>{title}{premium_html}</h1>
                    <div class="sub">{subtitle}</div>
                </div>
            </div>
            {right_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def sidebar_logo():
    st.markdown(
        """
        <div class="mg-sidebar-logo">
            <div class="cube">🏥</div>
            <div class="word">
                <div class="m1">MEDIUM</div>
                <div class="m2">GUIDE</div>
            </div>
        </div>
        <div class="mg-sidebar-tagline">인력관리시스템 · Premium Analytics</div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str, unit: str = "", delta: str = "", delta_dir: str = "flat"):
    cls = {"up": "kpi-delta-up", "down": "kpi-delta-down", "flat": "kpi-delta-flat"}[delta_dir]
    arrow = {"up": "▲", "down": "▼", "flat": "―"}[delta_dir]
    delta_html = f'<div class="{cls}">{arrow} {delta}</div>' if delta else ""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}<span class="kpi-unit">{unit}</span></div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(title: str, subtitle: str = ""):
    sub_html = f'<div class="section-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(f'<div class="section-title">{title}</div>{sub_html}', unsafe_allow_html=True)


ICON_COLORS = {
    "blue": ("#eff4ff", "#2563eb", "linear-gradient(135deg,#60a5fa,#2563eb)"),
    "green": ("#f0fdf4", "#16a34a", "linear-gradient(135deg,#4ade80,#16a34a)"),
    "orange": ("#fff7ed", "#ea580c", "linear-gradient(135deg,#fb923c,#ea580c)"),
    "purple": ("#f5f3ff", "#7c3aed", "linear-gradient(135deg,#a78bfa,#7c3aed)"),
    "red": ("#fef2f2", "#dc2626", "linear-gradient(135deg,#f87171,#dc2626)"),
    "teal": ("#f0fdfa", "#0d9488", "linear-gradient(135deg,#2dd4bf,#0d9488)"),
    "amber": ("#fffbeb", "#d97706", "linear-gradient(135deg,#fbbf24,#d97706)"),
    "gray": ("#f8fafc", "#475467", "linear-gradient(135deg,#94a3b8,#475467)"),
}


def stat_icon_card(icon: str, color: str, label: str, value: str, unit: str = "",
                    delta: str = "", delta_dir: str = "flat"):
    """그라데이션 아이콘 + 큰 숫자 KPI 카드 (프리미엄 스타일)."""
    bg, fg, grad = ICON_COLORS.get(color, ICON_COLORS["blue"])
    cls = {"up": "kpi-delta-up", "down": "kpi-delta-down", "flat": "kpi-delta-flat"}[delta_dir]
    arrow = {"up": "▲", "down": "▼", "flat": "―"}[delta_dir]
    delta_html = f'<div class="{cls}" style="margin-top:6px;">{arrow} {delta}</div>' if delta else ""
    st.markdown(
        f"""
        <div class="kpi-card" style="display:flex; gap:13px; align-items:flex-start;">
            <div style="flex:0 0 auto; width:46px; height:46px; border-radius:13px; background:{grad};
                        display:flex; align-items:center; justify-content:center; font-size:21px;
                        box-shadow: 0 6px 14px -6px {fg}66;">{icon}</div>
            <div style="flex:1;">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value" style="font-size:22px;">{value}<span class="kpi-unit">{unit}</span></div>
                {delta_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def alert_item(icon: str, color: str, title: str, desc: str, count: int = None, date_str: str = ""):
    bg, fg, grad = ICON_COLORS.get(color, ICON_COLORS["blue"])
    badge_html = (
        f'<span style="background:{fg};color:#fff;border-radius:999px;font-size:11px;font-weight:800;'
        f'padding:1px 8px;margin-left:6px;">{count}</span>' if count is not None else ""
    )
    date_html = f'<div style="font-size:11px;color:#98a2b3;margin-top:2px;">{date_str}</div>' if date_str else ""
    st.markdown(
        f"""
        <div style="display:flex;gap:11px;align-items:flex-start;padding:10px 0;border-bottom:1px solid #f0f2f5;">
            <div style="flex:0 0 auto;width:32px;height:32px;border-radius:10px;background:{grad};
                        display:flex;align-items:center;justify-content:center;font-size:14px;
                        box-shadow: 0 4px 10px -5px {fg}88;">{icon}</div>
            <div style="flex:1;">
                <div style="font-size:12.8px;font-weight:800;color:#1d2939;">{title}{badge_html}</div>
                <div style="font-size:12px;color:#667085;margin-top:1px;">{desc}</div>
                {date_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def donut_with_center(values, labels, center_title: str, center_sub: str = "", colors=None, height=280):
    """중앙에 총합 라벨이 있는 도넛 차트."""
    import plotly.graph_objects as go
    fig = go.Figure(go.Pie(
        values=values, labels=labels, hole=0.62,
        marker_colors=colors, textinfo="none",
        marker_line=dict(color="#ffffff", width=2),
    ))
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="v", x=1.02, y=0.5, font=dict(size=11)),
        annotations=[dict(
            text=f"<b>{center_title}</b><br><span style='font-size:11px;color:#667085;'>{center_sub}</span>",
            x=0.5, y=0.5, font_size=16, showarrow=False,
        )],
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def tab_style_badge(text: str, tone: str = "info"):
    cls = {"danger": "badge-danger", "warn": "badge-warn", "ok": "badge-ok", "info": "badge-info"}[tone]
    return f'<span class="{cls}">{text}</span>'


def step_progress(steps: list, done_count: int):
    """진행 단계 스텝바 (읽기 전용 표시용). steps: 라벨 리스트, done_count: 완료된 단계 수."""
    items = []
    for i, s in enumerate(steps):
        done = i < done_count
        color = "linear-gradient(135deg,#4ade80,#16a34a)" if done else "#d0d5dd"
        icon = "✓" if done else str(i + 1)
        text_color = "#101828" if done else "#98a2b3"
        items.append(
            f'<div style="display:flex;flex-direction:column;align-items:center;flex:1;">'
            f'<div style="width:27px;height:27px;border-radius:50%;background:{color};color:#fff;'
            f'display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:800;'
            f'box-shadow: 0 3px 8px -3px rgba(16,24,40,0.3);">{icon}</div>'
            f'<div style="font-size:10.5px;color:{text_color};margin-top:6px;text-align:center;font-weight:600;">{s}</div></div>'
        )
        if i < len(steps) - 1:
            line_color = "#16a34a" if i < done_count - 1 else "#e4e7ec"
            items.append(f'<div style="flex:0 0 24px;height:2px;background:{line_color};margin-top:14px;"></div>')
    st.markdown(f'<div style="display:flex;align-items:flex-start;padding:6px 4px 2px 4px;">{"".join(items)}</div>',
                unsafe_allow_html=True)
