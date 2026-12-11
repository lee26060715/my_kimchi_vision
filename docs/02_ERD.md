# ERD

기준: `514042f` · 2026-12-11 · KIMCHI VISION

## 개념 ERD
```mermaid
flowchart LR
 U[사용자] --> J[검사 업무]
 D[장치] --> J
 M[AI 모델] --> J
 J --> E[판정]
 J --> R[원본 메타데이터]
 E --> B[검출 객체]
 C[결함 사전] --> B
```

## 논리 및 물리 ERD

동일한 데이터 모델을 관계 중심 요약도와 컬럼 중심 상세도로 나누어 제시한다. 요약도는 전체 구조와 관계를 빠르게 파악하는 데 활용하고, 상세도는 개별 속성과 PK·FK의 참조 관계를 확인하는 데 활용한다.

### 공통 설계 기준

업무 엔터티는 기본 User를 포함하여 8종이며, 인증 보조 테이블은 생략한다. 모든 업무 FK는 Django ORM의 PROTECT 정책을 사용한다. 검사 업무와 추론 결과 및 Raw의 관계는 각각 1:0..1이며, 추론 결과와 검출 객체의 관계는 1:0..N이다.

PK는 기본키, FK는 외래키, UK와 UQ는 UNIQUE 제약을 의미한다. PK는 자동 생성된다.

### 관계 중심 요약 ERD

주요 PK·FK와 까마귀발 표기법을 중심으로 테이블 간 관계 및 카디널리티를 나타낸다. 관계 파악에 필요한 핵심 컬럼만 표시한다.

```mermaid
erDiagram
 auth_user ||--o{ inspections_inspectionjob : user_id
 inspections_device ||--o{ inspections_inspectionjob : device_id
 inspections_aimodel ||--o{ inspections_inspectionjob : model_id
 inspections_inspectionjob ||--o| inspections_inferenceevent : job_id
 inspections_inspectionjob ||--o| inspections_lakehouseraw : job_id
 inspections_inferenceevent ||--o{ inspections_detectionresult : event_id
 inspections_defectclass ||--o{ inspections_detectionresult : class_id
 auth_user { int id PK }
 inspections_device { bigint device_id PK }
 inspections_aimodel { bigint model_id PK }
 inspections_inspectionjob { bigint job_id PK
 int user_id FK
 bigint device_id FK
 bigint model_id FK }
 inspections_inferenceevent { bigint event_id PK
 bigint job_id FK,UK }
 inspections_lakehouseraw { bigint raw_id PK
 bigint job_id FK,UK }
 inspections_detectionresult { bigint detection_id PK
 bigint event_id FK
 bigint class_id FK }
 inspections_defectclass { bigint class_id PK }
```
### 컬럼 중심 상세 ERD

아래 논리 및 물리 ERD는 개별 PK와 이를 참조하는 FK를 관계선으로 직접 연결한다. 두 상세도에서 파란색은 PK, 노란색은 FK를 나타내며, 관계의 카디널리티는 `1 : 0..N` 또는 `1 : 0..1`로 표기한다. 속성 사이의 보이지 않는 연결은 배치용이다.

#### 논리 ERD

엔터티별 전체 속성과 키를 표시하여 데이터의 논리적 구성 및 참조 관계를 나타낸다.

```mermaid
flowchart LR
  subgraph U["User"]
    direction TB
    U_id["id | PK"]
    U_username["username | UQ"]
    U_password["password"]
    U_email["email"]
    U_first_name["first_name"]
    U_last_name["last_name"]
    U_is_staff["is_staff"]
    U_is_superuser["is_superuser"]
    U_is_active["is_active"]
    U_last_login["last_login"]
    U_date_joined["date_joined"]
    U_id ~~~ U_username ~~~ U_password ~~~ U_email ~~~ U_first_name ~~~ U_last_name ~~~ U_is_staff ~~~ U_is_superuser ~~~ U_is_active ~~~ U_last_login ~~~ U_date_joined
  end
  subgraph D["Device"]
    direction TB
    D_device_id["device_id | PK"]
    D_device_code["device_code | UQ"]
    D_device_name["device_name"]
    D_device_type["device_type"]
    D_device_id ~~~ D_device_code ~~~ D_device_name ~~~ D_device_type
  end
  subgraph M["AIModel"]
    direction TB
    M_model_id["model_id | PK"]
    M_model_key["model_key | UQ"]
    M_model_name["model_name"]
    M_version["version"]
    M_imgsz["imgsz"]
    M_conf["conf"]
    M_model_id ~~~ M_model_key ~~~ M_model_name ~~~ M_version ~~~ M_imgsz ~~~ M_conf
  end
  subgraph J["InspectionJob"]
    direction TB
    J_job_id["job_id | PK"]
    J_user_id["user_id | FK"]
    J_device_id["device_id | FK"]
    J_model_id["model_id | FK"]
    J_input_ref["input_ref"]
    J_status["status"]
    J_created_at["created_at"]
    J_error_message["error_message"]
    J_job_id ~~~ J_user_id ~~~ J_device_id ~~~ J_model_id ~~~ J_input_ref ~~~ J_status ~~~ J_created_at ~~~ J_error_message
  end
  subgraph E["InferenceEvent"]
    direction TB
    E_event_id["event_id | PK"]
    E_job_id["job_id | FK UQ"]
    E_decision["decision"]
    E_recorded_at["recorded_at"]
    E_inference_ms["inference_ms"]
    E_event_id ~~~ E_job_id ~~~ E_decision ~~~ E_recorded_at ~~~ E_inference_ms
  end
  subgraph R["LakehouseRaw"]
    direction TB
    R_raw_id["raw_id | PK"]
    R_job_id["job_id | FK UQ"]
    R_object_uri["object_uri"]
    R_file_sha256["file_sha256"]
    R_raw_payload["raw_payload"]
    R_raw_id ~~~ R_job_id ~~~ R_object_uri ~~~ R_file_sha256 ~~~ R_raw_payload
  end
  subgraph C["DefectClass"]
    direction TB
    C_class_id["class_id | PK"]
    C_class_name["class_name | UQ"]
    C_class_id ~~~ C_class_name
  end
  subgraph B["DetectionResult"]
    direction TB
    B_detection_id["detection_id | PK"]
    B_event_id["event_id | FK"]
    B_class_id["class_id | FK"]
    B_confidence["confidence"]
    B_x1["x1"]
    B_y1["y1"]
    B_x2["x2"]
    B_y2["y2"]
    B_detection_id ~~~ B_event_id ~~~ B_class_id ~~~ B_confidence ~~~ B_x1 ~~~ B_y1 ~~~ B_x2 ~~~ B_y2
  end
  U_id -->|"1 : 0..N"| J_user_id
  D_device_id -->|"1 : 0..N"| J_device_id
  M_model_id -->|"1 : 0..N"| J_model_id
  J_job_id -->|"1 : 0..1"| E_job_id
  J_job_id -->|"1 : 0..1"| R_job_id
  E_event_id -->|"1 : 0..N"| B_event_id
  C_class_id -->|"1 : 0..N"| B_class_id
  classDef pk fill:#dbeafe,stroke:#2563eb,color:#172554
  classDef fk fill:#fef3c7,stroke:#d97706,color:#451a03
  class U_id,D_device_id,M_model_id,J_job_id,E_event_id,R_raw_id,C_class_id,B_detection_id pk
  class J_user_id,J_device_id,J_model_id,E_job_id,R_job_id,B_event_id,B_class_id fk
```

#### 물리 ERD

논리 ERD를 바탕으로 PostgreSQL 테이블명, 실제 컬럼명, 자료형 및 NULL 허용 여부를 표시한다. Django 모델 및 테이블명세서를 기준으로 작성하였으며, 실행 DB의 DDL을 직접 조회한 결과는 아니다.

```mermaid
flowchart LR
  subgraph U["auth_user"]
    direction TB
    U_id["id | PK | integer | NOT NULL"]
    U_username["username | UQ | varchar(150) | NOT NULL"]
    U_password["password | varchar(128) | NOT NULL"]
    U_email["email | varchar(254) | NOT NULL"]
    U_first_name["first_name | varchar(150) | NOT NULL"]
    U_last_name["last_name | varchar(150) | NOT NULL"]
    U_is_staff["is_staff | boolean | NOT NULL"]
    U_is_superuser["is_superuser | boolean | NOT NULL"]
    U_is_active["is_active | boolean | NOT NULL"]
    U_last_login["last_login | timestamptz | NULL"]
    U_date_joined["date_joined | timestamptz | NOT NULL"]
    U_id ~~~ U_username ~~~ U_password ~~~ U_email ~~~ U_first_name ~~~ U_last_name ~~~ U_is_staff ~~~ U_is_superuser ~~~ U_is_active ~~~ U_last_login ~~~ U_date_joined
  end
  subgraph D["inspections_device"]
    direction TB
    D_device_id["device_id | PK | bigint | NOT NULL"]
    D_device_code["device_code | UQ | varchar(50) | NOT NULL"]
    D_device_name["device_name | varchar(100) | NOT NULL"]
    D_device_type["device_type | varchar(20) | NOT NULL"]
    D_device_id ~~~ D_device_code ~~~ D_device_name ~~~ D_device_type
  end
  subgraph M["inspections_aimodel"]
    direction TB
    M_model_id["model_id | PK | bigint | NOT NULL"]
    M_model_key["model_key | UQ | varchar(100) | NOT NULL"]
    M_model_name["model_name | varchar(100) | NOT NULL"]
    M_version["version | varchar(50) | NOT NULL"]
    M_imgsz["imgsz | integer | NOT NULL"]
    M_conf["conf | double precision | NOT NULL"]
    M_model_id ~~~ M_model_key ~~~ M_model_name ~~~ M_version ~~~ M_imgsz ~~~ M_conf
  end
  subgraph J["inspections_inspectionjob"]
    direction TB
    J_job_id["job_id | PK | bigint | NOT NULL"]
    J_user_id["user_id | FK | integer | NOT NULL"]
    J_device_id["device_id | FK | bigint | NOT NULL"]
    J_model_id["model_id | FK | bigint | NOT NULL"]
    J_input_ref["input_ref | varchar(500) | NOT NULL"]
    J_status["status | varchar(10) | NOT NULL"]
    J_created_at["created_at | timestamptz | NOT NULL"]
    J_error_message["error_message | text | NULL"]
    J_job_id ~~~ J_user_id ~~~ J_device_id ~~~ J_model_id ~~~ J_input_ref ~~~ J_status ~~~ J_created_at ~~~ J_error_message
  end
  subgraph E["inspections_inferenceevent"]
    direction TB
    E_event_id["event_id | PK | bigint | NOT NULL"]
    E_job_id["job_id | FK UQ | bigint | NOT NULL"]
    E_decision["decision | varchar(7) | NOT NULL"]
    E_recorded_at["recorded_at | timestamptz | NOT NULL"]
    E_inference_ms["inference_ms | double precision | NULL"]
    E_event_id ~~~ E_job_id ~~~ E_decision ~~~ E_recorded_at ~~~ E_inference_ms
  end
  subgraph R["inspections_lakehouseraw"]
    direction TB
    R_raw_id["raw_id | PK | bigint | NOT NULL"]
    R_job_id["job_id | FK UQ | bigint | NOT NULL"]
    R_object_uri["object_uri | varchar(500) | NOT NULL"]
    R_file_sha256["file_sha256 | varchar(64) | NOT NULL"]
    R_raw_payload["raw_payload | jsonb | NOT NULL"]
    R_raw_id ~~~ R_job_id ~~~ R_object_uri ~~~ R_file_sha256 ~~~ R_raw_payload
  end
  subgraph C["inspections_defectclass"]
    direction TB
    C_class_id["class_id | PK | bigint | NOT NULL"]
    C_class_name["class_name | UQ | varchar(50) | NOT NULL"]
    C_class_id ~~~ C_class_name
  end
  subgraph B["inspections_detectionresult"]
    direction TB
    B_detection_id["detection_id | PK | bigint | NOT NULL"]
    B_event_id["event_id | FK | bigint | NOT NULL"]
    B_class_id["class_id | FK | bigint | NOT NULL"]
    B_confidence["confidence | double precision | NOT NULL"]
    B_x1["x1 | double precision | NOT NULL"]
    B_y1["y1 | double precision | NOT NULL"]
    B_x2["x2 | double precision | NOT NULL"]
    B_y2["y2 | double precision | NOT NULL"]
    B_detection_id ~~~ B_event_id ~~~ B_class_id ~~~ B_confidence ~~~ B_x1 ~~~ B_y1 ~~~ B_x2 ~~~ B_y2
  end
  U_id -->|"1 : 0..N"| J_user_id
  D_device_id -->|"1 : 0..N"| J_device_id
  M_model_id -->|"1 : 0..N"| J_model_id
  J_job_id -->|"1 : 0..1"| E_job_id
  J_job_id -->|"1 : 0..1"| R_job_id
  E_event_id -->|"1 : 0..N"| B_event_id
  C_class_id -->|"1 : 0..N"| B_class_id
  classDef pk fill:#dbeafe,stroke:#2563eb,color:#172554
  classDef fk fill:#fef3c7,stroke:#d97706,color:#451a03
  class U_id,D_device_id,M_model_id,J_job_id,E_event_id,R_raw_id,C_class_id,B_detection_id pk
  class J_user_id,J_device_id,J_model_id,E_job_id,R_job_id,B_event_id,B_class_id fk
```

DetectionResult의 ORM FK 이름은 `defect_class`이며 물리 컬럼은 `class_id`이다. 추가 CHECK 제약조건, 인덱스 및 기본값은 [테이블명세서](03_테이블명세서.md)를 참조한다.

## Lakehouse 및 Mart 관계
```mermaid
flowchart TD
 DB[(PostgreSQL)] --> B[Bronze JSONL 4종]
 B --> S[Silver Parquet 4종]
 S --> F[성공 비Mock 필터]
 DB --> F
 F --> D[일별 Mart]
 F --> C[유형별 Mart]
 DB --> C
 D --> A[통계 API]
 C --> A
```
Gold는 DB 테이블이 아니라 파일 스냅샷이다. 날짜는 Event.recorded_at의 KST 날짜. 유형별 Mart는 DB DefectClass와 결합한다.

## 초기 DB 설계 자료

프로젝트 착수 단계에서 Figma를 활용하여 주요 엔터티와 데이터 간 관계를 설계하였다.

아래 이미지는 초기 설계 자료이며, 최종 구현된 데이터베이스 구조는 본 문서의 논리 및 물리 ERD를 기준으로 한다.

![Figma 초기 DB 기본설계](images/figma_db_initial.png)
