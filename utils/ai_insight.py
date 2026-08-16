"""AI 인력 인사이트 생성 모듈.
Google Gemini API를 사용하며, 모델 자동 폴백(gemini-3.6-flash -> gemini-3.5-flash-lite)을
적용한다. API 키가 없거나 호출이 실패하면 규칙기반(rule-based) 인사이트로 자동 전환한다.
"""
import json

import streamlit as st

MODEL_FALLBACK_CHAIN = ["gemini-3.6-flash", "gemini-3.5-flash-lite"]


@st.cache_resource(show_spinner=False)
def _get_client(api_key: str):
    import google.generativeai as genai
    genai.configure(api_key=api_key)
    return genai


def _call_gemini(prompt: str, api_key: str) -> str:
    genai = _get_client(api_key)
    last_err = None
    for model_name in MODEL_FALLBACK_CHAIN:
        try:
            model = genai.GenerativeModel(model_name)
            resp = model.generate_content(prompt)
            text = (resp.text or "").strip()
            if text:
                return text
        except Exception as e:  # noqa: BLE001
            last_err = e
            continue
    raise RuntimeError(f"모든 Gemini 모델 호출 실패: {last_err}")


def generate_ai_insights(stats_summary: dict, api_key: str | None) -> list[dict]:
    """stats_summary(dict)를 바탕으로 인사이트 카드 리스트를 반환.
    반환 형식: [{"title": str, "body": str, "level": "danger"|"warn"|"ok"|"info"}]
    """
    if api_key:
        try:
            prompt = f"""
당신은 병원 인력관리 전문 컨설턴트입니다. 아래 병원 인력 통계 데이터를 분석하여
병원 경영진이 바로 실행할 수 있는 인사이트 3개를 생성하세요.

[데이터]
{json.dumps(stats_summary, ensure_ascii=False, indent=2)}

[출력 형식]
반드시 아래 JSON 배열 형식으로만 응답하세요. 다른 설명, 마크다운, 코드블록 없이 순수 JSON만 출력합니다.
[
  {{"title": "12자 이내 제목", "body": "40자 내외의 구체적 분석 및 제안", "level": "danger 또는 warn 또는 ok 또는 info"}},
  ...
]
"""
            raw = _call_gemini(prompt, api_key)
            raw = raw.strip()
            if raw.startswith("```"):
                raw = raw.strip("`")
                if raw.lower().startswith("json"):
                    raw = raw[4:]
            data = json.loads(raw)
            cleaned = []
            for item in data[:4]:
                cleaned.append({
                    "title": str(item.get("title", "인사이트"))[:20],
                    "body": str(item.get("body", ""))[:200],
                    "level": item.get("level", "info") if item.get("level") in ["danger", "warn", "ok", "info"] else "info",
                })
            if cleaned:
                return cleaned
        except Exception:  # noqa: BLE001
            pass  # 규칙기반 폴백으로 전환

    return _rule_based_insights(stats_summary)


def _rule_based_insights(s: dict) -> list[dict]:
    insights = []

    ratio = s.get("labor_cost_ratio", 0)
    ratio_delta = s.get("labor_cost_ratio_delta", 0)
    if ratio_delta and ratio_delta > 1.0:
        insights.append({
            "title": "인건비 비율 증가 경고",
            "body": f"인건비율이 전월 대비 {ratio_delta:+.1f}%p 변동했습니다. 초과근무 및 수당 지급 내역을 점검하세요.",
            "level": "danger" if ratio > 35 else "warn",
        })
    elif ratio > 35:
        insights.append({
            "title": "인건비 비율 높음",
            "body": f"현재 인건비율 {ratio:.1f}%로 업계 권고 범위(28~32%)를 초과합니다. 부서별 정원 재검토가 필요합니다.",
            "level": "warn",
        })
    else:
        insights.append({
            "title": "인건비 비율 적정",
            "body": f"인건비율 {ratio:.1f}%로 안정적인 범위 내에서 운영되고 있습니다.",
            "level": "ok",
        })

    turnover = s.get("turnover_rate", 0)
    if turnover > 15:
        insights.append({
            "title": "이직률 위험 수준",
            "body": f"연환산 이직률 {turnover:.1f}%로 업계 평균을 상회합니다. 퇴직 사유 분석 및 처우 개선이 시급합니다.",
            "level": "danger",
        })
    elif turnover > 8:
        insights.append({
            "title": "이직률 주의 관찰",
            "body": f"연환산 이직률 {turnover:.1f}%입니다. 특정 부서 집중 여부를 확인하세요.",
            "level": "warn",
        })
    else:
        insights.append({
            "title": "이직률 안정적",
            "body": f"연환산 이직률 {turnover:.1f}%로 양호한 수준입니다.",
            "level": "ok",
        })

    short_depts = s.get("understaffed_departments", [])
    if short_depts:
        insights.append({
            "title": "인력 부족 부서 발생",
            "body": f"{', '.join(short_depts)} 부서가 정원 대비 부족합니다. 채용 또는 인력 재배치를 검토하세요.",
            "level": "warn",
        })

    leave_rate = s.get("leave_usage_rate", 0)
    if leave_rate < 50:
        insights.append({
            "title": "연차 소진율 저조",
            "body": f"연차 사용률 {leave_rate:.0f}%로 낮습니다. 연차 사용 촉진 및 근로기준법 리스크 관리가 필요합니다.",
            "level": "warn",
        })

    overtime = s.get("avg_overtime_hours", 0)
    if overtime > 20:
        insights.append({
            "title": "초과근무 과다",
            "body": f"1인당 평균 초과근무 {overtime:.1f}시간입니다. 특정 인원 편중 여부와 워라밸 리스크를 점검하세요.",
            "level": "warn",
        })

    return insights[:4] if insights else [{
        "title": "데이터 안정", "body": "현재 특이사항이 발견되지 않았습니다.", "level": "ok",
    }]
