// 1. HTML 요소 가져오기
const userInfo = document.getElementById("user-info");
const statisticsForm = document.getElementById("statistics-form");
const startDate = document.getElementById("start-date");
const endDate = document.getElementById("end-date");
const statisticsBtn = document.getElementById("statistics-btn");
const statisticsMessage = document.getElementById("statistics-message");

const kpiTotal = document.getElementById("kpi-total");
const kpiOk = document.getElementById("kpi-ok");
const kpiNg = document.getElementById("kpi-ng");
const kpiUnknown = document.getElementById("kpi-unknown");
const kpiNgRate = document.getElementById("kpi-ng-rate");
const kpiDetections = document.getElementById("kpi-detections");

// 차트 객체 관리
let dailyChart = null;
let defectChart = null;


// 2. KPI 초기화
function resetKpi() {
    kpiTotal.textContent = "-";
    kpiOk.textContent = "-";
    kpiNg.textContent = "-";
    kpiUnknown.textContent = "-";
    kpiNgRate.textContent = "-";
    kpiDetections.textContent = "-";
}


// 3. KPI 계산 및 표시
function renderKpi(dailyData) {
    let total = 0;
    let ok = 0;
    let ng = 0;
    let unknown = 0;
    let detections = 0;

    dailyData.forEach(day => {
        total += day.total;
        ok += day.ok;
        ng += day.ng;
        unknown += day.unknown;
        detections += day.detection_count;
    });

    const denominator = ok + ng;

    const ngRate = denominator > 0
        ? `${(ng / denominator * 100).toFixed(1)}%`
        : "N/A";

    kpiTotal.textContent = total;
    kpiOk.textContent = ok;
    kpiNg.textContent = ng;
    kpiUnknown.textContent = unknown;
    kpiNgRate.textContent = ngRate;
    kpiDetections.textContent = detections;
}

// 차트 초기화
function resetCharts() {
    if (dailyChart) {
        dailyChart.destroy();
        dailyChart = null;
    }

    if (defectChart) {
        defectChart.destroy();
        defectChart = null;
    }
}

// 날짜별 검사 통계 차트
function renderDailyChart(dailyData) {
    const canvas = document.getElementById("daily-chart");

    dailyChart = new Chart(canvas, {
        type: "bar",

        data: {
            labels: dailyData.map(day => day.date),

            datasets: [
                {
                    label: "OK",
                    data: dailyData.map(day => day.ok),
                    backgroundColor: "#16a34a"
                },
                {
                    label: "NG",
                    data: dailyData.map(day => day.ng),
                    backgroundColor: "#dc2626"
                },
                {
                    label: "UNKNOWN",
                    data: dailyData.map(day => day.unknown),
                    backgroundColor: "#64748b"
                }
            ]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        precision: 0
                    }
                }
            }
        }
    });
}


// 결함 유형별 검출 통계 차트
function renderDefectChart(defectData) {
    const canvas = document.getElementById("defect-chart");

    defectChart = new Chart(canvas, {
        type: "bar",

        data: {
            labels: defectData.map(defect => defect.class_name),

            datasets: [
                {
                    label: "검출 건수",
                    data: defectData.map(
                        defect => defect.detection_count
                    ),
                    backgroundColor: "#64748b"
                }
            ]
        },

        options: {
            indexAxis: "y",
            responsive: true,
            maintainAspectRatio: false,

            scales: {
                x: {
                    beginAtZero: true,
                    ticks: {
                        precision: 0
                    }
                }
            }
        }
    });
}

// 4. 통계 API 호출
async function loadStatistics() {
    resetKpi();
    resetCharts();

    if (!startDate.value || !endDate.value) {
        statisticsMessage.textContent =
            "조회 기간을 입력해 주세요.";
        return;
    }

    if (startDate.value > endDate.value) {
        statisticsMessage.textContent =
            "시작 날짜는 종료 날짜보다 늦을 수 없습니다.";
        return;
    }

    statisticsBtn.disabled = true;
    statisticsMessage.textContent =
        "통계를 불러오는 중입니다.";

    try {
        const params = new URLSearchParams({
            start_date: startDate.value,
            end_date: endDate.value
        });

        // 날짜별 검사 통계
        const dailyResponse = await apiFetch(
            `/api/v1/statistics/daily/?${params}`
        );

        if (!dailyResponse.ok) {
            throw new Error("날짜별 통계 조회에 실패했습니다.");
        }

        const dailyData = await dailyResponse.json();

        // 결함 유형별 통계
        const defectResponse = await apiFetch(
            `/api/v1/statistics/defects/?${params}`
        );

        if (!defectResponse.ok) {
            throw new Error("결함 유형별 통계 조회에 실패했습니다.");
        }

        const defectData = await defectResponse.json();

        // KPI 표시
        renderKpi(dailyData);

        // 차트 표시
        renderDailyChart(dailyData);
        renderDefectChart(defectData);

        // 다음 단계에서 차트에 사용할 데이터 확인
        console.log("날짜별 통계:", dailyData);
        console.log("결함 유형별 통계:", defectData);

        statisticsMessage.textContent =
            dailyData.length === 0
                ? "해당 기간의 검사 결과가 없습니다."
                : "통계 조회가 완료되었습니다.";

    } catch (error) {
        resetKpi();
        resetCharts();
        statisticsMessage.textContent = error.message;

    } finally {
        statisticsBtn.disabled = false;
    }
}


// 5. 조회 버튼 이벤트
statisticsForm.addEventListener("submit", event => {
    event.preventDefault();
    loadStatistics();
});


// 6. 페이지 초기화
async function initializePage() {
    const user = await requireAuth();

    if (!user) {
        return;
    }

    // 관리자 권한 확인
    if (!user.is_staff) {
        alert("관리자만 접근할 수 있습니다.");
        window.location.replace("/inspection/");
        return;
    }

    userInfo.textContent = `${user.username}님, 환영합니다.`;

    statisticsBtn.disabled = false;
}


// 7. 페이지 초기화 실행
initializePage();