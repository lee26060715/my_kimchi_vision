const loginForm = document.getElementById("login-form");
const loginBtn = document.getElementById("login-btn");
const loginMessage = document.getElementById("login-message");

loginForm.addEventListener("submit", async (event) => {

    // 1. 기본 폼 제출 방지
    event.preventDefault();

    // 2. 입력값 수집
    const data = {
        username: document.getElementById("username").value,
        password: document.getElementById("password").value
    };

    // 3. 중복 제출 방지
    loginBtn.disabled = true;
    loginMessage.textContent = "로그인 처리 중입니다.";
    loginMessage.className = "";

    try {
        // 4. 로그인 API 호출
        const response = await fetch("/api/auth/login/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        // 5. 로그인 실패 처리
        if (!response.ok) {
            loginMessage.textContent =
                "아이디 또는 비밀번호를 확인해주세요.";

            loginMessage.className = "message-error";
            return;
        }

        // 6. JWT 저장
        localStorage.setItem("access", result.access);
        localStorage.setItem("refresh", result.refresh);

        // 7. 검사 화면 이동
        window.location.href = "/inspection/";

    } catch (error) {
        loginMessage.textContent =
            "로그인 처리 중 오류가 발생했습니다.";

        loginMessage.className = "message-error";

    } finally {
        loginBtn.disabled = false;
    }
});

// 이벤트 연결 완료 후 버튼 활성화
loginBtn.disabled = false;