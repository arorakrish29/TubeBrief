console.log("SCRIPT LOADED!");

const summarizeBtn = document.getElementById("summarizeBtn");
const youtubeLinkInput = document.getElementById("youtubeLink");
const summaryOutput = document.getElementById("summaryOutput");
const loading = document.getElementById("loading");
const loadingText = document.getElementById("loadingText");
const basicText = document.getElementById("basicText");
const bulletText = document.getElementById("bulletText");
const examText = document.getElementById("examText");
const whisperToggle = document.getElementById("whisperToggle");
const methodUsed = document.getElementById("methodUsed");

console.log("All elements loaded!");

summarizeBtn.addEventListener("click", async (e) => {
  e.preventDefault();
  e.stopPropagation();
  console.log("BUTTON CLICKED!");

  const youtubeLink = youtubeLinkInput.value.trim();
  const language = document.getElementById("languageSelect").value;
  const useWhisper = whisperToggle.checked;

  console.log("URL:", youtubeLink);
  console.log("Language:", language);
  console.log("UseWhisper:", useWhisper);

  if (!youtubeLink) {
    alert("Please paste a video link first.");
    return;
  }

  // Update loading message based on method
  if (useWhisper) {
    loadingText.textContent = "🎙️ Whisper is processing... Please wait 2-3 minutes.";
  } else {
    loadingText.textContent = "⚡ Fetching transcript & generating all summaries...";
  }

  // Disable button, show loading
  summarizeBtn.disabled = true;
  summarizeBtn.textContent = "Processing...";
  loading.classList.remove("hidden");
  summaryOutput.classList.add("hidden");
  methodUsed.classList.add("hidden");

  // Clear old content
  basicText.textContent = "";
  bulletText.textContent = "";
  examText.textContent = "";

  try {
    // 5 minute timeout
    const controller = new AbortController();
    const timeoutId = setTimeout(() => {
      console.log("TIMEOUT!");
      controller.abort();
    }, 300000);

    const response = await fetch("http://127.0.0.1:8000/summarize", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      signal: controller.signal,
      body: JSON.stringify({
        video_url: youtubeLink,
        language: language,
        use_whisper: useWhisper
      }),
    });

    clearTimeout(timeoutId);
    console.log("Response status:", response.status);

    if (!response.ok) {
      const err = await response.json();
      console.log("Error:", err);
      throw new Error(err.detail || "Failed to fetch summary.");
    }

    const data = await response.json();
    console.log("DATA:", data);

    // Fill all 3 summary types
    basicText.textContent = data.basic_summary || "No basic summary returned.";
    bulletText.textContent = data.bullet_summary || "No bullet summary returned.";
    examText.textContent = data.exam_summary || "No exam notes returned.";

    // Show method badge
    methodUsed.textContent = "✅ Method: " + data.method_used;
    methodUsed.classList.remove("hidden");

    // Show output
    summaryOutput.classList.remove("hidden");
    console.log("All summaries displayed!");

  } catch (error) {
    console.log("ERROR:", error.name, error.message);
    if (error.name === "AbortError") {
      alert("Request timed out. Try a shorter video.");
    } else {
      alert("Error: " + error.message);
    }
  } finally {
    loading.classList.add("hidden");
    summarizeBtn.disabled = false;
    summarizeBtn.textContent = "Summarize";
    console.log("DONE!");
  }
});

// ─────────────────────────────────────────
//  Q&A — Ask a question about the video
// ─────────────────────────────────────────
const askBtn = document.getElementById("askBtn");
const qaLinkInput = document.getElementById("qaLink");
const qaQuestionInput = document.getElementById("qaQuestion");
const qaWhisperToggle = document.getElementById("qaWhisperToggle");
const qaLoading = document.getElementById("qaLoading");
const qaLoadingText = document.getElementById("qaLoadingText");
const qaOutput = document.getElementById("qaOutput");
const qaAnswer = document.getElementById("qaAnswer");
const qaMeta = document.getElementById("qaMeta");

askBtn.addEventListener("click", async (e) => {
  e.preventDefault();

  const videoUrl = qaLinkInput.value.trim();
  const question = qaQuestionInput.value.trim();
  const useWhisper = qaWhisperToggle.checked;

  if (!videoUrl) { alert("Please paste a video link."); return; }
  if (!question) { alert("Please type a question."); return; }

  qaLoadingText.textContent = useWhisper
    ? "🎙️ Whisper is transcribing... this may take a few minutes."
    : "🔍 Searching the transcript for your answer...";

  askBtn.disabled = true;
  askBtn.textContent = "Thinking...";
  qaLoading.classList.remove("hidden");
  qaOutput.classList.add("hidden");
  qaAnswer.textContent = "";
  qaMeta.textContent = "";

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 300000);

    const response = await fetch("http://127.0.0.1:8000/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      signal: controller.signal,
      body: JSON.stringify({
        video_url: videoUrl,
        question: question,
        use_whisper: useWhisper,
      }),
    });

    clearTimeout(timeoutId);

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || "Failed to get an answer.");
    }

    const data = await response.json();
    qaAnswer.textContent = data.answer;
    qaMeta.textContent = `Q: "${data.question}" • ${useWhisper ? "Whisper" : "YouTube captions"}`;
    qaOutput.classList.remove("hidden");

  } catch (error) {
    if (error.name === "AbortError") {
      alert("Request timed out. Try a shorter video.");
    } else {
      alert("Error: " + error.message);
    }
  } finally {
    qaLoading.classList.add("hidden");
    askBtn.disabled = false;
    askBtn.textContent = "Ask";
  }
});

// Allow Enter key to submit the question
qaQuestionInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") askBtn.click();
});