# DataMart설계서

> my_kimchi_vision | 설계 초안 v0.1 | 2026-12-04 | 검토 전

## 구조
개인 ERD의 Data Mart는 날짜별 집계 파일로 구현하는 안이다. 강의 DB 가이드의 Parquet/JSON 방식을 따른다. API 강의의 일별/유형별 통계 테이블 대신 파일을 조회하는 서비스로 연결한다. 별도 ORM 통계 테이블은 추가하지 않는다.

| 산출물 | Grain | 컬럼 |
|---|---|---|
| mart_daily.parquet / JSON | KST 날짜 1행 | date, total_count, ok_count, ng_count, unknown_count, detection_count |
| mart_defect.parquet / JSON (추가 제안) | KST 날짜 + class_id 1행 | date, class_id, class_name, detection_count |

날짜별 논리 키 date, 유형별 논리 키 date+class_id. 파일이므로 DB PK는 없지만 중복 행 금지. API-07은 기간 내 날짜별 유형 건수를 합산한다.

## 파이프라인
PostgreSQL ORM 추출 → Bronze JSONL(원본 추출) → Silver Parquet(자료형/시간대 정리) → Gold/Mart 집계 → DRF → Chart.js. 초기에는 동일 집계 작업으로 각 파일을 생성해도 된다. LakehouseRaw는 개별 요청 원본 참조이며 Bronze 추출 파일과 동일 개념이 아니다.

## 생성·갱신 제안
초기 관리자 집계 명령으로 전체 재생성, 중복 append 금지, 임시 파일 생성 후 교체. API는 최신 성공 산출물 조회. 생성 시각을 함께 기록하는 메타 JSON 제안. 파일 미생성은 503, 빈 집계는 200 []. Mock 제외. 조회 기간은 KST 포함 범위. MartSnapshot은 현재 ERD에 없으므로 추가하지 않는다.

## 정합성
일별 total_count=ok_count+ng_count+unknown_count. 일별 detection_count=유형별 count 합계. 실패 Job은 결과 수에 포함하지 않는다. 불량 판정률은 API에서 NG/(OK+NG) 계산, 분모 0은 null. 실제 집계 검증은 10 참조.
