const state = {
  step: 1,
  pdfFile: null,
  jobDescription: "",
  score: null,
  loading: false
};

const panels = document.querySelectorAll("section");
const steps = document.querySelectorAll("ol li");
const fileInput = document.querySelector("#pdf");
const dropZone = document.querySelector("#drop-zone");
const fileName = document.querySelector("#file-name");
const filePrompt = fileName.textContent;
const fileError = document.querySelector("#file-error");
const nextButton = document.querySelector("#continue");
const description = document.querySelector("#description");
const jobError = document.querySelector("#job-error");
const backButton = document.querySelector("#back");
const analyzeButton = document.querySelector("#analyze");
const scoreDisplay = document.querySelector("#score");

function showStep(step) {
  state.step = step;
  panels.forEach((panel, index) => {
    panel.hidden = index + 1 !== step;
    const item = steps[index];
    item.classList.toggle("done", index + 1 < step);
    if (panel.hidden) item.removeAttribute("aria-current");
    else item.setAttribute("aria-current", "step");
  });
  panels[step - 1].querySelector("h2").focus();
}

function selectFile(file) {
  const valid = file && /\.pdf$/i.test(file.name) &&
    (!file.type || file.type === "application/pdf");
  state.pdfFile = valid ? file : null;
  fileName.textContent = state.pdfFile?.name ?? filePrompt;
  fileError.textContent = valid ? "" : "Please select a single PDF file.";
  nextButton.disabled = !valid;
  fileInput.value = "";
}

fileInput.addEventListener("change", () => selectFile(fileInput.files[0]));
dropZone.addEventListener("dragover", event => {
  event.preventDefault();
  dropZone.classList.add("dragging");
});
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragging"));
dropZone.addEventListener("drop", event => {
  event.preventDefault();
  dropZone.classList.remove("dragging");
  const files = event.dataTransfer.files;
  selectFile(files.length === 1 ? files[0] : null);
});

nextButton.addEventListener("click", () => {
  if (!state.pdfFile) {
    fileError.textContent = "Choose a PDF before continuing.";
    return;
  }
  document.querySelector("#resume-name").textContent = state.pdfFile.name;
  showStep(2);
});

description.addEventListener("input", () => {
  state.jobDescription = description.value;
  jobError.textContent = "";
});

backButton.addEventListener("click", () => {
  jobError.textContent = "";
  showStep(1);
});

function setLoading(loading) {
  state.loading = loading;
  analyzeButton.disabled = loading;
  backButton.disabled = loading;
  description.readOnly = loading;
  analyzeButton.textContent = loading ? "Analyzing…" : "Analyze Resume";
}

// Mock only. Replace this body with POST /match when the backend is ready.
async function analyzeResume(pdfFile, jobDescription) {
  await new Promise(resolve => setTimeout(resolve, 1200));
  return { score: 85 };
}

document.querySelector("form").addEventListener("submit", async event => {
  event.preventDefault();
  if (state.loading || state.step !== 2) return;
  if (!state.jobDescription.trim()) {
    jobError.textContent = "Enter a job description before analyzing.";
    description.focus();
    return;
  }

  jobError.textContent = "";
  setLoading(true);
  try {
    const response = await analyzeResume(state.pdfFile, state.jobDescription.trim());
    const score = response?.score;
    if (!Number.isInteger(score) || score < 0 || score > 100) {
      jobError.textContent = "The match score was invalid. Please try again.";
      return;
    }
    state.score = score;
    scoreDisplay.textContent = score + "%";
    showStep(3);
  } catch {
    jobError.textContent = "Unable to analyze your resume. Please try again.";
  } finally {
    setLoading(false);
  }
});

document.querySelector("#restart").addEventListener("click", () => {
  selectFile(null);
  fileError.textContent = "";
  document.querySelector("#resume-name").textContent = "";
  state.jobDescription = "";
  description.value = "";
  state.score = null;
  scoreDisplay.textContent = "";
  showStep(1);
});
