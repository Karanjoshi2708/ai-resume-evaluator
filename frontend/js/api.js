window.API = {
  async request(path, options = {}) {
    const method = options.method || "GET";
    if (["POST", "PUT", "PATCH", "DELETE"].includes(method) && path !== "/auth/login" && path !== "/auth/register") {
      await this.getCsrf();
    }

    const headers = new Headers(options.headers || {});
    if (["POST", "PUT", "PATCH", "DELETE"].includes(method) && path !== "/auth/login" && path !== "/auth/register") {
      const csrf = document.cookie.split("; ").find((item) => item.startsWith("csrf_token="));
      if (csrf) headers.set("X-CSRF-Token", decodeURIComponent(csrf.split("=")[1]));
    }

    const response = await fetch(path, {
      ...options,
      headers,
      credentials: "include",
    });
    const contentType = response.headers.get("content-type") || "";
    const data = contentType.includes("application/json")
      ? await response.json()
      : await response.text();

    if (!response.ok) {
      let message;
      if (typeof data === "string") {
        message = data.trim() || `Request failed (${response.status})`;
        if (message.toLowerCase().includes("<!doctype html")) {
          message = `Server error (${response.status}). Check the server terminal for details.`;
        }
      } else {
        message = data?.detail || data?.message || `Request failed (${response.status})`;
      }
      throw new Error(Array.isArray(message) ? message.map((item) => item.msg).join(", ") : message);
    }
    return data;
  },

  async getCsrf() {
    const existing = document.cookie.split("; ").find((item) => item.startsWith("csrf_token="));
    if (!existing) {
      await this.request("/auth/csrf");
    }
  },

  async me() {
    return this.request("/auth/me");
  },
};
