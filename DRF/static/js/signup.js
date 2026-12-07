const signupForm = document.getElementById("signup-form");
const signupBtn = document.getElementById("signup-btn");
const signupMessage = document.getElementById("signup-message");

signupForm.addEventListener("submit", async (event) => {

    // 1. 브라우저의 기본 폼 제출 방지
    event.preventDefault();

    // 2. 입력값 수집
    const data = {
        username: document.getElementById("username").value,
        email: document.getElementById("email").value,
        password: document.getElementById("password").value,
        password_confirm:
            document.getElementById("password-confirm").value
    };

    // 3. 중복 제출 방지
    signupBtn.disabled = true;
    signupMessage.textContent = "가입 처리 중입니다.";
    signupMessage.className = "";

    try {
        // 4. 회원가입 API 호출
        const response = await fetch("/api/auth/signup/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": signupForm.querySelector(
                    "[name=csrfmiddlewaretoken]"
                ).value
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        // 5. 가입 실패 처리
        if (!response.ok) {
            signupMessage.textContent =
                Object.values(result).flat().join(" ");

            signupMessage.className = "message-error";
            return;
        }

        // 6. 가입 성공 처리
        signupMessage.textContent =
            "회원가입이 완료되었습니다.";

        signupMessage.className = "message-success";

        window.location.href = "/login/";

    } catch (error) {
        signupMessage.textContent =
            "회원가입 처리 중 오류가 발생했습니다.";

        signupMessage.className = "message-error";

    } finally {
        signupBtn.disabled = false;
    }
});

// 이벤트 연결 완료 후 버튼 활성화
signupBtn.disabled = false;