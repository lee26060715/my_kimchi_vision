const deviceSelect = document.getElementById("device-select");
const modelSelect = document.getElementById("model-select");
const sampleSelect = document.getElementById("sample-select");

const analyzeBtn = document.getElementById("analyze-btn");
const inspectionMessage = document.getElementById("inspection-message");

const resultText = document.getElementById("result-text");
const resultDetails = document.getElementById("result-details");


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


// 5. 검사 시작 버튼 (API-03)
analyzeBtn.addEventListener("click", async () => {

    if (!deviceSelect.value || !modelSelect.value) {
        inspectionMessage.textContent =
            "검사 장치와 AI 모델을 선택해주세요.";

        inspectionMessage.className = "message-error";
        return;
    }

    analyzeBtn.disabled = true;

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

        const job = await response.json();

        renderResult(job);

        inspectionMessage.textContent =
            "검사가 완료되었습니다. 검사 번호: " + job.id;

        inspectionMessage.className = "message-success";

    } catch (error) {
        inspectionMessage.textContent = error.message;
        inspectionMessage.className = "message-error";

        resultText.textContent = "검사 실패";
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