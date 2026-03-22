"""
문화 사회적 영향력 지수(CSII) 계산 모듈

종합 점수 = 0.30 x 접근성 + 0.30 x 참여도 + 0.25 x 만족도 + 0.15 x 파급력
"""
import pandas as pd
import numpy as np


# 가중치 설정
WEIGHTS = {
    "accessibility": 0.30,  # 접근성
    "engagement": 0.30,     # 참여도
    "satisfaction": 0.25,   # 만족도
    "impact": 0.15,         # 파급력
}


def min_max_normalize(series: pd.Series) -> pd.Series:
    """0~100 Min-Max 정규화"""
    min_val = series.min()
    max_val = series.max()
    if max_val == min_val:
        return pd.Series([50.0] * len(series), index=series.index)
    return ((series - min_val) / (max_val - min_val) * 100).round(1)


def calculate_accessibility(df: pd.DataFrame) -> pd.Series:
    """접근성 점수 계산: 시설밀도 + 1인당 예산 + 무료프로그램 비율"""
    s1 = min_max_normalize(df["facility_density"])
    s2 = min_max_normalize(df["budget_per_capita"])
    s3 = min_max_normalize(df["free_program_ratio"])
    return ((s1 * 0.4 + s2 * 0.3 + s3 * 0.3)).round(1)


def calculate_engagement(df: pd.DataFrame) -> pd.Series:
    """참여도 점수 계산: 관람률 + 인구대비 방문자 + 평균 관람횟수"""
    s1 = min_max_normalize(df["participation_rate"])
    s2 = min_max_normalize(df["visitors_per_capita"])
    s3 = min_max_normalize(df["avg_visit_count"])
    return ((s1 * 0.4 + s2 * 0.3 + s3 * 0.3)).round(1)


def calculate_satisfaction(df: pd.DataFrame) -> pd.Series:
    """만족도 점수 계산: 감성분석 + 평균평점 + 재방문율"""
    s1 = min_max_normalize(df["sentiment_score"])
    s2 = min_max_normalize(df["avg_rating"])
    s3 = min_max_normalize(df["revisit_rate"])
    return ((s1 * 0.4 + s2 * 0.3 + s3 * 0.3)).round(1)


def calculate_impact(df: pd.DataFrame) -> pd.Series:
    """파급력 점수 계산: 소비변화율 + 관광객변화율"""
    s1 = min_max_normalize(df["consumption_change"])
    s2 = min_max_normalize(df["tourist_change"])
    return ((s1 * 0.5 + s2 * 0.5)).round(1)


def calculate_csii(df: pd.DataFrame) -> pd.DataFrame:
    """
    종합 CSII 점수를 계산하여 df에 컬럼 추가 후 반환

    추가되는 컬럼:
    - accessibility_score: 접근성 점수 (0~100)
    - engagement_score: 참여도 점수 (0~100)
    - satisfaction_score: 만족도 점수 (0~100)
    - impact_score: 파급력 점수 (0~100)
    - csii_score: 종합 영향력 점수 (0~100)
    - csii_grade: 등급 (A ~ E)
    """
    result = df.copy()

    result["accessibility_score"] = calculate_accessibility(df)
    result["engagement_score"] = calculate_engagement(df)
    result["satisfaction_score"] = calculate_satisfaction(df)
    result["impact_score"] = calculate_impact(df)

    result["csii_score"] = (
        WEIGHTS["accessibility"] * result["accessibility_score"]
        + WEIGHTS["engagement"] * result["engagement_score"]
        + WEIGHTS["satisfaction"] * result["satisfaction_score"]
        + WEIGHTS["impact"] * result["impact_score"]
    ).round(1)

    # 등급 부여
    conditions = [
        result["csii_score"] >= 80,
        result["csii_score"] >= 60,
        result["csii_score"] >= 40,
        result["csii_score"] >= 20,
    ]
    grades = ["A", "B", "C", "D"]
    result["csii_grade"] = np.select(conditions, grades, default="E")

    return result


def get_grade_description(grade: str) -> str:
    """등급별 설명 반환"""
    descriptions = {
        "A": "문화 선도 지역 - 접근성/참여도/만족도 모두 우수",
        "B": "문화 성장 지역 - 전반적으로 양호, 일부 개선 필요",
        "C": "문화 보통 지역 - 평균 수준, 적극적 투자 필요",
        "D": "문화 취약 지역 - 기반 시설 및 프로그램 확충 필요",
        "E": "문화 소외 지역 - 긴급 문화 인프라 지원 필요",
    }
    return descriptions.get(grade, "")
