# KIMCHI VISION

AI 기반 배추 품질 검사 서비스 · 기준 소스 `514042f`

등록 샘플 이미지의 YOLO 검출 결과를 비동기로 처리하고 PostgreSQL에 저장하며 검사 이력과 운영 통계를 제공한다. 교육용 로컬 시스템이며 실제 생산라인 품질을 보증하지 않는다.

## 주요 기능
회원가입/JWT 로그인, 장치 및 호환 모델 선택, Mock/YOLO 비동기 검사, OK/NG 및 BBox, 사용자별 이력, 관리자 KPI/차트, Django Admin, Bronze/Silver/Gold 데이터 처리.

## 기술 및 구조
Python 3.12, Django/DRF/SimpleJWT, PostgreSQL 16, Redis 7, Celery, FastAPI/Ultralytics YOLO/PyTorch CUDA, HTML/CSS/JS/Chart.js, pandas/PyArrow, Docker Compose.

```mermaid
flowchart LR
 B[Browser] --> D[Django DRF]
 D --> P[(PostgreSQL)]
 D --> R[Redis]
 R --> C[Celery Worker]
 C --> A[FastAPI GPU YOLO]
 C --> P
 P --> L[Bronze / Silver / Gold]
 L --> D
```

```text
AI/                 # 기존 학습/라벨링 프로젝트 (변경하지 않음)
DRF/                # 서비스, Worker, DB, UI, Compose
ai-server/          # AI 추론 서버
 docs/              # 최종 산출물
README.md
```

## 실행 준비
Docker Compose 및 NVIDIA GPU 지원 환경 필요. `DRF/.env.example`을 `.env`로 복사하고 실제 비밀값/DB 정보를 설정한다. 승인된 `DRF/samples/sample01.jpg`와 `ai-server/models/final_best.pt`를 준비한다. 가중치/샘플/비밀값은 이 문서 패키지에 포함되지 않는다.

```bash
cd DRF
cp .env.example .env  # 신규 환경에서만; 기존 .env 덮어쓰지 않기
# .env 수정 및 샘플/가중치 준비 후
docker compose up -d --build
docker compose ps
docker compose exec django python manage.py migrate
docker compose exec django python manage.py check
docker compose exec django python manage.py createsuperuser
```

기존 DB 사용 시 기존 계정 및 등록 데이터를 유지한다. 신규 DB는 Admin에서 Device(SAMPLE_01, sample), AIModel(kimchi_mock_v1 및 kimchi_yolo_v1, imgsz=1280, conf=0.5), DefectClass(leaf_paper, plastic_stone_metal, branch, insect, disease_browning, green_onion_pepper)를 등록해야 한다. 모델명/버전은 실제 모델에 맞게 입력한다. 자동 seed는 없다. 신규 DB 전체 설치는 기존 검증 범위 밖이다.

브라우저 http://localhost:8000/login/ · 관리자 http://localhost:8000/admin/ . FastAPI는 Compose 내부 `http://fastapi:8001` (호스트 포트 미공개). PostgreSQL 호스트 5433, Redis 6380. 종료는 `docker compose stop`; 데이터 삭제 위험이 있는 `down -v`는 피한다.

## 통계 갱신
```bash
for cmd in export_bronze build_silver validate_silver build_mart_daily build_mart_defect validate_marts; do
  docker compose exec django python manage.py "$cmd" || break
done
```
Gold는 성공한 비Mock 모델 결과의 수동 스냅샷. 검사 직후 자동 갱신되지 않는다.

## 모델 교체
Compose 환경변수 AI_MODEL_PATH(기본 /app/models/final_best.pt), AI_MODEL_KEY(kimchi_yolo_v1), AI_MODEL_IMGSZ(1280), AI_MODEL_CONF(0.25). 새 가중치를 승인된 models 경로에 배치하고 DB 모델을 등록한다. imgsz 일치, DB conf >= AI 서버 conf 및 <=1 필요. Django/Celery/FastAPI 설정 일치 확인 후 `docker compose up -d`로 변경 적용. 실제 신규 모델은 전체 검사 및 저장 검증 필요. 기존 모델 기록을 임의 수정하지 않는다.

## 실제 실행 화면

### YOLO 검사 결과 (Job 36)
![검사 결과](docs/images/scr03_inspection.png)

 ※자료 제공 기업과의 협약에 따라 실제 검사 이미지는 공개하지 않으며, 검사 이미지 영역은 설명용 삽화로 대체하였다.

### 관리자 통계 (2026-12-09~11)
![관리자 통계](docs/images/scr05_dashboard.png)

### Docker 통합 실행
![Docker 실행](docs/images/tc36_docker_ps.png)

전체 화면 및 데이터 검증 증빙은 아래 산출물에서 확인할 수 있다.

## 산출물
- [기능정의서](docs/01_기능정의서.md)
- [ERD](docs/02_ERD.md)
- [테이블명세서](docs/03_테이블명세서.md)
- [API명세서](docs/04_API명세서.md)
- [화면설계서](docs/05_화면설계서.md)
- [실행검증및연결도](docs/06_실행검증및연결도.md)
- [공통개발규약](docs/07_공통개발규약.md)

## 검증 및 한계
기존 기록 기준 42항목(38 PASS, 2 PARTIAL, 2 NOT TESTED). Silver 16/16, Gold 10/10. 정상 이미지 OK, 실제 개선 모델 전체 연동, 관리자 전체 CRUD는 미검증 또는 부분 검증. 등록 샘플만 지원, 자동 Mart 갱신/실시간 카메라/서버 JWT 폐기 미구현. 실행 화면 및 터미널 증빙은 2026-12-11 확보했다. Figma는 초기 DB 설계에만 사용했다. 로컬 개발용 설정이며 생산 배포용 보안 구성은 별도다.
