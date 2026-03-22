"""
1페이지: 전국 현황 - 지도 히트맵
"""
import streamlit as st
import plotly.express as px
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from data.data_generator import generate_region_data
from data.index_calculator import calculate_csii

st.set_page_config(page_title="전국 현황", page_icon="", layout="wide")

@st.cache_data
def load_data():
    df = generate_region_data()
    df = calculate_csii(df)
    return df

df = load_data()

st.markdown("# 전국 문화 영향력 현황 지도")
st.markdown("지역별 CSII 종합 점수를 지도 위에 시각화합니다. 원이 클수록 점수가 높은 지역입니다.")
st.markdown("---")

# ── 필터 ──
with st.sidebar:
    st.markdown("### 필터")
    score_range = st.slider("CSII 점수 범위", 0, 100, (0, 100))
    region_types = st.multiselect(
        "지역 유형",
        df["region_type"].unique().tolist(),
        default=df["region_type"].unique().tolist(),
    )

filtered = df[
    (df["csii_score"] >= score_range[0])
    & (df["csii_score"] <= score_range[1])
    & (df["region_type"].isin(region_types))
]

# ── 지도 히트맵 ──
fig_map = px.scatter_mapbox(
    filtered,
    lat="lat",
    lon="lon",
    size="csii_score",
    color="csii_score",
    color_continuous_scale="RdYlGn",
    range_color=[20, 90],
    size_max=30,
    hover_name="region",
    hover_data={
        "csii_score": ":.1f",
        "csii_grade": True,
        "accessibility_score": ":.1f",
        "engagement_score": ":.1f",
        "satisfaction_score": ":.1f",
        "impact_score": ":.1f",
        "lat": False,
        "lon": False,
    },
    labels={
        "csii_score": "종합점수",
        "csii_grade": "등급",
        "accessibility_score": "접근성",
        "engagement_score": "참여도",
        "satisfaction_score": "만족도",
        "impact_score": "파급력",
    },
    mapbox_style="carto-positron",
    center={"lat": 36.0, "lon": 127.5},
    zoom=6.3,
)
fig_map.update_layout(
    height=650,
    margin=dict(l=0, r=0, t=0, b=0),
    coloraxis_colorbar=dict(title="CSII 점수"),
)
st.plotly_chart(fig_map, use_container_width=True)

# ── 하단 데이터 테이블 ──
st.markdown("### 전체 지역 데이터")
display_df = filtered[
    ["region", "region_type", "csii_score", "csii_grade",
     "accessibility_score", "engagement_score", "satisfaction_score", "impact_score",
     "facility_count", "population"]
].sort_values("csii_score", ascending=False).reset_index(drop=True)
display_df.index = display_df.index + 1
display_df.columns = [
    "지역", "지역유형", "종합점수", "등급",
    "접근성", "참여도", "만족도", "파급력",
    "시설수", "인구"
]
st.dataframe(display_df, use_container_width=True, height=400)
