"""
3페이지: 감성분석 결과 시각화
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from data.data_generator import generate_facility_data

st.set_page_config(page_title="감성분석", page_icon="", layout="wide")

@st.cache_data
def load_data():
    return generate_facility_data()

df = load_data()

st.markdown("# 문화시설 리뷰 감성분석 결과")
st.markdown("문화시설 이용자 리뷰의 긍정/부정/중립 비율과 감성 점수를 분석합니다.")
st.markdown("---")

# ── 필터 ──
with st.sidebar:
    st.markdown("### 필터")
    selected_types = st.multiselect(
        "시설 유형",
        df["facility_type"].unique().tolist(),
        default=df["facility_type"].unique().tolist(),
    )

filtered = df[df["facility_type"].isin(selected_types)]

# ── 상단: KPI + 전체 긍부정 비율 ──
total_pos = filtered["positive_count"].sum()
total_neg = filtered["negative_count"].sum()
total_neu = filtered["neutral_count"].sum()
total_all = total_pos + total_neg + total_neu

col1, col2, col3, col4 = st.columns(4)
col1.metric("분석 시설 수", f"{len(filtered)}개")
col2.metric("총 리뷰 수", f"{total_all:,}건")
col3.metric("평균 감성점수", f"{filtered['sentiment_score'].mean():.2f}")
col4.metric("평균 평점", f"{filtered['avg_rating'].mean():.1f} / 5.0")

st.markdown("---")

# ── 도넛 차트 + 시설유형별 막대 ──
col_left, col_right = st.columns([1, 1])

with col_left:
    st.markdown("### 전체 리뷰 감성 비율")
    fig_donut = go.Figure(data=[go.Pie(
        labels=["긍정", "부정", "중립"],
        values=[total_pos, total_neg, total_neu],
        hole=0.5,
        marker_colors=["#2ecc71", "#e74c3c", "#95a5a6"],
        textinfo="label+percent",
        textfont_size=14,
    )])
    fig_donut.update_layout(
        height=400,
        margin=dict(l=20, r=20, t=20, b=20),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5),
    )
    st.plotly_chart(fig_donut, use_container_width=True)

with col_right:
    st.markdown("### 시설 유형별 평균 감성점수")
    type_avg = filtered.groupby("facility_type")["sentiment_score"].mean().sort_values(ascending=True).reset_index()
    type_avg.columns = ["시설유형", "감성점수"]
    fig_bar = px.bar(
        type_avg,
        x="감성점수",
        y="시설유형",
        orientation="h",
        color="감성점수",
        color_continuous_scale="RdYlGn",
        range_color=[0.4, 0.9],
    )
    fig_bar.update_layout(
        height=400,
        margin=dict(l=20, r=20, t=20, b=20),
        showlegend=False,
        xaxis_range=[0, 1],
    )
    st.plotly_chart(fig_bar, use_container_width=True)

st.markdown("---")

# ── 시설별 감성점수 분포 ──
st.markdown("### 시설별 감성점수 분포")
fig_box = px.box(
    filtered,
    x="facility_type",
    y="sentiment_score",
    color="facility_type",
    labels={"facility_type": "시설 유형", "sentiment_score": "감성 점수"},
    color_discrete_sequence=px.colors.qualitative.Set2,
)
fig_box.update_layout(
    height=400,
    margin=dict(l=20, r=20, t=20, b=40),
    showlegend=False,
    yaxis_range=[0, 1],
)
st.plotly_chart(fig_box, use_container_width=True)

# ── 시설별 상세 테이블 ──
st.markdown("### 시설별 상세 데이터")
display_df = filtered[[
    "facility_name", "facility_type", "region", "total_reviews",
    "positive_count", "negative_count", "neutral_count",
    "avg_rating", "sentiment_score"
]].sort_values("sentiment_score", ascending=False).reset_index(drop=True)
display_df.index = display_df.index + 1
display_df.columns = [
    "시설명", "유형", "지역", "총리뷰수",
    "긍정", "부정", "중립",
    "평점", "감성점수"
]
st.dataframe(display_df, use_container_width=True, height=400)
