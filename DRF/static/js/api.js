// 1. 저장된 토큰 삭제 및 로그인 화면 이동
function logout() {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");

    window.location.replace("/login/");
}


// 2. Access Token 갱신
async function refreshAccessToken() {
    const refresh = localStorage.getItem("refresh");

    if (!refresh) {
        return false;
    }

    const response = await fetch("/api/auth/refresh/", {
        method: "POST",
        credentials: "omit",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ refresh: refresh })
    });

    if (!response.ok) {
        return false;
    }

    const result = await response.json();

    localStorage.setItem("access", result.access);

    return true;
}


// 3. JWT를 포함하는 공통 API 요청
async function apiFetch(url, options = {}) {
    const headers = new Headers(options.headers || {});

    let access = localStorage.getItem("access");

    // Access Token이 없으면 요청 전에 갱신
    if (!access) {
        const refreshed = await refreshAccessToken();

        if (!refreshed) {
            logout();
            throw new Error("로그인이 필요합니다.");
        }

        access = localStorage.getItem("access");
    }

    headers.set("Authorization", `Bearer ${access}`);

    let response = await fetch(url, {
        ...options,
        headers: headers,
        credentials: "omit"
    });

    // 4. 인증 실패 시 토큰 갱신
    if (response.status === 401) {
        const refreshed = await refreshAccessToken();

        if (!refreshed) {
            logout();
            throw new Error("인증이 만료되었습니다.");
        }

        const newAccess = localStorage.getItem("access");

        headers.set("Authorization", `Bearer ${newAccess}`);

        // 5. 갱신된 토큰으로 한 번만 재요청
        response = await fetch(url, {
            ...options,
            headers: headers,
            credentials: "omit"
        });

        if (response.status === 401) {
            logout();
            throw new Error("인증에 실패했습니다.");
        }
    }

    return response;
}