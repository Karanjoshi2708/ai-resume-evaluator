let selectedResumeId = null;

function escapeHtml(value) {
  const element = document.createElement("div");
  element.textContent = value == null ? "" : String(value);
  return element.innerHTML;
}

function listSection(title, items) {
  if (!items || !items.length) return "";
  const values = Array.isArray(items) ? items : [items];
  return `
    <div class="report-section">
      <h3>${escapeHtml(title)}</h3>
      <ul>${values.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>
    </div>`;
}

function renderReport(report) {
  const result = report.evaluation_result;
  const details = result.details || {};
  const reportContent = document.getElementById("report-content");
  document.getElementById("report-placeholder").hidden = true;
  reportContent.hidden = false;
  reportContent.innerHTML = `
    <div class="score-ring" style="--score:${Math.round(result.score)}%"><span>${Math.round(result.score)}%</span></div>
    <p><strong>Resume:</strong> ${escapeHtml(report.filename)}</p>
    ${listSection("Matching skills", details.matching_skills)}
    ${listSection("Missing important skills", details.missing_important_skills)}
    ${listSection("Strengths", details.strengths)}
    ${listSection("Weaknesses", details.weaknesses)}
    ${listSection("Improvement suggestions", details.improvement_suggestions)}
    ${listSection("Interview questions", details.interview_questions)}
    ${details.final_verdict ? `<div class="report-section"><h3>Final verdict</h3><p>${escapeHtml(details.final_verdict)}</p></div>` : ""}
  `;
}

async function requireLogin() {
  try {
    const user = await API.me();
    document.getElementById("welcome").textContent = `Welcome, ${user.name}`;
  } catch {
    window.location.href = "/login.html";
  }
}

async function loadHistory() {
  const list = document.getElementById("history-list");
  try {
    const history = await API.request("/resumes/history");
    if (!history.length) {
      list.innerHTML = "<p>No evaluations yet.</p>";
      return;
    }
    list.innerHTML = history.map((item) => `
      <div class="history-item">
        <strong>${escapeHtml(item.filename)}</strong>
        <span>${Math.round(item.score)}%</span>
        <span>${new Date(item.created_at).toLocaleDateString()}</span>
        <div>
          <button class="button view-report" type="button" data-id="${item.id}">View</button>
          <button class="text-button delete-report" type="button" data-resume-id="${item.resume_id}">Delete</button>
        </div>
      </div>`).join("");

    document.querySelectorAll(".view-report").forEach((button) => {
      button.addEventListener("click", async () => {
        try {
          const report = await API.request(`/resumes/${button.dataset.id}`);
          renderReport(report);
          window.scrollTo({ top: 0, behavior: "smooth" });
        } catch (error) {
          showDashboardMessage(error.message);
        }
      });
    });

    document.querySelectorAll(".delete-report").forEach((button) => {
      button.addEventListener("click", async () => {
        if (!confirm("Delete this resume and all its evaluations?")) return;
        try {
          await API.request(`/resumes/${button.dataset.resumeId}`, { method: "DELETE" });
          await loadHistory();
        } catch (error) {
          showDashboardMessage(error.message);
        }
      });
    });
  } catch (error) {
    list.innerHTML = `<p>${escapeHtml(error.message)}</p>`;
  }
}

function showDashboardMessage(message) {
  document.getElementById("dashboard-message").textContent = message;
}

const fileInput = document.getElementById("resume-file");
const selectedFile = document.getElementById("selected-file");
const removeFile = document.getElementById("remove-file");
const dropzone = document.getElementById("dropzone");

fileInput.addEventListener("change", () => {
  if (fileInput.files.length) {
    selectedFile.textContent = fileInput.files[0].name;
    removeFile.hidden = false;
  }
});

removeFile.addEventListener("click", () => {
  fileInput.value = "";
  selectedFile.textContent = "Choose PDF or DOCX resume";
  removeFile.hidden = true;
  selectedResumeId = null;
});

["dragenter", "dragover"].forEach((eventName) => {
  dropzone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropzone.classList.add("dragover");
  });
});
["dragleave", "drop"].forEach((eventName) => {
  dropzone.addEventListener(eventName, (event) => {
    event.preventDefault();
    dropzone.classList.remove("dragover");
  });
});
dropzone.addEventListener("drop", (event) => {
  if (event.dataTransfer.files.length) {
    fileInput.files = event.dataTransfer.files;
    selectedFile.textContent = event.dataTransfer.files[0].name;
    removeFile.hidden = false;
  }
});

document.getElementById("evaluation-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  showDashboardMessage("");
  if (!fileInput.files.length) {
    showDashboardMessage("Please select a PDF or DOCX resume.");
    return;
  }

  const jobDescription = document.getElementById("job-description").value.trim();
  if (jobDescription.length < 20) {
    showDashboardMessage("Enter at least 20 characters of job description.");
    return;
  }

  const button = document.getElementById("evaluate-button");
  button.disabled = true;
  button.textContent = "Evaluating...";

  try {
    const form = new FormData();
    form.append("file", fileInput.files[0]);
    const upload = await API.request("/resumes/upload", { method: "POST", body: form });
    selectedResumeId = upload.id;
    const report = await API.request("/resumes/evaluate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        resume_id: selectedResumeId,
        job_description: jobDescription,
      }),
    });
    renderReport(report);
    await loadHistory();
  } catch (error) {
    showDashboardMessage(error.message);
  } finally {
    button.disabled = false;
    button.textContent = "Evaluate Resume";
  }
});

document.getElementById("logout-button").addEventListener("click", async () => {
  try {
    await API.request("/auth/logout", { method: "POST" });
  } catch {}
  window.location.href = "/login.html";
});

requireLogin();
loadHistory();
