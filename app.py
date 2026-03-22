"""
문화 향유 활동의 사회적 효용 측정을 위한
영향력 지표 설계 및 평가 모델 대시보드

메인 페이지: 프로젝트 소개 + 핵심 KPI
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from data.data_generator import generate_region_data, generate_facility_data, generate_trend_data
from data.index_calculator import calculate_csii, WEIGHTS

# ── 페이지 설정 ──
st.set_page_config(
    page_title="문화 사회적 영향력 지수 (CSII)",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── 데이터 로드 (캐싱) ──
@st.cache_data
def load_data():
    region_df = generate_region_data()
    region_df = calculate_csii(region_df)
    facility_df = generate_facility_data()
    trend_df = generate_trend_data()
    return region_df, facility_df, trend_df

region_df, facility_df, trend_df = load_data()

# ── 사이드바 ──
with st.sidebar:
    st.markdown("## CSII Dashboard")
    st.markdown("문화 향유 활동의 사회적 효용 측정을 위한 영향력 지표 설계 및 평가 모델")
    st.markdown("---")
    st.markdown("### 지표 가중치")
    st.markdown(f"- 접근성: **{WEIGHTS['accessibility']*100:.0f}%**")
    st.markdown(f"- 참여도: **{WEIGHTS['engagement']*100:.0f}%**")
    st.markdown(f"- 만족도: **{WEIGHTS['satisfaction']*100:.0f}%**")
    st.markdown(f"- 파급력: **{WEIGHTS['impact']*100:.0f}%**")
    st.markdown("---")
    st.markdown("### CSII 등급 기준")
    st.markdown("- **A** (80+): 문화 선도 지역")
    st.markdown("- **B** (60~79): 문화 성장 지역")
    st.markdown("- **C** (40~59): 문화 보통 지역")
    st.markdown("- **D** (20~39): 문화 취약 지역")
    st.markdown("- **E** (0~19): 문화 소외 지역")

# ── 메인 타이틀 ──
st.markdown("# 문화 사회적 영향력 지수 (CSII)")
st.markdown("#### Cultural Social Impact Index - 문화 향유 활동의 사회적 효용을 정량적으로 평가합니다")
st.markdown("---")

# ── 핵심 KPI 카드 ──
avg_score = region_df["csii_score"].mean()
total_facilities = region_df["facility_count"].sum()
avg_satisfaction = region_df["avg_rating"].mean()
total_visitors = int(region_df["visitors_per_capita"].mean() * region_df["population"].sum() / 10_000)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="전국 평균 CSII 점수",
        value=f"{avg_score:.1f}점",
        delta=f"최고 {region_df['csii_score'].max():.0f} / 최저 {region_df['csii_score'].min():.0f}",
    )
with col2:
    st.metric(
        label="분석 대상 문화시설 수",
        value=f"{total_facilities:,}개",
    )
with col3:
    st.metric(
        label="평균 이용자 만족도",
        value=f"{avg_satisfaction:.1f} / 5.0",
    )
with col4:
    st.metric(
        label="연간 추정 방문자",
        value=f"{total_visitors:,}만명",
    )

st.markdown("---")

# ── 등급 분포 + 상위/하위 지역 ──
col_left, col_right = st.columns([1, 1])

with col_left:
    st.markdown("### 지역별 CSII 등급 분포")
    grade_counts = region_df["csii_grade"].value_counts().reindex(["A", "B", "C", "D", "E"], fill_value=0)
    colors = {"A": "#2ecc71", "B": "#27ae60", "C": "#f39c12", "D": "#e67e22", "E": "#e74c3c"}
    fig_grade = px.bar(
        x=grade_counts.index,
        y=grade_counts.values,
        color=grade_counts.index,
        color_discrete_map=colors,
        labels={"x": "등급", "y": "지역 수"},
    )
    fig_grade.update_layout(
        showlegend=False,
        height=350,
        margin=dict(l=20, r=20, t=20, b=40),
    )
    st.plotly_chart(fig_grade, use_container_width=True)

with col_right:
    st.markdown("### 차원별 전국 평균 점수")
    avg_scores = {
        "접근성": region_df["accessibility_score"].mean(),
        "참여도": region_df["engagement_score"].mean(),
        "만족도": region_df["satisfaction_score"].mean(),
        "파급력": region_df["impact_score"].mean(),
    }
    fig_radar = go.Figure()
    fig_radar.add_trace(go.Scatterpolar(
        r=list(avg_scores.values()) + [list(avg_scores.values())[0]],
        theta=list(avg_scores.keys()) + [list(avg_scores.keys())[0]],
        fill="toself",
        name="전국 평균",
        line_color="#3498db",
        fillcolor="rgba(52,152,219,0.3)",
    ))
    fig_radar.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        height=350,
        margin=dict(l=60, r=60, t=20, b=40),
        showlegend=False,
    )
    st.plotly_chart(fig_radar, use_container_width=True)

# ── 상위 / 하위 5개 지역 ──
col_top, col_bottom = st.columns(2)

with col_top:
    st.markdown("### CSII 상위 5개 지역")
    top5 = region_df.nlargest(5, "csii_score")[
        ["region", "csii_score", "csii_grade", "accessibility_score", "engagement_score", "satisfaction_score", "impact_score"]
    ].reset_index(drop=True)
    top5.index = top5.index + 1
    top5.columns = ["지역", "종합점수", "등급", "접근성", "참여도", "만족도", "파급력"]
    st.dataframe(top5, use_container_width=True)

with col_bottom:
    st.markdown("### CSII 하위 5개 지역")
    bottom5 = region_df.nsmallest(5, "csii_score")[
        ["region", "csii_score", "csii_grade", "accessibility_score", "engagement_score", "satisfaction_score", "impact_score"]
    ].reset_index(drop=True)
    bottom5.index = bottom5.index + 1
    bottom5.columns = ["지역", "종합점수", "등급", "접근성", "참여도", "만족도", "파급력"]
    st.dataframe(bottom5, use_container_width=True)

st.markdown("---")
st.markdown("### 지표 체계 설명")
st.markdown("""
| 차원 | 비중 | 세부 지표 | 의미 |
|------|------|----------|------|
| **접근성** | 30% | 인구 대비 시설 수, 1인당 문화 예산, 무료 프로그램 비율 | 문화를 즐길 환경이 갖춰져 있는가? |
| **참여도** | 30% | 문화예술 관람률, 인구 대비 방문자 수, 평균 관람 횟수 | 실제로 즐기고 있는가? |
| **만족도** | 25% | 리뷰 감성분석 점수, 평균 평점, 재방문 의향 | 즐기고 나서 만족했는가? |
| **파급력** | 15% | 주변 소비 변화율, 관광객 유입 변화율 | 지역 사회에 도움이 되는가? |
""")

st.markdown("---")
st.caption("StellarCube Capstone Project - 문화 향유 활동의 사회적 효용 측정을 위한 영향력 지표 설계 및 평가 모델 개발")
