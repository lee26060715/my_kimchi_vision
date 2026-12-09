# KIMCHI VISION

AI 기반 배추 품질 검사 시스템

> YOLO 기반 이물질·결함 검출부터 사용자 인증, 비동기 검사, 결과 저장, Lakehouse 통계 및 Docker 통합 배포까지 구현한 개인 학습 프로젝트입니다.

## 1. 프로젝트 목적

배추 검사 이미지에서 이물질 및 결함을 검출하고, 검사 결과를 사용자에게 제공하는 시스템을 구축합니다. AI 모델 학습뿐 아니라 실제 서비스를 구성하는 백엔드, 데이터베이스, 인증, 비동기 처리, 화면 및 배포 기술을 하나의 프로그램으로 연결하는 것을 목표로 합니다.

## 2. 주요 기능

| 구분 | 구현 내용 |
|---|---|
| 회원 관리 | 회원가입, 로그인, JWT 인증 및 토큰 갱신 |
| 검사 요청 | 검사 장치, AI 모델, 샘플 이미지 선택 |
| AI 추론 | FastAPI와 GPU 기반 YOLO 객체 검출 |
| 비동기 처리 | Redis 대기열, Celery Worker, 검사 상태 Polling |
| 검사 결과 | OK/NG 판정, 검출 클래스, Confidence, Bounding Box 표시 |
| 검사 이력 | 사용자별 검사 목록 및 상세 조회, 관리자 전체 조회 |
| 데이터 관리 | PostgreSQL 검사 기록 및 AI 응답 원본 저장 |
| 통계 | Lakehouse Bronze/Silver/Gold 기반 일별·결함별 관리자 대시보드 |
| 배포 | Docker Compose 기반 5개 서비스 통합 실행 |

## 3. 기술 스택

| 영역 | 기술 |
|---|---|
| Language | Python 3.12, JavaScript, HTML, CSS |
| AI | YOLO11n, Ultralytics, PyTorch 2.14.1+cu130, CUDA |
| AI Serving | FastAPI, Uvicorn |
| Backend | Django 5.2, Django REST Framework, Simple JWT |
| Database | PostgreSQL 16 |
| Async | Redis 7, Celery |
| Data Processing | Pandas, PyArrow, JSONL, Parquet |
| Visualization | Canvas, Chart.js |
| Deployment | Docker, Docker Compose, WSL2 |
| Version Control | Git, GitHub |

## 4. 시스템 아키텍처

```mermaid
flowchart LR
    U[사용자 브라우저] <-->|HTTP / JWT| D[Django REST Framework]
    D <-->|ORM| P[(PostgreSQL)]
    D -->|검사 Task| R[(Redis)]
    R --> C[Celery Worker]
    C <-->|HTTP / JSON| F[FastAPI]
    F <--> Y[YOLO / GPU]
    C -->|검사 결과 저장| P
    P --> B[Bronze / JSONL]
    B --> S[Silver / Parquet]
    S --> G[Gold / Data Mart]
    G --> D
```

### 검사 처리 흐름

1. 사용자가 로그인하고 검사 장치, 모델 및 샘플 이미지를 선택합니다.
2. Django가 요청을 검증하고 PENDING 상태의 검사 업무를 생성합니다.
3. Redis를 통해 Celery Worker에 검사 업무를 전달하고 HTTP 202 응답을 반환합니다.
4. Celery가 업무를 STARTED 상태로 변경하고 FastAPI에 이미지를 전달합니다.
5. FastAPI가 YOLO 추론을 수행하여 검출 클래스, Confidence, Bounding Box 및 추론 시간을 반환합니다.
6. 검사 서비스가 응답을 검증하고 모델의 판정 임계값을 적용한 뒤 결과와 원본 응답을 저장합니다.
7. 검사 업무를 SUCCESS 또는 FAILED 상태로 변경합니다.
8. 브라우저는 Polling으로 상태를 확인하고 검사 결과와 이미지를 표시합니다.

Mock 모델은 개발 및 검증 목적으로 유지하며, 실제 YOLO 모델을 기본 검사 모델로 사용합니다.

## 5. 프로젝트 구조

```text
kimchi_vision/
├── AI/                         # 데이터 검증, YOLO 학습 및 평가
│   ├── prj07/
│   └── prj08/
├── DRF/                        # Django 백엔드 및 사용자 화면
│   ├── accounts/               # 회원 관리 및 인증
│   ├── config/                 # Django 및 Celery 설정
│   ├── inspections/            # 검사 API, 서비스, Task, 데이터 처리
│   ├── templates/              # HTML 화면
│   ├── static/                 # JavaScript 및 CSS
│   ├── samples/                # 검사 이미지 (로컬 준비)
│   ├── lakehouse/              # 생성된 데이터 파일 (로컬 관리)
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── compose.yaml
│   ├── .env.example
│   └── requirements.txt
├── ai-server/                  # FastAPI AI 추론 서버
│   ├── main.py
│   ├── models/                 # 학습 가중치 (로컬 준비)
│   ├── Dockerfile
│   ├── .dockerignore
│   └── requirements.txt
├── docs/                       # 프로젝트 기술문서
└── README.md
```

## 6. AI 모델

- 모델: YOLO11n 기반 객체 검출
- 입력 크기: 1280
- 학습 설정: 50 epochs, batch 16, AdamW
- 실행 환경: NVIDIA GeForce RTX 3060 12GB
- FastAPI 검출 임계값: 0.25
- 현재 운영 모델의 판정 임계값: 0.50
- 가중치: `ai-server/models/final_best.pt`

| 클래스 ID | 클래스명 | 설명 |
|---|---|---|
| 0 | leaf_paper | 잎·종이류 |
| 1 | plastic_stone_metal | 플라스틱·돌·금속류 |
| 2 | branch | 나뭇가지 |
| 3 | insect | 곤충 |
| 4 | rubber_glove_unused | 미사용 클래스 |
| 5 | disease_browning | 병해·갈변 |
| 6 | green_onion_pepper | 파·고추류 |

클래스 ID는 YOLO 모델 기준이며 DB의 클래스 PK와 별개입니다. 미사용 클래스는 번호를 유지하되 검사 결과의 유효 클래스로 사용하지 않습니다.

OK는 판정 임계값 이상의 유효 검출이 없다는 의미이며, 실제 제품의 안전성이나 무결함을 보증하지 않습니다.

## 7. 데이터 및 통계

PostgreSQL에는 사용자, 검사 장치, AI 모델, 검사 업무, 추론 이벤트, 검출 결과, 결함 클래스 및 AI 응답 원본을 관리합니다.

```mermaid
flowchart LR
    DB[(PostgreSQL)] --> B[Bronze: JSONL]
    B --> S[Silver: Parquet]
    S --> G1[Gold: mart_daily]
    S --> G2[Gold: mart_defect]
    G1 --> API[통계 API]
    G2 --> API
    API --> UI[관리자 대시보드]
```

- Bronze: DB 원본 데이터 추출
- Silver: 데이터 정제 및 타입·관계 검증
- Gold: 일별 검사 결과 및 결함별 검출 건수 집계
- 운영 통계: 실제 YOLO 모델의 성공한 검사만 집계하며 Mock 및 실패 검사는 제외
- 통계는 수동 갱신 시점 기준이며 실시간 집계가 아닙니다.

## 8. 주요 API 및 화면

| Method | Endpoint | 기능 |
|---|---|---|
| POST | `/api/auth/signup/` | 회원가입 |
| POST | `/api/auth/login/` | JWT 발급 |
| POST | `/api/auth/refresh/` | Access Token 갱신 |
| GET | `/api/auth/me/` | 로그인 사용자 조회 |
| GET | `/api/v1/devices/` | 검사 장치 조회 |
| GET | `/api/v1/ai-models/` | AI 모델 조회 |
| POST | `/api/v1/inspections/` | 비동기 검사 요청 |
| GET | `/api/v1/inspections/` | 검사 이력 조회 |
| GET | `/api/v1/inspections/{id}/` | 검사 상세 및 상태 조회 |
| GET | `/api/v1/inspections/{id}/image/` | 권한 검증 후 검사 이미지 제공 |
| GET | `/api/v1/statistics/daily/` | 일별 통계 (관리자) |
| GET | `/api/v1/statistics/defects/` | 결함별 통계 (관리자) |

FastAPI 내부 API: `GET /health`, `POST /predict/image` (multipart 이미지 입력).

| 화면 | 경로 |
|---|---|
| 로그인 | `/login/` |
| 검사 | `/inspection/` |
| 검사 이력 | `/inspections/` |
| 관리자 통계 | `/dashboard/` |
| Django 관리자 | `/admin/` |

## 9. Docker Compose 실행

### 사전 준비

- Docker 및 Docker Compose, NVIDIA GPU 접근이 가능한 환경
- `DRF/.env`: `.env.example`을 참고하여 Django 비밀키 및 PostgreSQL 접속 정보 설정
- `DRF/samples/sample01.jpg`: 검사 샘플 이미지
- `ai-server/models/final_best.pt`: 학습 모델 가중치
- DB 마이그레이션 및 검사 장치·AI 모델·결함 클래스·사용자 초기 데이터

이미지, 학습 데이터, 모델 가중치 및 비밀정보는 저장소에 포함하지 않습니다. 별도로 준비해야 합니다.

현재 배포 검증은 기존 DB와 로컬 파일이 준비된 환경에서 수행했습니다. 신규 환경의 초기 데이터 구성 및 설치 자동화는 별도 작업이 필요합니다.

### 빌드 및 실행

프로젝트 루트에서 다음 명령을 실행합니다.

```bash
cd DRF
docker compose config --quiet
docker compose build
docker compose up -d
docker compose ps
```

브라우저 접속: http://localhost:8000/login/

| 서비스 | 내부 주소 | 호스트 포트 |
|---|---|---|
| Django | django:8000 | 127.0.0.1:8000 |
| FastAPI | fastapi:8001 | 내부 전용 |
| Celery | Worker | 없음 |
| PostgreSQL | postgres:5432 | 127.0.0.1:5433 |
| Redis | redis:6379 | 127.0.0.1:6380 |

Django와 Celery는 `kimchi-backend:local` 이미지를 공유하고 FastAPI는 `kimchi-ai:local` 이미지를 사용합니다. 모델과 샘플 이미지는 읽기 전용 Bind Mount로 연결하고 Lakehouse 파일은 호스트에 보존합니다. PostgreSQL 데이터는 `kimchi_postgres_data` Volume에 저장합니다.

### 상태 확인 및 종료

```bash
docker compose exec django python manage.py check
docker compose exec django python manage.py migrate --check
docker compose logs --tail=20 celery fastapi
docker compose stop
```

기존 DB 보존을 위해 `docker compose down -v` 사용에 주의합니다.

### Lakehouse 통계 갱신

서비스 실행 중 `DRF/`에서 수행합니다.

```bash
docker compose exec django python manage.py export_bronze && \
docker compose exec django python manage.py build_silver && \
docker compose exec django python manage.py validate_silver && \
docker compose exec django python manage.py build_mart_daily && \
docker compose exec django python manage.py build_mart_defect && \
docker compose exec django python manage.py validate_marts
```

## 10. 구현 및 검증 현황

2026-12-09 기준, 계획된 기능 구현과 기존 환경에서의 Docker 통합 배포를 완료했습니다.

- [x] AI 데이터 검증, 모델 학습 및 평가
- [x] PostgreSQL 및 Django REST API
- [x] JWT 인증 및 사용자별 접근 권한
- [x] Lakehouse 및 관리자 통계
- [x] 검사 화면, 이미지 및 Bounding Box 표시
- [x] FastAPI GPU 추론
- [x] Redis/Celery 비동기 검사 및 오류 처리
- [x] Docker Compose 5개 서비스 통합 실행
- [x] 통합 사용자 업무 검증 및 Git Push
- [ ] 상세 기술문서 및 설계·구현 정합성 검토

### 통합 배포 검증 결과

| 항목 | 결과 |
|---|---|
| Docker 서비스 | 5개 가동 |
| GPU 인식 | RTX 3060 / CUDA 사용 가능 |
| Django System Check | 오류 0건 |
| 마이그레이션 확인 | 미적용 항목 없음 |
| Celery Task | 정상 등록 및 실행 성공 |
| FastAPI 추론 | HTTP 200 OK |
| Celery 처리 시간 | 약 1.68초 (단일 통합 검사 사례) |
| 사용자 업무 검증 | 7개 항목 통과 |

배포 완료 커밋: `362571e` — `feat: deploy integrated inspection system with Docker Compose`

## 11. 현재 한계 및 향후 과제

- 실제 생산라인 카메라 및 검사 장비 연동은 미구현 상태입니다.
- 정상 배추 이미지가 제공되지 않아 정상 제품에 대한 판정 성능 검증이 필요합니다.
- 검출 성능 및 오검출·미검출 개선, 다양한 현장 환경에서의 추가 평가가 필요합니다.
- Lakehouse는 파일 기반 학습용 구조이며 수동으로 갱신합니다.
- Worker 중단 시 업무 복구, Redis 영속성 및 재시도 정책의 추가 설계가 필요합니다.
- Django 개발 서버와 로컬 배포 설정을 사용합니다. 외부 공개 및 상용 운영을 위해서는 운영 서버, 보안, 모니터링 및 장애 복구 설정이 필요합니다.
- 신규 환경의 초기 데이터 구성과 상세 기술문서는 후속 정비 대상입니다.

본 프로젝트는 교육 과정에서 학습한 기술을 통합하여 실제로 실행 가능한 검사 시스템을 구현하는 데 목적이 있으며, 상용 품질 검사 제품의 성능이나 안전성을 보증하지 않습니다.
