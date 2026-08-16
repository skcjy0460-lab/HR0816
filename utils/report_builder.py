"""HTML 보고서 생성 유틸리티 (프리미엄 디자인).
표지 배너, 목차, 경영진 요약(핵심 KPI + 하이라이트), 섹션별 인사이트 강조박스, 실제 차트(Plotly) 삽입,
표/배지/음영 등 인쇄(PDF 변환) 가능한 고급 리포트 레이아웃을 제공한다.
"""
from datetime import datetime

import plotly.io as pio

REPORT_CSS = """
<style>
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body {
    font-family: 'Pretendard','Malgun Gothic','Apple SD Gothic Neo',sans-serif;
    background: #eef1f6; margin:0; color:#101828; line-height:1.6;
  }
  .report-wrap { max-width: 1160px; margin: 0 auto; background:#fff; box-shadow: 0 4px 30px rgba(16,24,40,0.08);}

  /* ---------- 표지 배너 ---------- */
  .cover {
    position: relative;
    background: radial-gradient(1200px 500px at 15% -10%, #3b82f6 0%, transparent 60%),
                linear-gradient(135deg, #0b1730 0%, #101f42 45%, #14294f 100%);
    color: #fff; padding: 56px 48px 42px 48px; overflow:hidden;
  }
  .cover::after {
    content:""; position:absolute; right:-60px; top:-60px; width:280px; height:280px;
    border-radius:50%; background: radial-gradient(circle, rgba(96,165,250,0.35) 0%, transparent 70%);
  }
  .cover-badge {
    display:inline-flex; align-items:center; gap:6px; background: rgba(255,255,255,0.12);
    border:1px solid rgba(255,255,255,0.25); color:#bfdbfe; font-size:12.5px; font-weight:700;
    border-radius:999px; padding:5px 14px; margin-bottom:18px; letter-spacing:.3px;
  }
  .cover h1 { font-size: 32px; margin: 0 0 10px 0; font-weight:800; letter-spacing:-0.3px; position:relative;}
  .cover .sub { font-size: 14.5px; color:#cbd5e1; margin-bottom: 26px; position:relative;}
  .cover .meta-row { display:flex; gap:28px; flex-wrap:wrap; position:relative; }
  .cover .meta-item .l { font-size:11.5px; color:#94a3b8; margin-bottom:3px; text-transform:uppercase; letter-spacing:.4px;}
  .cover .meta-item .v { font-size:15px; font-weight:700; color:#fff;}

  /* ---------- 경영진 요약 ---------- */
  .exec-summary { padding: 30px 48px 6px 48px; }
  .exec-title { font-size:19px; font-weight:800; color:#0b1730; margin-bottom:4px; display:flex; align-items:center; gap:8px;}
  .exec-title .chip { background:#101f42; color:#fff; font-size:11px; font-weight:800; border-radius:6px; padding:3px 9px;}
  .exec-desc { font-size:13px; color:#667085; margin-bottom:18px;}

  .kpi-grid { display:grid; grid-template-columns: repeat(auto-fit, minmax(155px,1fr)); gap:14px; margin-bottom:8px;}
  .kpi-card2 {
    border:1px solid #e4e7ec; border-radius:14px; padding:16px 16px 14px 16px; position:relative;
    background: linear-gradient(180deg, #fbfcff 0%, #ffffff 100%);
  }
  .kpi-card2 .l { font-size:12px; color:#667085; font-weight:600; margin-bottom:8px;}
  .kpi-card2 .v { font-size:24px; font-weight:800; color:#0b1730; letter-spacing:-0.3px;}
  .kpi-card2 .v .u { font-size:13px; font-weight:600; color:#98a2b3; margin-left:2px;}
  .kpi-card2.tone-danger { border-color:#fecaca; background: linear-gradient(180deg,#fff5f5 0%,#fff 100%);}
  .kpi-card2.tone-danger .v { color:#b91c1c; }
  .kpi-card2.tone-warn { border-color:#fde68a; background: linear-gradient(180deg,#fffbeb 0%,#fff 100%);}
  .kpi-card2.tone-warn .v { color:#b45309; }
  .kpi-card2.tone-ok { border-color:#bbf7d0; background: linear-gradient(180deg,#f0fdf4 0%,#fff 100%);}
  .kpi-card2.tone-ok .v { color:#15803d; }
  .kpi-card2 .bar { position:absolute; left:0; top:0; bottom:0; width:4px; border-radius:14px 0 0 14px; background:#2563eb;}
  .kpi-card2.tone-danger .bar { background:#dc2626; }
  .kpi-card2.tone-warn .bar { background:#d97706; }
  .kpi-card2.tone-ok .bar { background:#16a34a; }

  /* ---------- 목차 ---------- */
  .toc { margin: 26px 48px 6px 48px; border:1px solid #e4e7ec; border-radius:14px; padding: 18px 22px; background:#f9fbff;}
  .toc-title { font-size:13.5px; font-weight:800; color:#0b1730; margin-bottom:10px; text-transform:uppercase; letter-spacing:.4px;}
  .toc-list { display:flex; flex-wrap:wrap; gap:8px; }
  .toc-list a {
    text-decoration:none; font-size:12.8px; font-weight:600; color:#1d4ed8; background:#eff4ff;
    border:1px solid #dbeafe; border-radius:999px; padding:6px 14px;
  }

  /* ---------- 섹션 ---------- */
  .content { padding: 8px 48px 20px 48px; }
  .section { margin: 34px 0; page-break-inside: avoid; scroll-margin-top: 20px;}
  .section-head { display:flex; align-items:center; gap:12px; margin-bottom:14px; border-bottom:2px solid #101f42; padding-bottom:10px;}
  .section-num {
    flex:0 0 auto; width:34px; height:34px; border-radius:9px; background:#101f42; color:#fff;
    display:flex; align-items:center; justify-content:center; font-weight:800; font-size:14px;
  }
  .section-head h2 { font-size:18.5px; margin:0; color:#0b1730; font-weight:800;}

  .highlight-box {
    background: linear-gradient(135deg, #eff6ff 0%, #eef2ff 100%);
    border:1px solid #dbeafe; border-left:4px solid #2563eb; border-radius:10px;
    padding:14px 16px; margin-bottom:16px;
  }
  .highlight-box ul { margin:0; padding-left:18px; }
  .highlight-box li { font-size:13.3px; color:#1e293b; margin-bottom:6px; }
  .highlight-box li:last-child { margin-bottom:0; }
  .highlight-box strong { color:#1d4ed8; font-weight:800; }
  strong.neg { color:#b91c1c !important; }
  strong.pos { color:#15803d !important; }

  .chart-card {
    border:1px solid #e4e7ec; border-radius:14px; padding: 12px 14px 4px 14px; margin-bottom:16px;
    background:#fff; box-shadow: 0 1px 3px rgba(16,24,40,0.04);
  }
  .chart-card .chart-title { font-size:12.5px; font-weight:700; color:#475467; margin: 2px 4px 0 4px;}

  table.rpt-table { width:100%; border-collapse: collapse; font-size: 12.8px; margin-bottom: 6px;}
  table.rpt-table th {
    background:#101f42; color:#fff; text-align:left; padding:9px 12px; font-weight:700; font-size:12px;
  }
  table.rpt-table th:first-child { border-radius:8px 0 0 0; }
  table.rpt-table th:last-child { border-radius:0 8px 0 0; }
  table.rpt-table td { padding:8px 12px; border-bottom:1px solid #f0f2f5; color:#1d2939;}
  table.rpt-table tr:nth-child(even) td { background:#f9fafb; }
  table.rpt-table tr:hover td { background:#eff4ff; }

  .badge-danger {background:#fef2f2;color:#b91c1c;border-radius:6px;padding:2px 9px;font-size:11px;font-weight:800;}
  .badge-warn {background:#fffbeb;color:#b45309;border-radius:6px;padding:2px 9px;font-size:11px;font-weight:800;}
  .badge-ok {background:#f0fdf4;color:#15803d;border-radius:6px;padding:2px 9px;font-size:11px;font-weight:800;}
  .badge-info {background:#eff4ff;color:#1d4ed8;border-radius:6px;padding:2px 9px;font-size:11px;font-weight:800;}

  .insight-item { background:#f8faff; border:1px solid #dbeafe; border-radius:10px; padding:12px 14px; margin-bottom:10px; font-size:13px;}
  .insight-item .it-head { font-weight:800; color:#1e3a8a; margin-bottom:4px; display:flex; align-items:center; gap:8px;}
  .insight-item .it-body { color:#334155; }

  .footer-note {
    font-size:11.5px; color:#98a2b3; margin: 30px 48px 0 48px; border-top:1px solid #eee; padding: 16px 0 30px 0;
  }

  @media print {
    body { background:#fff; }
    .report-wrap { box-shadow:none; }
    .section { page-break-inside: avoid; }
    .cover { page-break-after: always; }
  }
</style>
"""


def df_to_html_table(df, max_rows: int = 200) -> str:
    if df is None or len(df) == 0:
        return "<p style='color:#98a2b3;font-size:13px;'>데이터가 없습니다.</p>"
    return df.head(max_rows).to_html(index=False, classes="rpt-table", border=0, escape=False)


def fig_to_html_div(fig, title: str = "") -> str:
    chart_html = pio.to_html(fig, include_plotlyjs="cdn", full_html=False,
                              config={"displayModeBar": False}, default_height="330px")
    title_html = f'<div class="chart-title">{title}</div>' if title else ""
    return f'<div class="chart-card">{title_html}{chart_html}</div>'


def hl(text) -> str:
    """핵심 수치를 파란색 볼드로 강조."""
    return f"<strong>{text}</strong>"


def hl_neg(text) -> str:
    """위험/주의 수치를 붉은색 볼드로 강조."""
    return f"<strong class='neg'>{text}</strong>"


def hl_pos(text) -> str:
    """긍정 수치를 초록색 볼드로 강조."""
    return f"<strong class='pos'>{text}</strong>"


def build_highlight_box(items: list[str]) -> str:
    """items: 이미 <strong> 태그가 포함된 문장 리스트."""
    if not items:
        return ""
    lis = "".join(f"<li>{t}</li>" for t in items)
    return f'<div class="highlight-box"><ul>{lis}</ul></div>'


def build_kpi_grid(kpi_list: list[dict]) -> str:
    """kpi_list: [{"label":.., "value":.., "unit":.., "tone": "neutral|danger|warn|ok"}]"""
    cards = []
    for k in kpi_list:
        tone = k.get("tone", "neutral")
        tone_cls = f"tone-{tone}" if tone != "neutral" else ""
        unit = f'<span class="u">{k.get("unit","")}</span>' if k.get("unit") else ""
        cards.append(
            f'<div class="kpi-card2 {tone_cls}"><div class="bar"></div>'
            f'<div class="l">{k["label"]}</div><div class="v">{k["value"]}{unit}</div></div>'
        )
    return f'<div class="kpi-grid">{"".join(cards)}</div>'


def build_insight_block(insights: list[dict]) -> str:
    if not insights:
        return ""
    level_class = {"danger": "badge-danger", "warn": "badge-warn", "ok": "badge-ok", "info": "badge-info"}
    items = "".join(
        f'''<div class="insight-item">
              <div class="it-head"><span class="{level_class.get(i.get("level","info"),"badge-info")}">
              {i.get("level","info").upper()}</span>{i["title"]}</div>
              <div class="it-body">{i["body"]}</div>
            </div>''' for i in insights
    )
    return items


def build_toc(sections: list[dict]) -> str:
    links = "".join(f'<a href="#sec-{i}">{s["heading"]}</a>' for i, s in enumerate(sections))
    return f'<div class="toc"><div class="toc-title">📋 목차</div><div class="toc-list">{links}</div></div>'


def build_report(
    title: str,
    period_label: str,
    kpi_list: list[dict],
    sections: list[dict],
    generated_by: str = "인력관리시스템",
    exec_highlights=None,
) -> str:
    """
    kpi_list: [{"label","value","unit","tone"}]
    sections: [{"heading": str, "highlights": list[str] (optional), "chart_html": str (optional),
                "body_html": str}]
    """
    now_str = datetime.now().strftime("%Y년 %m월 %d일 %H:%M")

    sections_html = ""
    for i, s in enumerate(sections):
        hl_box = build_highlight_box(s.get("highlights", []))
        chart_block = s.get("chart_html", "") or ""
        sections_html += f"""
        <div class="section" id="sec-{i}">
          <div class="section-head">
            <div class="section-num">{i+1:02d}</div>
            <h2>{s["heading"]}</h2>
          </div>
          {hl_box}
          {chart_block}
          {s.get("body_html","")}
        </div>
        """

    kpi_html = build_kpi_grid(kpi_list) if kpi_list else ""
    exec_hl_html = build_highlight_box(exec_highlights) if exec_highlights else ""
    toc_html = build_toc(sections) if len(sections) > 1 else ""

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
{REPORT_CSS}
</head>
<body>
<div class="report-wrap">

  <div class="cover">
    <div class="cover-badge">HOSPITAL HR ANALYTICS PREMIUM REPORT</div>
    <h1>{title}</h1>
    <div class="sub">병원 인력 운영 데이터를 종합 분석한 경영 의사결정 지원 보고서입니다.</div>
    <div class="meta-row">
      <div class="meta-item"><div class="l">대상 기간</div><div class="v">{period_label}</div></div>
      <div class="meta-item"><div class="l">생성 일시</div><div class="v">{now_str}</div></div>
      <div class="meta-item"><div class="l">작성</div><div class="v">{generated_by}</div></div>
      <div class="meta-item"><div class="l">포함 섹션</div><div class="v">{len(sections)}개 영역</div></div>
    </div>
  </div>

  <div class="exec-summary">
    <div class="exec-title"><span class="chip">SUMMARY</span>경영진 요약 (Executive Summary)</div>
    <div class="exec-desc">핵심 인력 지표를 한눈에 확인하고, 즉시 검토가 필요한 이슈를 아래에서 확인하세요.</div>
    {kpi_html}
  </div>

  {f'<div style="margin:18px 48px 0 48px;">{exec_hl_html}</div>' if exec_hl_html else ""}

  {toc_html}

  <div class="content">
    {sections_html}
  </div>

  <div class="footer-note">
    본 보고서는 인력관리시스템에서 자동 생성되었습니다. 수치는 입력/업로드된 데이터 기준이며 실제 급여대장·인사기록과 차이가 있을 수 있습니다.
    브라우저의 &lsquo;인쇄 → PDF로 저장&rsquo; 기능을 이용하면 PDF 문서로도 보관하실 수 있습니다.
  </div>
</div>
</body>
</html>
"""
    return html
