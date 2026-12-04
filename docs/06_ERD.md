# ERD

> my_kimchi_vision | 설계 초안 v0.1 | 2026-12-04 | 검토 전

## 개념 ERD
사용자·장치·모델은 검사 요청에 연결되고, 요청은 결과 및 원본 기록을 가진다. 결과는 여러 검출 상세를 가지며 각 상세는 유형 사전을 참조한다. 통계는 결과와 상세에서 집계한다.

```mermaid
flowchart TD
 U[User] --- J[InspectionJob]
 D[Device] --- J
 A[AIModel] --- J
 J --- E[InferenceEvent]
 J --- R[LakehouseRaw]
 E --- B[DetectionResult]
 C[DefectClass] --- B
 E -. 판정 집계 .-> M[Data Mart]
 B -. 검출 집계 .-> M
```
## 논리 ERD
```mermaid
erDiagram
 USER ||--o{ INSPECTION_JOB : requests
 DEVICE ||--o{ INSPECTION_JOB : uses
 AI_MODEL ||--o{ INSPECTION_JOB : runs
 INSPECTION_JOB ||--o| INFERENCE_EVENT : result
 INSPECTION_JOB ||--o| LAKEHOUSE_RAW : preserves
 INFERENCE_EVENT ||--o{ DETECTION_RESULT : contains
 DEFECT_CLASS ||--o{ DETECTION_RESULT : classifies
 USER {
 bigint user_id PK
 string username UK
 string role
 string password
 datetime date_joined
 }
 DEVICE {
 bigint device_id PK
 string device_code UK
 string device_name
 string device_type
 }
 AI_MODEL {
 bigint model_id PK
 string model_key UK
 string model_name
 string version
 int imgsz
 float conf
 }
 INSPECTION_JOB {
 bigint job_id PK
 bigint user_id FK
 bigint device_id FK
 bigint model_id FK
 string input_ref
 string status
 datetime created_at
 string error_message
 }
 INFERENCE_EVENT {
 bigint event_id PK
 bigint job_id FK,UK
 string decision
 datetime recorded_at
 float inference_ms
 }
 DETECTION_RESULT {
 bigint detection_id PK
 bigint event_id FK
 bigint class_id FK
 float confidence
 float x1
 float y1
 float x2
 float y2
 }
 DEFECT_CLASS {
 bigint class_id PK
 string class_name UK
 }
 LAKEHOUSE_RAW {
 bigint raw_id PK
 bigint job_id FK,UK
 string object_uri
 string file_sha256
 json raw_payload
 }
```
Data Mart는 물리 FK 관계가 아닌 집계 파일로 별도 표현한다. 유형별 통계는 기존 Mart의 추가 산출물로 제안(08 참조).

## 분리 이유
Job/Event: 실패 기록과 판정 분리. Event/Detection: 검사 한 건과 객체 여러 건 분리. DefectClass: 유형 일관성 및 독립 관리. Raw: 원본 보존 참조. Device/AIModel: 검사 출처 추적. 물리 자료형과 ORM 매핑은 07에 정의한다.

원본 개인 ERD의 9개 구조를 유지한다. User는 Django 기본 User 활용을 제안하여 논리 user_id→실제 id, role→is_staff로 매핑한다. 별도 사용자 모델을 만들지는 아직 결정하지 않았다.
