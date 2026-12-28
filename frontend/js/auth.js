function showMessage(message, isError = true) {
  const element = document.getElementById("form-message");
  element.textContent = message;
  element.style.color = isError ? "#b91c1c" : "#166534";
}

async function setupAuthForm() {
  const registerForm = document.getElementById("register-form");
  if (registerForm) {
    registerForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      const form = new FormData(registerForm);
      if (form.get("password") !== form.get("confirm_password")) {
        showMessage("Passwords do not match");
        return;
      }
      const button = registerForm.querySelector("button");
      button.disabled = true;
      try {
        await API.request("/auth/register", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            name: form.get("name"),
            email: form.get("email"),
            password: form.get("password"),
          }),
        });
        window.location.href = "/dashboard.html";
      } catch (error) {
        showMessage(error.message);
      } finally {
        button.disabled = false;
      }
    });
  }

  const loginForm = document.getElementById("login-form");
  if (loginForm) {
    loginForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      const form = new FormData(loginForm);
      const button = loginForm.querySelector("button");
      button.disabled = true;
      try {
        await API.request("/auth/login", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            email: form.get("email"),
            password: form.get("password"),
          }),
        });
        window.location.href = "/dashboard.html";
      } catch (error) {
        showMessage(error.message);
      } finally {
        button.disabled = false;
      }
    });
  }
}

setupAuthForm();
