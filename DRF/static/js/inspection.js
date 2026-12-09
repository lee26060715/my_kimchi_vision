const deviceSelect = document.getElementById("device-select");
const modelSelect = document.getElementById("model-select");
const sampleSelect = document.getElementById("sample-select");

const analyzeBtn = document.getElementById("analyze-btn");
const inspectionMessage = document.getElementById("inspection-message");

const resultText = document.getElementById("result-text");
const resultDetails = document.getElementById("result-details");
const imagePlaceholder = document.getElementById("image-placeholder");
const imageMessage = document.getElementById("image-message");
const imageContainer = document.getElementById("image-container");
const inspectionImage = document.getElementById("inspection-image");
const bboxCanvas = document.getElementById("bbox-canvas");

let imageObjectUrl = null;


// 1. 선택 목록 생성
function fillSelect(select, items) {
    items.forEach((item) => {
        const option = document.createElement("option");

        option.value = item.id;
        option.textContent = item.name;

        select.appendChild(option);
    });
}


// 2. 검사 장치 조회 (API-04)
async function loadDevices() {
    const response = await apiFetch("/api/v1/devices/");

    if (!response.ok) {
        throw new Error("검사 장치 조회 실패");
    }

    const devices = await response.json();

    fillSelect(deviceSelect, devices);
}


// 3. AI 모델 조회 (API-05)
async function loadModels() {
    const response = await apiFetch("/api/v1/ai-models/");

    if (!response.ok) {
        throw new Error("AI 모델 조회 실패");
    }

    const models = await response.json();

    fillSelect(modelSelect, models);

    const defaultModel = models.find(
        (model) => model.model_key === "kimchi_yolo_v1"
    );

    if (defaultModel) {
        modelSelect.value = String(defaultModel.id);
    }
}


// 4. 검사 결과 표시
function renderResult(job) {
    const result = job.result;

    if (!result) {
        resultText.textContent = "결과 없음";
        return;
    }

    resultText.textContent = result.decision;

    resultText.className =
        "result-box result-" + result.decision.toLowerCase();

    resultDetails.replaceChildren();

    if (result.detections.length === 0) {
        resultDetails.textContent = "검출된 결함이 없습니다.";
        return;
    }

    result.detections.forEach((detection) => {
        const row = document.createElement("div");

        row.className = "detection-row";

        const name = document.createElement("span");
        name.textContent = detection.class_name;

        const confidence = document.createElement("span");
        confidence.textContent =
            (detection.confidence * 100).toFixed(1) + "%";

        row.append(name, confidence);
        resultDetails.appendChild(row);
    });
}

// 검사 이미지 초기화
function clearInspectionImage() {
    inspectionImage.removeAttribute("src");

    if (imageObjectUrl) {
        URL.revokeObjectURL(imageObjectUrl);
        imageObjectUrl = null;
    }

    bboxCanvas.hidden = true;
    imageContainer.hidden = true;
    imagePlaceholder.hidden = false;

    imageMessage.textContent =
        "검사를 시작하면 이미지가 표시됩니다.";
}


// 검사 이미지 출력
async function renderInspectionImage(job) {
    clearInspectionImage();

    if (!job.image_path) {
        imageMessage.textContent = "검사 이미지가 없습니다.";
        return;
    }

    try {
        const response = await apiFetch(job.image_path);

        if (!response.ok) {
            throw new Error("검사 이미지 조회 실패");
        }

        const blob = await response.blob();

        imageObjectUrl = URL.createObjectURL(blob);

        inspectionImage.src = imageObjectUrl;

        await inspectionImage.decode();

        imagePlaceholder.hidden = true;
        imageContainer.hidden = false;

        if (job.result) {
            drawBoundingBoxes(job.result.detections);
        }        

    } catch (error) {
        clearInspectionImage();

        imageMessage.textContent =
            "검사 이미지를 표시할 수 없습니다.";

        console.error(error);
    }
}

// 검출 결과 BBox 출력
function drawBoundingBoxes(detections) {
    bboxCanvas.width = inspectionImage.naturalWidth;
    bboxCanvas.height = inspectionImage.naturalHeight;

    const ctx = bboxCanvas.getContext("2d");

    ctx.clearRect(
        0,
        0,
        bboxCanvas.width,
        bboxCanvas.height
    );

    const lineWidth = Math.max(
        2,
        bboxCanvas.width / 250
    );

    const fontSize = Math.max(
        14,
        bboxCanvas.width / 50
    );

    ctx.lineWidth = lineWidth;
    ctx.font = `bold ${fontSize}px sans-serif`;
    ctx.textBaseline = "top";

    detections.forEach((detection) => {
        const [x1, y1, x2, y2] = detection.bbox;

        const width = x2 - x1;
        const height = y2 - y1;

        const confidence =
            (detection.confidence * 100).toFixed(1);

        const label =
            `${detection.class_name} ${confidence}%`;

        // BBox 테두리
        ctx.strokeStyle = "#dc2626";

        ctx.strokeRect(
            x1,
            y1,
            width,
            height
        );

        // 라벨 배경
        const padding = fontSize * 0.2;
        const labelWidth =
            ctx.measureText(label).width + padding * 2;

        const labelHeight =
            fontSize + padding * 2;

        const labelX = Math.max(
            0,
            Math.min(x1, bboxCanvas.width - labelWidth)
        );

        const labelY = Math.max(
            0,
            y1 - labelHeight
        );

        ctx.fillStyle = "#dc2626";

        ctx.fillRect(
            labelX,
            labelY,
            labelWidth,
            labelHeight
        );

        // 클래스명 및 신뢰도
        ctx.fillStyle = "#ffffff";

        ctx.fillText(
            label,
            labelX + padding,
            labelY + padding
        );
    });

    bboxCanvas.hidden = false;
}

// 검사 상태 반복 조회
async function pollInspection(jobId) {

    const maxAttempts = 60;
    const interval = 1000;

    for (let attempt = 0; attempt < maxAttempts; attempt++) {

        await new Promise(
            (resolve) => setTimeout(resolve, interval)
        );

        const response = await apiFetch(
            `/api/v1/inspections/${jobId}/`
        );

        if (!response.ok) {
            throw new Error("검사 상태 조회에 실패했습니다.");
        }

        const job = await response.json();

        if (job.status === "SUCCESS") {
            return job;
        }

        if (job.status === "FAILED") {
            throw new Error(
                job.error_message || "검사 처리에 실패했습니다."
            );
        }

        if (job.status === "PENDING") {
            inspectionMessage.textContent =
                "검사 대기 중... 검사 번호: " + jobId;

        } else if (job.status === "STARTED") {
            inspectionMessage.textContent =
                "AI 검사 진행 중... 검사 번호: " + jobId;

        } else {
            throw new Error("알 수 없는 검사 상태입니다.");
        }
    }

    throw new Error(
        "검사 결과 대기시간을 초과했습니다. 검사 이력에서 확인해주세요."
    );
}

// 5. 검사 시작 버튼 (API-03)
analyzeBtn.addEventListener("click", async () => {

    if (!deviceSelect.value || !modelSelect.value) {
        inspectionMessage.textContent =
            "검사 장치와 AI 모델을 선택해주세요.";

        inspectionMessage.className = "message-error";
        return;
    }

    analyzeBtn.disabled = true;
    clearInspectionImage();

    inspectionMessage.textContent = "검사 진행 중...";
    inspectionMessage.className = "";

    resultText.textContent = "검사 중";
    resultText.className = "result-box";
    resultDetails.textContent = "";

    try {
        const response = await apiFetch(
            "/api/v1/inspections/",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    device_id: Number(deviceSelect.value),
                    model_id: Number(modelSelect.value),
                    sample_key: sampleSelect.value
                })
            }
        );

        if (!response.ok) {
            throw new Error("검사 요청 실패");
        }

        const acceptedJob = await response.json();

        inspectionMessage.textContent =
            "검사가 접수되었습니다. 검사 번호: "
            + acceptedJob.id;

        const job = await pollInspection(acceptedJob.id);

        renderResult(job);
        await renderInspectionImage(job);

        inspectionMessage.textContent =
            "검사가 완료되었습니다. 검사 번호: " + job.id;

        inspectionMessage.className = "message-success";

    } catch (error) {
        inspectionMessage.textContent = error.message;
        inspectionMessage.className = "message-error";

        resultText.textContent = "결과 확인 실패";
        resultText.className = "result-box";
        resultDetails.textContent = "결과를 표시할 수 없습니다.";

    } finally {
        analyzeBtn.disabled = false;
    }
});


// 6. 페이지 초기화
async function initializePage() {
    const user = await requireAuth();

    if (!user) {
        return;
    }

    document.getElementById("user-info").textContent =
        user.username + "님, 환영합니다.";

    try {
        await loadDevices();
        await loadModels();

        analyzeBtn.disabled = false;

    } catch (error) {
        inspectionMessage.textContent = error.message;
        inspectionMessage.className = "message-error";
    }
}

initializePage();