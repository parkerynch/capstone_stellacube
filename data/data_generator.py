"""
문화 향유 활동 사회적 영향력 평가 - 샘플 데이터 생성 모듈
"""
import pandas as pd
import numpy as np

np.random.seed(42)

# ============================================================
# 전국 주요 지역 데이터 (위도/경도 포함)
# ============================================================
REGIONS = [
    # 특별시/광역시
    {"region": "서울 종로구", "lat": 37.5735, "lon": 126.9790, "type": "특별시", "population": 149_000},
    {"region": "서울 강남구", "lat": 37.5172, "lon": 127.0473, "type": "특별시", "population": 543_000},
    {"region": "서울 마포구", "lat": 37.5663, "lon": 126.9014, "type": "특별시", "population": 374_000},
    {"region": "서울 용산구", "lat": 37.5324, "lon": 126.9900, "type": "특별시", "population": 228_000},
    {"region": "서울 성동구", "lat": 37.5634, "lon": 127.0370, "type": "특별시", "population": 303_000},
    {"region": "부산 해운대구", "lat": 35.1631, "lon": 129.1636, "type": "광역시", "population": 411_000},
    {"region": "부산 중구", "lat": 35.1064, "lon": 129.0324, "type": "광역시", "population": 42_000},
    {"region": "대구 중구", "lat": 35.8691, "lon": 128.6062, "type": "광역시", "population": 78_000},
    {"region": "대구 수성구", "lat": 35.8583, "lon": 128.6308, "type": "광역시", "population": 422_000},
    {"region": "인천 연수구", "lat": 37.4101, "lon": 126.6783, "type": "광역시", "population": 370_000},
    {"region": "인천 중구", "lat": 37.4736, "lon": 126.6215, "type": "광역시", "population": 120_000},
    {"region": "광주 동구", "lat": 35.1460, "lon": 126.9234, "type": "광역시", "population": 94_000},
    {"region": "대전 유성구", "lat": 36.3622, "lon": 127.3561, "type": "광역시", "population": 352_000},
    {"region": "울산 중구", "lat": 35.5684, "lon": 129.3320, "type": "광역시", "population": 218_000},
    {"region": "세종시", "lat": 36.4801, "lon": 127.2590, "type": "특별자치시", "population": 380_000},
    # 경기도
    {"region": "수원시", "lat": 37.2636, "lon": 127.0286, "type": "경기도", "population": 1_186_000},
    {"region": "고양시", "lat": 37.6584, "lon": 126.8320, "type": "경기도", "population": 1_073_000},
    {"region": "용인시", "lat": 37.2411, "lon": 127.1776, "type": "경기도", "population": 1_082_000},
    {"region": "성남시", "lat": 37.4201, "lon": 127.1265, "type": "경기도", "population": 930_000},
    # 강원도
    {"region": "춘천시", "lat": 37.8813, "lon": 127.7298, "type": "강원도", "population": 282_000},
    {"region": "강릉시", "lat": 37.7519, "lon": 128.8761, "type": "강원도", "population": 213_000},
    # 충청도
    {"region": "천안시", "lat": 36.8151, "lon": 127.1139, "type": "충청남도", "population": 657_000},
    {"region": "청주시", "lat": 36.6424, "lon": 127.4890, "type": "충청북도", "population": 846_000},
    # 전라도
    {"region": "전주시", "lat": 35.8242, "lon": 127.1480, "type": "전라북도", "population": 656_000},
    {"region": "여수시", "lat": 34.7604, "lon": 127.6622, "type": "전라남도", "population": 278_000},
    {"region": "순천시", "lat": 34.9506, "lon": 127.4872, "type": "전라남도", "population": 280_000},
    # 경상도
    {"region": "포항시", "lat": 36.0190, "lon": 129.3435, "type": "경상북도", "population": 502_000},
    {"region": "경주시", "lat": 35.8562, "lon": 129.2247, "type": "경상북도", "population": 254_000},
    {"region": "창원시", "lat": 35.2280, "lon": 128.6811, "type": "경상남도", "population": 1_037_000},
    {"region": "통영시", "lat": 34.8544, "lon": 128.4330, "type": "경상남도", "population": 127_000},
    # 제주도
    {"region": "제주시", "lat": 33.4996, "lon": 126.5312, "type": "제주도", "population": 492_000},
    {"region": "서귀포시", "lat": 33.2541, "lon": 126.5600, "type": "제주도", "population": 183_000},
]

# ============================================================
# 문화시설 유형
# ============================================================
FACILITY_TYPES = ["박물관", "미술관", "공연장", "도서관", "문화센터"]

FACILITY_NAMES = {
    "박물관": ["국립중앙박물관", "전쟁기념관", "국립민속박물관", "대한민국역사박물관", "국립경주박물관",
              "부산박물관", "대구박물관", "인천시립박물관", "광주시립민속박물관", "울산박물관"],
    "미술관": ["국립현대미술관", "서울시립미술관", "리움미술관", "부산시립미술관", "대구미술관",
              "광주시립미술관", "제주도립미술관", "경기도미술관", "전북도립미술관", "아르코미술관"],
    "공연장": ["세종문화회관", "예술의전당", "국립극장", "LG아트센터", "블루스퀘어",
              "부산문화회관", "대구오페라하우스", "성남아트센터", "고양아람누리", "전주소리문화관"],
    "도서관": ["국립중앙도서관", "서울도서관", "부산시립시민도서관", "대구도서관", "인천광역시립도서관",
              "광주시립도서관", "대전한밭도서관", "수원시립도서관", "춘천시립도서관", "제주시립도서관"],
    "문화센터": ["서울문화재단", "부산문화재단", "대구문화예술회관", "인천문화예술회관", "광주문화재단",
               "대전문화재단", "세종문화예술회관", "수원문화재단", "전주문화재단", "제주문화예술재단"],
}


def generate_region_data() -> pd.DataFrame:
    """전국 지역별 문화 영향력 데이터 생성"""
    records = []
    for r in REGIONS:
        pop_factor = min(r["population"] / 500_000, 1.5)
        is_metro = r["type"] in ["특별시", "광역시"]

        # 접근성 세부지표
        facility_count = int(np.random.normal(15 * pop_factor + (10 if is_metro else 0), 5))
        facility_count = max(3, facility_count)
        facility_density = round(facility_count / (r["population"] / 10_000), 2)
        culture_budget = int(np.random.normal(50_000 * pop_factor + (20_000 if is_metro else 0), 10_000))
        budget_per_capita = round(culture_budget / (r["population"] / 1_000), 1)
        free_program_ratio = round(np.clip(np.random.normal(0.35 + (0.1 if is_metro else 0), 0.1), 0.1, 0.8), 2)

        # 참여도 세부지표
        participation_rate = round(np.clip(np.random.normal(72 + (8 if is_metro else 0), 10), 30, 95), 1)
        visitors_per_capita = round(np.clip(np.random.normal(2.5 * pop_factor + (1 if is_metro else 0), 0.8), 0.5, 6.0), 2)
        avg_visit_count = round(np.clip(np.random.normal(5.2 + (1.5 if is_metro else 0), 1.5), 1.0, 12.0), 1)

        # 만족도 세부지표
        sentiment_score = round(np.clip(np.random.normal(0.68 + (0.05 if is_metro else 0), 0.1), 0.3, 0.95), 2)
        avg_rating = round(np.clip(np.random.normal(4.1 + (0.2 if is_metro else 0), 0.3), 2.5, 5.0), 1)
        revisit_rate = round(np.clip(np.random.normal(0.55 + (0.1 if is_metro else 0), 0.12), 0.2, 0.9), 2)

        # 파급력 세부지표
        consumption_change = round(np.clip(np.random.normal(5.0 + (3 if is_metro else 0), 4), -5, 20), 1)
        tourist_change = round(np.clip(np.random.normal(8.0 + (5 if is_metro else 0), 6), -10, 30), 1)

        records.append({
            "region": r["region"],
            "lat": r["lat"],
            "lon": r["lon"],
            "region_type": r["type"],
            "population": r["population"],
            # 접근성
            "facility_count": facility_count,
            "facility_density": facility_density,
            "culture_budget": culture_budget,
            "budget_per_capita": budget_per_capita,
            "free_program_ratio": free_program_ratio,
            # 참여도
            "participation_rate": participation_rate,
            "visitors_per_capita": visitors_per_capita,
            "avg_visit_count": avg_visit_count,
            # 만족도
            "sentiment_score": sentiment_score,
            "avg_rating": avg_rating,
            "revisit_rate": revisit_rate,
            # 파급력
            "consumption_change": consumption_change,
            "tourist_change": tourist_change,
        })

    return pd.DataFrame(records)


def generate_facility_data() -> pd.DataFrame:
    """문화시설별 감성분석 결과 데이터 생성"""
    records = []
    for ftype, names in FACILITY_NAMES.items():
        for name in names:
            total_reviews = int(np.random.uniform(200, 5000))
            pos_ratio = np.clip(np.random.normal(0.65, 0.12), 0.3, 0.9)
            neg_ratio = np.clip(np.random.normal(0.15, 0.06), 0.05, 0.35)
            neu_ratio = 1.0 - pos_ratio - neg_ratio
            if neu_ratio < 0:
                neu_ratio = 0.05
                pos_ratio = 1.0 - neg_ratio - neu_ratio

            region = np.random.choice([r["region"] for r in REGIONS])

            records.append({
                "facility_name": name,
                "facility_type": ftype,
                "region": region,
                "total_reviews": total_reviews,
                "positive_count": int(total_reviews * pos_ratio),
                "negative_count": int(total_reviews * neg_ratio),
                "neutral_count": int(total_reviews * neu_ratio),
                "avg_rating": round(np.clip(np.random.normal(4.1, 0.4), 2.5, 5.0), 1),
                "sentiment_score": round(np.clip(np.random.normal(0.7, 0.12), 0.3, 0.95), 2),
            })

    return pd.DataFrame(records)


def generate_trend_data() -> pd.DataFrame:
    """2019~2024 연도별 문화 향유 트렌드 데이터 생성"""
    years = list(range(2019, 2025))

    # 코로나 영향 반영: 2020-2021 급감, 2022~ 회복
    base_participation = [72.0, 45.2, 52.8, 66.3, 74.5, 78.1]
    base_visitors = [125_000, 58_000, 72_000, 105_000, 132_000, 145_000]
    base_satisfaction = [3.8, 3.5, 3.6, 3.9, 4.1, 4.2]
    base_budget = [42_000, 38_000, 40_000, 45_000, 50_000, 55_000]

    records = []
    for i, year in enumerate(years):
        records.append({
            "year": year,
            "participation_rate": round(base_participation[i] + np.random.normal(0, 1.5), 1),
            "total_visitors": int(base_visitors[i] * (1 + np.random.normal(0, 0.05))),
            "avg_satisfaction": round(base_satisfaction[i] + np.random.normal(0, 0.1), 2),
            "culture_budget_avg": int(base_budget[i] * (1 + np.random.normal(0, 0.03))),
            "facility_count_total": int(8000 + i * 120 + np.random.normal(0, 50)),
            "sentiment_positive_ratio": round(np.clip(0.60 + i * 0.02 + np.random.normal(0, 0.02), 0.5, 0.85), 2),
        })

    return pd.DataFrame(records)


if __name__ == "__main__":
    region_df = generate_region_data()
    facility_df = generate_facility_data()
    trend_df = generate_trend_data()

    region_df.to_csv("data/region_data.csv", index=False, encoding="utf-8-sig")
    facility_df.to_csv("data/facility_data.csv", index=False, encoding="utf-8-sig")
    trend_df.to_csv("data/trend_data.csv", index=False, encoding="utf-8-sig")
    print("데이터 생성 완료!")
