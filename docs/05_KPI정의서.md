# KPI정의서

> my_kimchi_vision | 설계 초안 v0.1 | 2026-12-04 | 검토 전

## 초기 지표
| KPI | 계산 | 원본 |
|---|---|---|
| 전체 검사 결과 수 | Event COUNT | event_id |
| 정상 수 | OK COUNT | decision |
| 불량 수 | NG COUNT | decision |
| 판정불가 수 | UNKNOWN COUNT | decision |
| 불량 판정률 | NG/(OK+NG)×100 | decision |
| 판정불가율 | UNKNOWN/전체 Event×100 | decision |
| 검출 수 | DetectionResult COUNT | detection_id |
| 유형별 검출 수 | class_id별 COUNT | DetectionResult, DefectClass |

## 확장 지표 (초기 화면 필수 아님)
작업 실패율 = FAILED Job / (SUCCESS+FAILED Job) ×100. 평균 추론시간 = NULL 제외 inference_ms 평균(순수 모델 호출 구간, HTTP 응답시간과 다름). 장치/모델별 검사 수는 Event→Job FK로 집계한다.

## 공통 규칙
KST 날짜, 시작일·종료일 포함, Event 기준 recorded_at; 실패율은 Job created_at 기준으로 별도 집계. Mock 제외. 분모 0은 NULL/N/A. 검출 수는 제품 불량 수가 아니다. OK 비율은 모델 정확도가 아니다. mAP/Recall/FP/FN은 별도 정답 데이터로 평가한다.

예시: OK 2, NG 1, UNKNOWN 1, FAILED 1, NG 검출 3개라면 결과 수 4, 불량 판정률 33.33%, 판정불가율 25%, 실패율 20%, 검출 수 3.
