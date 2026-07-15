# main.py
import asyncio
import time
import httpx
import pandas as pd
from models import WeatherModel, CountryModel, IpInfoModel

# =====================================================================
# [기능 1] API 주소로 직접 찾아가서 데이터를 수집하는 비동기 함수 정의
# =====================================================================

async def fetch_weather(client: httpx.AsyncClient) -> dict:
    """Open-Meteo API에서 서울의 3일간 시간대별 기온과 강수확률 데이터를 비동기로 수집합니다."""
    url = "https://api.open-meteo.com/v1/forecast?latitude=37.5665&longitude=126.9780&hourly=temperature_2m,precipitation_probability&forecast_days=3&timezone=Asia/Seoul"
    response = await client.get(url)
    return response.json()

async def fetch_country(client: httpx.AsyncClient) -> dict:
    """countries.dev API(보완 공지 대체 API)에서 한국(KR) 국가 정보를 비동기로 수집합니다."""
    url = "https://countries.dev/alpha/KR"
    response = await client.get(url)
    return response.json()

async def fetch_ip_info(client: httpx.AsyncClient) -> dict:
    """ip-api API에서 특정 IP(8.8.8.8)의 지리 정보 데이터를 비동기로 수집합니다."""
    url = "http://ip-api.com/json/8.8.8.8"
    response = await client.get(url)
    return response.json()


# =====================================================================
# [기능 2] 메인 파이프라인 엔진 (동시 수집 -> 검증 -> CSV/Parquet 읽고 쓰기 성능 비교)
# =====================================================================

async def main():
    print("🚀 [1단계] 비동기 데이터 동시 수집 프로세스 가동...")
    
    start_time = time.time()
    # 효율적인 리소스 관리를 위해 httpx.AsyncClient 연결 통로를 열어줍니다.
    async with httpx.AsyncClient() as client:
        # [핵심] asyncio.gather()를 사용하여 3개의 외부 API를 병렬로 동시 수집하여 성능을 극대화합니다.
        weather_raw, country_raw, ip_raw = await asyncio.gather(
            fetch_weather(client),
            fetch_country(client),
            fetch_ip_info(client)
        )
    collect_time = time.time() - start_time
    print(f"✅ [수집 완료] 3개 API 동시 수집 프로세스 종료 (걸린 시간: {collect_time:.4f}초)")

    print("\n🛡️ [2단계] 수집된 데이터의 완결성 검증 (Pydantic v2 모델 적용)...")
    try:
        # models.py에 명시된 엄격한 데이터 타입 규칙을 통과시키며 안정성을 검증합니다.
        weather_data = WeatherModel(**weather_raw)
        print("- 서울 날씨 실시간 데이터 검증 통과! ✅")
        
        country_data = CountryModel(**country_raw)
        print(f"- 신규 보완 국가 정보 검증 통과! ({country_data.name}) ✅") # country_data 사용처 추가
        
        ip_data = IpInfoModel(**ip_raw)
        print(f"- 구글 IP 기반 지리 정보 검증 통과! ({ip_data.query}) ✅") # ip_data 사용처 추가
    except Exception as e:
        # 만약 스키마가 일치하지 않거나 누락이 생기면 안전하게 예외처리 및 리턴합니다.
        print(f"❌ 데이터 스키마 검증 오류 발생: {e}")
        return

    # [3단계] 검증 완료된 대량의 시계열 날씨 데이터를 데이터프레임 구조로 가공
    df_data = {
        "time": weather_data.hourly.time,
        "temperature": weather_data.hourly.temperature_2m,
        "precipitation": weather_data.hourly.precipitation_probability
    }
    df = pd.DataFrame(df_data)
    
    print("\n📊 가공 완료된 구조화 데이터 미리보기 (상위 5개 레코드):")
    print(df.head())

    # [4단계] CSV와 Parquet 형식의 쓰기(Write) 및 읽기(Read) 수행 속도 교차 측정
    print("\n💾 [4단계] CSV 및 Parquet 포맷 저장 및 읽기 입출력(I/O) 성능 측정 비교...")
    
    # 1) CSV 포맷 입출력 성능 평가
    start_csv_write = time.time()
    df.to_csv("seoul_weather.csv", index=False)
    csv_write_time = time.time() - start_csv_write

    start_csv_read = time.time()
    _ = pd.read_csv("seoul_weather.csv")
    csv_read_time = time.time() - start_csv_read

    # 2) Parquet 포맷 입출력 성능 평가 (압축 알고리즘 기반)
    start_pq_write = time.time()
    df.to_parquet("seoul_weather.parquet", index=False)
    pq_write_time = time.time() - start_pq_write

    start_pq_read = time.time()
    _ = pd.read_parquet("seoul_weather.parquet")
    pq_read_time = time.time() - start_pq_read

    # 3) 성능 비교 종합 대시보드 출력
    print("=" * 55)
    print(f"📄 [CSV 포맷]     쓰기 시간: {csv_write_time:.6f}초 | 읽기 시간: {csv_read_time:.6f}초")
    print(f"📦 [Parquet 포맷]  쓰기 시간: {pq_write_time:.6f}초 | 읽기 시간: {pq_read_time:.6f}초")
    print("=" * 55)

    # 보고서 작성에 필요한 핵심 정보 정리용 메모 출력
    print("\n💡 [보고서 의견 작성 가이드라인] CSV 대비 Parquet를 필수로 채택해야 하는 이유:")
    print("1. 파일 크기 최적화: Parquet는 칼럼 지향식 저장과 높은 압축률로 용량을 적게 차지합니다.")
    print("2. 데이터 스키마 보존: CSV와 달리 각 열의 데이터 타입(소수점, 문자열 등)을 파일 자체에 안전하게 보존합니다.")
    print("3. 대용량 분석 최적화: 쿼리에 필요한 특정 열만 골라 읽을 수 있어서 대용량 처리 속도가 압도적으로 뛰어납니다.")

if __name__ == "__main__":
    asyncio.run(main())