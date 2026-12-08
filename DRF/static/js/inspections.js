// 1. HTML 요소 가져오기
const userInfo = document.getElementById("user-info");
const historyMessage = document.getElementById("history-message");
const historyBody = document.getElementById("history-body");
const detailInfo = document.getElementById("detail-info");
const detailResult = document.getElementById("detail-result");
const detailDetections = document.getElementById("detail-detections");


// 2. 검사 이력 테이블 표시
function renderHistory(jobs) {
    historyBody.innerHTML = "";

    if (jobs.length === 0) {
        const row = historyBody.insertRow();
        const cell = row.insertCell();

        cell.colSpan = 5;
        cell.textContent = "검사 이력이 없습니다.";

        return;
    }

    jobs.forEach(job => {
        const row = historyBody.insertRow();

        // 검사 번호
        row.insertCell().textContent = job.id;

        // 검사 일시
        row.insertCell().textContent =
            new Date(job.created_at).toLocaleString("ko-KR");

        // 검사 상태
        row.insertCell().textContent = job.status;

        // 검사 판정
        const decisionCell = row.insertCell();

        const decision = job.result
            ? job.result.decision
            : "-";

        decisionCell.textContent = decision;

        decisionCell.className =
            `decision-${decision.toLowerCase()}`;

        // 상세 보기 버튼
        const buttonCell = row.insertCell();
        const button = document.createElement("button");

        button.type = "button";
        button.textContent = "보기";
        button.dataset.jobId = job.id;

        // 상세 조회 버튼 클릭 이벤트
        button.addEventListener("click", () => {
            loadDetail(button.dataset.jobId);
        });

        buttonCell.appendChild(button);
    });
}


// 3. 검사 이력 API 호출
async function loadHistory() {
    const response = await apiFetch("/api/v1/inspections/");

    if (!response.ok) {
        throw new Error("검사 이력 조회에 실패했습니다.");
    }

    const jobs = await response.json();

    renderHistory(jobs);

    historyMessage.textContent =
        `총 ${jobs.length}건의 검사 이력이 있습니다.`;
}

// 검사 상세 정보 표시
function renderDetail(job) {
    detailInfo.textContent =
        `검사 번호: ${job.id} | 검사 상태: ${job.status}`;

    detailDetections.innerHTML = "";

    // 검사 결과가 존재하지 않는 경우
    if (!job.result) {
        detailResult.textContent = "판정 결과 없음";
        detailResult.className = "result-box";

        detailDetections.textContent =
            job.error_message || "표시할 검사 결과가 없습니다.";

        return;
    }

    // 검사 판정 표시
    const decision = job.result.decision;

    detailResult.textContent = decision;
    detailResult.className =
        `result-box result-${decision.toLowerCase()}`;

    // 검출된 결함이 없는 경우
    const detections = job.result.detections;

    if (detections.length === 0) {
        detailDetections.textContent = "검출된 결함이 없습니다.";
        return;
    }

    // 검출된 결함 표시
    detections.forEach(detection => {
        const row = document.createElement("div");
        row.className = "detection-row";

        const name = document.createElement("span");
        name.textContent = detection.class_name;

        const confidence = document.createElement("span");
        confidence.textContent =
            `${(detection.confidence * 100).toFixed(1)}%`;

        row.appendChild(name);
        row.appendChild(confidence);

        detailDetections.appendChild(row);
    });
}


// 검사 상세 API 호출
async function loadDetail(jobId) {
    detailInfo.textContent = "검사 상세 정보를 불러오는 중입니다.";
    detailResult.textContent = "조회 중";
    detailResult.className = "result-box";
    detailDetections.innerHTML = "";

    try {
        const response = await apiFetch(
            `/api/v1/inspections/${jobId}/`
        );

        if (!response.ok) {
            throw new Error("검사 상세 조회에 실패했습니다.");
        }

        const job = await response.json();

        renderDetail(job);

    } catch (error) {
        detailInfo.textContent = error.message;
        detailResult.textContent = "조회 실패";
        detailResult.className = "result-box";
        detailDetections.textContent =
            "검사 결과를 표시할 수 없습니다.";
    }
}


// 4. 페이지 초기화
async function initializePage() {
    const user = await requireAuth();

    if (!user) {
        return;
    }

    userInfo.textContent = `${user.username}님, 환영합니다.`;

    try {
        await loadHistory();

    } catch (error) {
        historyBody.innerHTML = "";

        historyMessage.textContent = error.message;
        historyMessage.className = "message-error";
    }
}


// 5. 페이지 초기화 실행
initializePage();