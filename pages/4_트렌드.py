"""
4페이지: 연도별 트렌드 분석
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from data.data_generator import generate_trend_data

st.set_page_config(page_title="트렌드", page_icon="", layout="wide")

@st.cache_data
def load_data():
    return generate_trend_data()

df = load_data()

st.markdown("# 문화 향유 연도별 트렌드")
st.markdown("2019~2024년 문화 향유 관련 주요 지표의 변화 추이를 분석합니다.")
st.markdown("---")

# ── KPI: 최신 연도 vs 전년 대비 ──
latest = df.iloc[-1]
prev = df.iloc[-2]

col1, col2, col3, col4 = st.columns(4)
col1.metric(
    "관람률",
    f"{latest['participation_rate']}%",
    f"{latest['participation_rate'] - prev['participation_rate']:+.1f}%p",
)
col2.metric(
    "총 방문자",
    f"{latest['total_visitors']:,}천명",
    f"{(latest['total_visitors'] - prev['total_visitors'])/1000:+.0f}천명",
)
col3.metric(
    "평균 만족도",
    f"{latest['avg_satisfaction']:.1f}",
    f"{latest['avg_satisfaction'] - prev['avg_satisfaction']:+.2f}",
)
col4.metric(
    "문화시설 수",
    f"{latest['facility_count_total']:,}개",
    f"{latest['facility_count_total'] - prev['facility_count_total']:+.0f}개",
)

st.markdown("---")

# ── 관람률 추이 ──
col_left, col_right = st.columns(2)

with col_left:
    st.markdown("### 문화예술 관람률 추이")
    fig1 = px.line(
        df, x="year", y="participation_rate",
        markers=True,
        labels={"year": "연도", "participation_rate": "관람률 (%)"},
    )
    fig1.update_traces(line_color="#3498db", line_width=3, marker_size=10)
    fig1.update_layout(
        height=350,
        margin=dict(l=20, r=20, t=20, b=40),
        yaxis_range=[30, 90],
    )
    # 코로나 구간 표시
    fig1.add_vrect(x0=2019.5, x1=2021.5, fillcolor="red", opacity=0.08,
                   annotation_text="COVID-19", annotation_position="top left")
    st.plotly_chart(fig1, use_container_width=True)

with col_right:
    st.markdown("### 총 방문자 수 추이")
    fig2 = px.bar(
        df, x="year", y="total_visitors",
        labels={"year": "연도", "total_visitors": "방문자 (천명)"},
        color="total_visitors",
        color_continuous_scale="Blues",
    )
    fig2.update_layout(
        height=350,
        margin=dict(l=20, r=20, t=20, b=40),
        showlegend=False,
    )
    fig2.add_vrect(x0=2019.5, x1=2021.5, fillcolor="red", opacity=0.08)
    st.plotly_chart(fig2, use_container_width=True)

st.markdown("---")

# ── 만족도 + 긍정 비율 추이 ──
col_left2, col_right2 = st.columns(2)

with col_left2:
    st.markdown("### 이용자 만족도 추이")
    fig3 = px.line(
        df, x="year", y="avg_satisfaction",
        markers=True,
        labels={"year": "연도", "avg_satisfaction": "만족도 (5점 만점)"},
    )
    fig3.update_traces(line_color="#2ecc71", line_width=3, marker_size=10)
    fig3.update_layout(
        height=350,
        margin=dict(l=20, r=20, t=20, b=40),
        yaxis_range=[3.0, 4.5],
    )
    st.plotly_chart(fig3, use_container_width=True)

with col_right2:
    st.markdown("### 리뷰 긍정 비율 추이")
    fig4 = px.area(
        df, x="year", y="sentiment_positive_ratio",
        labels={"year": "연도", "sentiment_positive_ratio": "긍정 비율"},
    )
    fig4.update_traces(line_color="#f39c12", fillcolor="rgba(243,156,18,0.3)")
    fig4.update_layout(
        height=350,
        margin=dict(l=20, r=20, t=20, b=40),
        yaxis_range=[0.4, 0.9],
        yaxis_tickformat=".0%",
    )
    st.plotly_chart(fig4, use_container_width=True)

st.markdown("---")

# ── 종합 지표 변화 테이블 ──
st.markdown("### 연도별 주요 지표 종합")
display_df = df.copy()
display_df.columns = [
    "연도", "관람률(%)", "총방문자(천명)", "평균만족도",
    "평균문화예산(백만)", "총시설수", "긍정비율"
]
display_df["연도"] = display_df["연도"].astype(str)
st.dataframe(display_df, use_container_width=True)

st.markdown("---")
st.markdown("""
**주요 인사이트:**
- 2020~2021년 COVID-19로 관람률과 방문자 수가 급감했으나, 2022년부터 빠르게 회복
- 만족도와 긍정 리뷰 비율은 코로나 이후 오히려 상승 추세 (시설 개선, 온라인 서비스 확대 효과)
- 문화시설 수는 꾸준히 증가하여 2024년 기준 약 8,600개 운영 중
""")
