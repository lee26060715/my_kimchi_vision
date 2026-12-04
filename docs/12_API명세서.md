# API명세서

> my_kimchi_vision | 설계 초안 v0.1 | 2026-12-04 | 검토 전

## 공통 계약
Django 세션 로그인, POST CSRF. 일반 사용자는 본인 검사만, 관리자는 전체. ID 정수, 시간 ISO 8601, confidence 0~1. 인증 실패 401 또는 세션 인증 403, 권한 403, 타인 상세 404. 초기 페이지네이션/검색/수정/삭제 제외. 담당: 개인 개발자, v0.1.

| ID | Method / Endpoint | 화면·시점 | 권한 | View/action |
|---|---|---|---|---|
| API-01 | GET /api/v1/inspections/ | B 진입 | 로그인 | InspectionViewSet.list |
| API-02 | GET /api/v1/inspections/{id}/ | B 상세 | 본인/관리자 | InspectionViewSet.retrieve |
| API-03 | POST /api/v1/inspections/ | A 검사 시작 | 로그인 | InspectionViewSet.create |
| API-04 | GET /api/v1/devices/ | A 진입 | 로그인 | DeviceViewSet.list |
| API-05 | GET /api/v1/ai-models/ | A 진입 | 로그인 | AIModelViewSet.list |
| API-06 | GET /api/v1/statistics/daily/ | C 조회 | 관리자 | StatisticsViewSet.daily |
| API-07 | GET /api/v1/statistics/defects/ | C 조회 | 관리자 | StatisticsViewSet.defects |
| AI-01 | POST /predict/image | Django 내부 호출 | 서버 간 인증 | FastAPI router |

## API-01/02 공통 응답
GET body 없음. Job 기준 최신 ID 순, 본인 필터(관리자 예외), Event/Detection/DefectClass 조회. 목록은 배열(빈 경우 []), 상세는 객체. 성공 200, 상세 미존재/타인 404. 테스트 T08/09.
```json
{"id":101,"device_id":1,"model_id":2,"image_path":"/media/inspections/101.jpg","created_at":"2026-12-04T10:00:00+09:00","status":"SUCCESS","error_message":null,"result":{"id":205,"decision":"NG","inference_ms":42.0,"detections":[{"class_name":"insect","confidence":0.93,"bbox":[10,20,40,60]}]}}
```
result 없음은 null, 무검출은 detections []. image_path는 인증된 파일 제공 경로로 구현(예시 주소는 아직 미구현). 목록과 상세 출력 Serializer 재사용.

## API-03 검사 실행
```json
{"device_id":1,"model_id":2,"sample_key":"sample01"}
```
세 필드 필수, ID 정수·등록 확인, sample_key 문자열·서버 허용 목록 검증. 사용자와 경로는 서버 결정. 입력 검증 → Job 생성 → Mock(고정 검출 3개, 실제 활성 클래스 사용) 또는 AI → 응답 검증/판정 → Event/Detection/Raw 저장 → SUCCESS → 공통 객체 201. 결과 저장은 atomic, 실패 상태는 롤백 밖에서 기록. 파일 저장은 DB 트랜잭션과 별개이므로 실패 파일 정리 필요. 입력 400, AI 장애 503/504, 내부 저장 오류 500. 실패 응답 예시 `{"id":101,"status":"FAILED","error_message":"AI timeout"}` (Job 생성 이후). NG도 정상 처리면 201. 테스트 T01~07/16~18. Mock은 실제 모델과 분리.

## API-04/05 선택 목록
GET body 없음. Device/AIModel 조회, 200 `[ {"id":1,"name":"샘플 장치"} ]` 또는 `[{"id":2,"name":"YOLO11n"}]`. 초기에는 등록된 항목만 사용(활성 여부 필드 없음). 테스트: 등록값 일치, 미로그인 차단, 빈 배열.

## API-06/07 통계
Query 필수 `?start_date=2026-12-01&end_date=2026-12-04` (YYYY-MM-DD). 누락/형식/역전 400. Mart 파일 조회, 날짜 필터, 유형별 합산. 200 예시:
```json
[{"date":"2026-12-04","total":4,"ok":2,"ng":1,"unknown":1,"ng_rate":33.33,"detection_count":3}]
```
```json
[{"class_name":"insect","count":2},{"class_name":"branch","count":1}]
```
비관리자 403, 파일 미생성 503, 빈 기간 []. 테스트 T09~15. 강의 review 필드는 개인 ERD에 맞춰 unknown으로 변경 제안.

## AI-01 내부 추론 (초안)
POST multipart/form-data: file(JPG 필수), model_key(등록된 배포 모델 필수), conf(0~1, Django 등록 설정). FastAPI에서 모델 확인, 이미지 디코딩, YOLO 추론, 원본 픽셀 bbox 반환. 200 응답은 04 예시. 잘못된 이미지/모델 400 또는 요청 검증 422, 서버 오류 500. Django에서 연결 실패 503, timeout 504로 매핑. 서버 간 인증 방식/timeout/파일 크기 제한은 구현 전 확정. Mock 단계에서는 호출하지 않는다.

## 파일별 역할과 개발 순서
models.py: 07 ORM. urls.py: prefix/router. views.py: 권한 및 action. serializers.py: 입출력 검증/표현. services.py: 검사 실행과 통계 파일 조회 등 복합 로직. tests.py: 기능별 검증. 강의 순서대로 API-01부터 한 기능씩 완성한다. 단순 GET에 입력 Serializer/Service를 억지로 만들지 않는다.
