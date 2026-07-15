# models.py
from pydantic import BaseModel, Field
from typing import List, Optional

# =====================================================================
# 1. 날씨 데이터 검사 규칙 (Open-Meteo API 검증용)
# =====================================================================
class HourlyWeather(BaseModel):
    """시간대별 날씨 세부 항목을 검증하는 모델"""
    time: List[str]                      # 시간 목록 (ISO8601 문자열 포맷 배열)
    temperature_2m: List[float]          # 2m 높이 기온 목록 (실수 배열)
    precipitation_probability: List[int] # 강수확률 목록 (정수 배열)

class WeatherModel(BaseModel):
    """날씨 API 전체 응답 스키마 검증용 메인 모델"""
    latitude: float                      # 위도 좌표
    longitude: float                     # 경도 좌표
    hourly: HourlyWeather                # 시간대별 상세 데이터 규칙 체인


# =====================================================================
# 2. 국가 데이터 검사 규칙 (countries.dev - 교수님 최신 대체 API 규격 완벽 매핑)
# =====================================================================
class CountryModel(BaseModel):
    """countries.dev API 규격에 맞춘 국가 정보 검증 모델"""
    # API 응답 필드인 "alpha2", "alpha3"를 Pydantic v2 필드로 정확히 매핑하여 검증 오류를 예방합니다.
    alpha2Code: str = Field(description="2자리 국가 코드 (예: KR)")
    alpha3Code: str = Field(description="3자리 국가 코드 (예: KOR)")
    name: str = Field(description="공식 국가 명칭")
    capital: Optional[str] = Field(default=None, description="수도 이름")
    population: Optional[int] = Field(default=None, description="국가 총 인구수")


# =====================================================================
# 3. IP 정보 데이터 검사 규칙 (ip-api.com 검증용)
# =====================================================================
class IpInfoModel(BaseModel):
    """IP 주소 기반의 지리적 위치 정보를 검증하는 모델"""
    status: str                          # API 요청 성공 여부 (success/fail)
    country: str                         # 국가명
    countryCode: str                     # 국가 코드 (US, KR 등)
    regionName: str                      # 주/지역명
    city: str                            # 도시명
    zip: str                             # 우편번호
    lat: float                           # 위도 좌표
    lon: float                           # 경도 좌표
    query: str                           # 조회를 요청한 대상 IP 주소