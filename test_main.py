# test_main.py
import pytest
from pydantic import ValidationError
from models import CountryModel  # 안 쓰는 IpInfoModel 임포트를 제거했습니다.

# =====================================================================
# 테스트 1: 정상적인 국가 데이터가 들어왔을 때 통과하는지 검사
# =====================================================================
def test_country_model_success():
    # 실제 API가 주는 규격과 동일한 정상 데이터셋을 만들어 봅니다.
    valid_data = {
        "alpha2Code": "KR",
        "alpha3Code": "KOR",
        "name": "South Korea",
        "capital": "Seoul",
        "population": 51269185
    }
    # 검사 시작
    model = CountryModel(**valid_data)
    
    # 올바르게 들어갔는지 값 확인
    assert model.alpha2Code == "KR"
    assert model.name == "South Korea"

# =====================================================================
# 테스트 2: 잘못된 데이터(타입 오류)가 들어왔을 때 에러를 잘 잡아내는지 검사
# =====================================================================
def test_country_model_validation_error():
    # 인구수(population)에 숫자 대신 '백만명'이라는 텍스트 글자를 넣어 봅니다 (오류 유도)
    invalid_data = {
        "alpha2Code": "KR",
        "alpha3Code": "KOR",
        "name": "South Korea",
        "capital": "Seoul",
        "population": "백만명"  # <--- 숫자가 들어가야 하는 곳에 글자를 넣었습니다!
    }
    
    # 이 경우 Pydantic 검문소에서 ValidationError 에러를 꼭 뱉어내야 성공입니다.
    with pytest.raises(ValidationError):
        CountryModel(**invalid_data)