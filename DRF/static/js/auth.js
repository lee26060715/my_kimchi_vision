async function requireAuth() {
    try {
        const response = await apiFetch("/api/auth/me/");

        if (!response.ok) {
            logout();
            return null;
        }

        return await response.json();

    } catch (error) {
        logout();
        return null;
    }
}