"""
2페이지: 지역 비교 - 레이더 차트
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from data.data_generator import generate_region_data
from data.index_calculator import calculate_csii

st.set_page_config(page_title="지역 비교", page_icon="", layout="wide")

@st.cache_data
def load_data():
    df = generate_region_data()
    df = calculate_csii(df)
    return df

df = load_data()

st.markdown("# 지역 간 문화 영향력 비교")
st.markdown("2~4개 지역을 선택해서 접근성/참여도/만족도/파급력을 레이더 차트로 비교합니다.")
st.markdown("---")

# ── 지역 선택 ──
with st.sidebar:
    st.markdown("### 비교할 지역 선택")
    selected_regions = st.multiselect(
        "지역 선택 (2~4개)",
        df["region"].tolist(),
        default=["서울 강남구", "부산 해운대구", "전주시"],
        max_selections=4,
    )

if len(selected_regions) < 2:
    st.warning("비교를 위해 2개 이상의 지역을 선택해주세요.")
    st.stop()

selected_df = df[df["region"].isin(selected_regions)]
categories = ["접근성", "참여도", "만족도", "파급력"]
score_cols = ["accessibility_score", "engagement_score", "satisfaction_score", "impact_score"]

# ── 레이더 차트 ──
colors = ["#3498db", "#e74c3c", "#2ecc71", "#f39c12"]
fig_radar = go.Figure()

for i, (_, row) in enumerate(selected_df.iterrows()):
    values = [row[c] for c in score_cols]
    values.append(values[0])  # 닫기
    fig_radar.add_trace(go.Scatterpolar(
        r=values,
        theta=categories + [categories[0]],
        fill="toself",
        name=f"{row['region']} ({row['csii_score']}점)",
        line_color=colors[i % len(colors)],
        opacity=0.7,
    ))

fig_radar.update_layout(
    polar=dict(
        radialaxis=dict(visible=True, range=[0, 100]),
    ),
    height=500,
    margin=dict(l=80, r=80, t=40, b=40),
    legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
)

st.plotly_chart(fig_radar, use_container_width=True)

# ── 상세 비교 테이블 ──
st.markdown("### 상세 점수 비교")
compare_df = selected_df[
    ["region", "csii_score", "csii_grade"] + score_cols + [
        "facility_count", "population", "participation_rate", "avg_rating", "sentiment_score"
    ]
].reset_index(drop=True)
compare_df.columns = [
    "지역", "종합점수", "등급", "접근성", "참여도", "만족도", "파급력",
    "시설수", "인구", "관람률(%)", "평균평점", "감성점수"
]
st.dataframe(compare_df, use_container_width=True)

# ── 막대 차트 비교 ──
st.markdown("### 차원별 점수 비교")
bar_data = []
for _, row in selected_df.iterrows():
    for cat, col in zip(categories, score_cols):
        bar_data.append({"지역": row["region"], "차원": cat, "점수": row[col]})

import pandas as pd
bar_df = pd.DataFrame(bar_data)

fig_bar = px.bar(
    bar_df,
    x="차원",
    y="점수",
    color="지역",
    barmode="group",
    color_discrete_sequence=colors,
)
fig_bar.update_layout(
    height=400,
    margin=dict(l=20, r=20, t=20, b=40),
    yaxis_range=[0, 100],
)
st.plotly_chart(fig_bar, use_container_width=True)
