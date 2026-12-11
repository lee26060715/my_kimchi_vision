# API명세서

기준: `514042f` · 2026-12-11 · KIMCHI VISION

## 공통 계약
Django localhost:8000, FastAPI 내부 fastapi:8001. JSON, 이미지 multipart 또는 image/jpeg. JWT Bearer, access 10분/refresh 7일. AI 요청 timeout 30초. GET 9개, POST 5개. 자동 생성 보조 경로 제외.

## API 목록
| API ID | Method | Endpoint | 화면 ID | 기능 ID |
| --- | --- | --- | --- | --- |
| API-01 | GET | /api/v1/inspections/ | SCR-04 | F-11 |
| API-02 | GET | /api/v1/inspections/{id}/ | SCR-03, SCR-04 | F-10, F-12, F-13 |
| API-03 | POST | /api/v1/inspections/ | SCR-03 | F-07, F-10 |
| API-04 | GET | /api/v1/devices/ | SCR-03 | F-05 |
| API-05 | GET | /api/v1/ai-models/ | SCR-03 | F-06 |
| API-06 | GET | /api/v1/statistics/daily/ | SCR-05 | F-14, F-16 |
| API-07 | GET | /api/v1/statistics/defects/ | SCR-05 | F-15, F-16 |
| API-08 | POST | /api/auth/signup/ | SCR-01 | F-01 |
| API-09 | POST | /api/auth/login/ | SCR-02 | F-02 |
| API-10 | GET | /api/auth/me/ | SCR-03, SCR-04, SCR-05 | F-03 |
| API-11 | POST | /api/auth/refresh/ | SCR-03, SCR-04, SCR-05 | F-03 |
| API-12 | GET | /api/v1/inspections/{id}/image/ | SCR-03 | F-13 |
| API-13 | POST | /predict/image | 간접 03 | F-08 |
| API-14 | GET | /health | - | 운영 지원 |

## API 상세
응답 JSON은 계약 설명용 예시이며 실제 검사 원문이 아니다.

### API-01 GET `/api/v1/inspections/`
| 항목 | 내용 |
| --- | --- |
| 기능 | F-11 |
| 화면 | SCR-04 |
| 처리 | InspectionViewSet.list |
| Serializer | InspectionJobSerializer |
| 권한 | 로그인 |
| 성공 | 200 |
| 오류 | 401 |
| 검증/처리 | 본인 목록/staff 전체, job_id 역순, 페이지네이션 없음 |

요청: `없음`

응답:
```json
[{"id":35,"device_id":1,"model_id":2,"image_path":"/api/v1/inspections/35/image/","created_at":"2026-12-11T10:41:55+09:00","status":"SUCCESS","error_message":null,"result":{"id":31,"decision":"NG","inference_ms":99.3,"detections":[{"class_name":"leaf_paper","confidence":0.92,"bbox":[100,100,200,200]}]}}]
```

### API-02 GET `/api/v1/inspections/{id}/`
| 항목 | 내용 |
| --- | --- |
| 기능 | F-10, F-12, F-13 |
| 화면 | SCR-03, SCR-04 |
| 처리 | InspectionViewSet.retrieve |
| Serializer | InspectionJobSerializer |
| 권한 | 로그인 |
| 성공 | 200 |
| 오류 | 401,404 |
| 검증/처리 | 본인 또는 staff, 실패 상태도 조회 성공이면 200 |

요청: `id 경로`

응답:
```json
{"id":35,"device_id":1,"model_id":2,"image_path":"/api/v1/inspections/35/image/","created_at":"2026-12-11T10:41:55+09:00","status":"SUCCESS","error_message":null,"result":{"id":31,"decision":"NG","inference_ms":99.3,"detections":[{"class_name":"leaf_paper","confidence":0.92,"bbox":[100,100,200,200]}]}}
```

### API-03 POST `/api/v1/inspections/`
| 항목 | 내용 |
| --- | --- |
| 기능 | F-07, F-10 |
| 화면 | SCR-03 |
| 처리 | InspectionViewSet.create |
| Serializer | InspectionCreateSerializer / InspectionJobSerializer |
| 권한 | 로그인 |
| 성공 | 202 |
| 오류 | 400,401,500 |
| 검증/처리 | 등록 FK·호환 모델·샘플 파일 검증, 커밋 후 큐 전달 |

요청: `{"device_id":1,"model_id":2,"sample_key":"sample01"}`

응답:
```json
{"id":35,"device_id":1,"model_id":2,"image_path":"/api/v1/inspections/35/image/","created_at":"2026-12-11T10:41:55+09:00","status":"PENDING","error_message":null,"result":null}
```

### API-04 GET `/api/v1/devices/`
| 항목 | 내용 |
| --- | --- |
| 기능 | F-05 |
| 화면 | SCR-03 |
| 처리 | DeviceViewSet.list |
| Serializer | DeviceSerializer |
| 권한 | 로그인 |
| 성공 | 200 |
| 오류 | 401 |
| 검증/처리 | 장치 ID 순 |

요청: `없음`

응답:
```json
[{"id":1,"name":"샘플 검사 장치"}]
```

### API-05 GET `/api/v1/ai-models/`
| 항목 | 내용 |
| --- | --- |
| 기능 | F-06 |
| 화면 | SCR-03 |
| 처리 | AIModelViewSet.list |
| Serializer | AIModelSerializer |
| 권한 | 로그인 |
| 성공 | 200 |
| 오류 | 401 |
| 검증/처리 | Mock 및 호환 운영 모델, is_operational 표시 |

요청: `없음`

응답:
```json
[{"id":2,"name":"배추 검사 YOLO 모델","model_key":"kimchi_yolo_v1","is_operational":true}]
```

### API-06 GET `/api/v1/statistics/daily/`
| 항목 | 내용 |
| --- | --- |
| 기능 | F-14, F-16 |
| 화면 | SCR-05 |
| 처리 | DailyStatisticsView.get |
| Serializer | StatisticsQuerySerializer |
| 권한 | staff |
| 성공 | 200 |
| 오류 | 400,401,403,503 |
| 검증/처리 | 기간 양끝 포함, 분모 0이면 null |

요청: `start_date,end_date (YYYY-MM-DD)`

응답:
```json
[{"date":"2026-12-11","total":1,"ok":0,"ng":1,"unknown":0,"ng_rate":100.0,"detection_count":5}]
```

### API-07 GET `/api/v1/statistics/defects/`
| 항목 | 내용 |
| --- | --- |
| 기능 | F-15, F-16 |
| 화면 | SCR-05 |
| 처리 | DefectStatisticsView.get |
| Serializer | StatisticsQuerySerializer |
| 권한 | staff |
| 성공 | 200 |
| 오류 | 400,401,403,503 |
| 검증/처리 | 기간 내 유형별 합산 |

요청: `start_date,end_date (YYYY-MM-DD)`

응답:
```json
[{"class_id":1,"class_name":"leaf_paper","detection_count":19}]
```

### API-08 POST `/api/auth/signup/`
| 항목 | 내용 |
| --- | --- |
| 기능 | F-01 |
| 화면 | SCR-01 |
| 처리 | SignupView |
| Serializer | SignupSerializer |
| 권한 | 공개 |
| 성공 | 201 |
| 오류 | 400 |
| 검증/처리 | 비밀번호 검증/확인, 해시 저장 |

요청: `{"username":"tester","email":"tester@example.com","password":"ExamplePassword!123","password_confirm":"ExamplePassword!123"}`

응답:
```json
{"id":3,"username":"tester","email":"tester@example.com"}
```

### API-09 POST `/api/auth/login/`
| 항목 | 내용 |
| --- | --- |
| 기능 | F-02 |
| 화면 | SCR-02 |
| 처리 | TokenObtainPairView |
| Serializer | SimpleJWT |
| 권한 | 공개 |
| 성공 | 200 |
| 오류 | 400,401 |
| 검증/처리 | SimpleJWT 인증 |

요청: `{"username":"tester","password":"ExamplePassword!123"}`

응답:
```json
{"access":"<access_token>","refresh":"<refresh_token>"}
```

### API-10 GET `/api/auth/me/`
| 항목 | 내용 |
| --- | --- |
| 기능 | F-03 |
| 화면 | SCR-03, SCR-04, SCR-05 |
| 처리 | MeView |
| Serializer | UserSerializer |
| 권한 | 로그인 |
| 성공 | 200 |
| 오류 | 401 |
| 검증/처리 | request.user 반환 |

요청: `없음`

응답:
```json
{"id":3,"username":"tester","email":"tester@example.com","is_staff":false}
```

### API-11 POST `/api/auth/refresh/`
| 항목 | 내용 |
| --- | --- |
| 기능 | F-03 |
| 화면 | SCR-03, SCR-04, SCR-05 |
| 처리 | TokenRefreshView |
| Serializer | SimpleJWT |
| 권한 | 공개 |
| 성공 | 200 |
| 오류 | 400,401 |
| 검증/처리 | refresh 검증, access 재발급 |

요청: `{"refresh":"<refresh_token>"}`

응답:
```json
{"access":"<new_access_token>"}
```

### API-12 GET `/api/v1/inspections/{id}/image/`
| 항목 | 내용 |
| --- | --- |
| 기능 | F-13 |
| 화면 | SCR-03 |
| 처리 | InspectionViewSet.image |
| Serializer | FileResponse |
| 권한 | 로그인 |
| 성공 | 200 |
| 오류 | 401,404 |
| 검증/처리 | 권한 및 samples 내부 JPG 파일 검증, private,no-store |

요청: `id 경로`

응답:
```text
image/jpeg 바이너리
```

### API-13 POST `/predict/image`
| 항목 | 내용 |
| --- | --- |
| 기능 | F-08 |
| 화면 | 간접 03 |
| 처리 | predict_image |
| Serializer | UploadFile |
| 권한 | 내부 (별도 인증 없음) |
| 성공 | 200 |
| 오류 | 400,422,500 |
| 검증/처리 | RGB 변환, YOLO 환경 설정, 응답 검증은 Worker |

요청: `multipart file`

응답:
```json
{"model_key":"kimchi_yolo_v1","inference_ms":99.3,"detections":[{"class_id":0,"class_name":"leaf_paper","confidence":0.92,"bbox":[100,100,200,200]}]}
```

### API-14 GET `/health`
| 항목 | 내용 |
| --- | --- |
| 기능 | 운영 지원 |
| 화면 | - |
| 처리 | health |
| Serializer | - |
| 권한 | 내부 (별도 인증 없음) |
| 성공 | 200 |
| 오류 | 서버 장애 시 응답 불가 |
| 검증/처리 | 응답 가능 확인, 실제 추론/설정 일치 검증 아님 |

요청: `없음`

응답:
```json
{"status":"ok","service":"kimchi-vision-ai"}
```

## 공통 상태 및 흐름
200 조회/추론, 201 가입, 202 접수, 400 입력 오류, 401 인증 실패, 403 권한 부족, 404 미존재/타인 검사, 405 미지원 메서드, 422 FastAPI 필수 필드 누락, 500 서버 오류, 503 Mart 미생성. PENDING/STARTED/FAILED는 result=null인 일반 처리 경로. FAILED 상세 조회는 HTTP 200.
JWT: apiFetch → access 없으면 선행 refresh → 요청 → 401이면 refresh 후 한 번 재요청 → 갱신 거절/재요청 401이면 logout. 네트워크 예외는 호출부 처리. 로그아웃 API 없음.
검사: API-03 → create_inspection_job → on_commit → Redis → Worker → API-13(실제 모델만) → 저장 → API-02 polling → API-12 이미지. F-09는 내부 처리.
소스: DRF/config/urls.py → accounts/urls.py 또는 inspections/urls.py → 각 views.py, serializers.py. API-13/14는 ai-server/main.py. list/retrieve는 DRF Mixin 제공.
