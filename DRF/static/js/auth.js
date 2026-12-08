async function requireAuth() {
    try {
        const response = await apiFetch("/api/auth/me/");

        if (!response.ok) {
            logout();
            return null;
        }

        const user = await response.json();

        renderHeader(user);

        return user;

    } catch (error) {
        logout();
        return null;
    }
}

// 사용자 권한에 따른 공통 메뉴 표시
function renderHeader(user) {
    const headerNav = document.getElementById("header-nav");
    const dashboardLink = document.getElementById("dashboard-link");
    const logoutBtn = document.getElementById("logout-btn");

    logoutBtn.addEventListener("click", logout);

    dashboardLink.hidden = !user.is_staff;
    headerNav.hidden = false;
}