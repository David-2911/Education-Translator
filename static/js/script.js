// Main JavaScript for Educational Content Translator

document.addEventListener("DOMContentLoaded", function () {
  // DOM Elements - Text Translation
  const sourceText = document.getElementById("source-text");
  const targetLanguage = document.getElementById("target-language");
  const translateBtn = document.getElementById("translate-btn");
  const targetText = document.getElementById("target-text");
  const ttsBtn = document.getElementById("tts-btn");
  const ttsAudio = document.getElementById("tts-audio");

  // DOM Elements - File Translation
  const fileInput = document.getElementById("file-input");
  const uploadBox = document.getElementById("upload-box");
  const selectedFile = document.getElementById("selected-file");
  const filenameDisplay = document.getElementById("filename");
  const changeFileBtn = document.getElementById("change-file-btn");
  const fileTargetLanguage = document.getElementById("file-target-language");
  const translateFileBtn = document.getElementById("translate-file-btn");
  const fileTranslationStatus = document.getElementById(
    "file-translation-status"
  );

  // DOM Elements - Tabs
  const tabText = document.getElementById("tab-text");
  const tabFile = document.getElementById("tab-file");
  const textTranslationPanel = document.getElementById(
    "text-translation-panel"
  );
  const fileTranslationPanel = document.getElementById(
    "file-translation-panel"
  );

  // API endpoints
  const TRANSLATE_API = "/api/translate";
  const TTS_API = "/api/text-to-speech";
  const FILE_TRANSLATE_API = "/api/file-translate";
  const TTS_OPTIONS_API = "/api/tts-options";

  // Event Listeners - Text Translation
  translateBtn.addEventListener("click", translateContent);
  ttsBtn.addEventListener("click", textToSpeech);

  // Event Listeners - File Translation
  fileInput.addEventListener("change", handleFileSelect);
  uploadBox.addEventListener("click", () => fileInput.click());
  changeFileBtn.addEventListener("click", () => fileInput.click());
  translateFileBtn.addEventListener("click", translateFile);

  // Event Listeners - Drag and Drop
  uploadBox.addEventListener("dragover", handleDragOver);
  uploadBox.addEventListener("dragleave", handleDragLeave);
  uploadBox.addEventListener("drop", handleDrop);

  // Event Listeners - Tab Switching
  tabText.addEventListener("click", () => switchTab("text"));
  tabFile.addEventListener("click", () => switchTab("file"));

  // Event Listeners - Language Change
  targetLanguage.addEventListener("change", updateTtsOptions);

  // Load TTS Options
  loadTtsOptions();

  // Functions - Translation
  async function translateContent() {
    const text = sourceText.value.trim();
    const language = targetLanguage.value;

    // Validation
    if (!text) {
      displayMessage("Please enter some text to translate", true);
      return;
    }

    // Set loading state
    setLoading(true);

    try {
      const response = await fetch(TRANSLATE_API, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          text: text,
          target_language: language,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || "Translation failed");
      }

      const result = await response.json();
      displayTranslation(result);

      // Enable TTS button if translation was successful
      ttsBtn.disabled = false;
    } catch (error) {
      displayMessage(error.message, true);
      console.error("Translation error:", error);
    } finally {
      setLoading(false);
    }
  }

  // Functions - Text to Speech
  async function textToSpeech() {
    const translatedText =
      document.querySelector(".translation-body")?.textContent;
    const language = targetLanguage.value;

    // Get TTS settings from the UI
    const voiceGender =
      document.getElementById("tts-voice-gender")?.value || "female";
    const speechRate =
      document.getElementById("tts-speech-rate")?.value || "medium";
    const ttsEngine = document.getElementById("tts-engine")?.value || "auto";

    if (!translatedText) {
      showToast("No translation available for text-to-speech", true);
      return;
    }

    try {
      ttsBtn.disabled = true;
      ttsBtn.textContent = "Generating audio...";

      // Show loading indicator in the TTS panel
      const ttsStatus = document.getElementById("tts-status");
      if (ttsStatus) {
        ttsStatus.textContent =
          "Generating audio with enhanced Nigerian language support...";
        ttsStatus.style.display = "block";
      }

      const response = await fetch(TTS_API, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          text: translatedText,
          language: language,
          voice_gender: voiceGender,
          speech_rate: speechRate,
          engine: ttsEngine,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || "Text-to-speech generation failed");
      }

      // Get the audio blob
      const audioBlob = await response.blob();
      const audioUrl = URL.createObjectURL(audioBlob);

      // Set the audio source and play
      ttsAudio.src = audioUrl;
      ttsAudio.style.display = "block";

      // Update audio player controls to be more visible
      ttsAudio.className = "tts-audio-player";

      // Add download button if it doesn't exist
      if (!document.getElementById("tts-download")) {
        const downloadBtn = document.createElement("button");
        downloadBtn.id = "tts-download";
        downloadBtn.className = "action-btn";
        downloadBtn.innerHTML = '<i class="icon-download"></i> Download Audio';
        downloadBtn.onclick = () => {
          const a = document.createElement("a");
          a.href = audioUrl;
          a.download = `speech_${language}_translation.mp3`;
          a.click();
        };

        const ttsControls = document.querySelector(".tts-controls");
        if (ttsControls) {
          ttsControls.appendChild(downloadBtn);
        }
      }

      // Play the audio
      ttsAudio.play();

      // Clear status
      if (ttsStatus) {
        ttsStatus.textContent = "Audio generated successfully!";
        setTimeout(() => {
          ttsStatus.style.display = "none";
        }, 3000);
      }

      showToast(
        "Audio generated successfully with enhanced Nigerian language support"
      );
    } catch (error) {
      showToast(error.message, true);
      console.error("Text-to-speech error:", error);

      // Show error in the TTS panel
      const ttsStatus = document.getElementById("tts-status");
      if (ttsStatus) {
        ttsStatus.textContent = `Error: ${error.message}`;
        ttsStatus.classList.add("error");
      }
    } finally {
      ttsBtn.disabled = false;
      ttsBtn.innerHTML = '<i class="icon-speaker"></i> Listen (Text-to-Speech)';
    }
  }

  // Functions - File Handling
  function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
      displaySelectedFile(file);
      translateFileBtn.disabled = false;
    }
  }

  function handleDragOver(event) {
    event.preventDefault();
    event.stopPropagation();
    uploadBox.classList.add("dragover");
  }

  function handleDragLeave(event) {
    event.preventDefault();
    event.stopPropagation();
    uploadBox.classList.remove("dragover");
  }

  function handleDrop(event) {
    event.preventDefault();
    event.stopPropagation();
    uploadBox.classList.remove("dragover");

    const file = event.dataTransfer.files[0];
    if (file) {
      fileInput.files = event.dataTransfer.files;
      displaySelectedFile(file);
      translateFileBtn.disabled = false;
    }
  }

  function displaySelectedFile(file) {
    filenameDisplay.textContent = file.name;
    uploadBox.style.display = "none";
    selectedFile.style.display = "flex";
  }

  async function translateFile() {
    const file = fileInput.files[0];
    const language = fileTargetLanguage.value;

    if (!file) {
      showToast("Please select a file to translate", true);
      return;
    }

    // Validate file type
    const validExtensions = [".pdf", ".docx", ".doc", ".pptx", ".ppt", ".txt"];
    const fileExt = file.name
      .substring(file.name.lastIndexOf("."))
      .toLowerCase();

    if (!validExtensions.includes(fileExt)) {
      showToast(
        `Unsupported file format. Please use: ${validExtensions.join(", ")}`,
        true
      );
      return;
    }

    // Set loading state
    translateFileBtn.disabled = true;
    translateFileBtn.textContent = "Translating...";
    fileTranslationStatus.innerHTML =
      '<p class="loading">Translating your document, please wait...</p>';

    try {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("target_language", language);

      const response = await fetch(FILE_TRANSLATE_API, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        let errorMessage = "File translation failed";
        try {
          const errorData = await response.json();
          errorMessage = errorData.error || errorMessage;
        } catch (e) {
          // Response is not JSON, ignore
        }
        throw new Error(errorMessage);
      }

      // Get the translated file blob
      const blob = await response.blob();
      const downloadUrl = URL.createObjectURL(blob);

      // Get filename from content-disposition header or use the original name
      let filename;
      const contentDisposition = response.headers.get("content-disposition");
      if (contentDisposition) {
        const filenameMatch = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/.exec(
          contentDisposition
        );
        if (filenameMatch && filenameMatch[1]) {
          filename = filenameMatch[1].replace(/['"]/g, "");
        }
      }
      if (!filename) {
        filename = `translated_${language}_${file.name}`;
      }

      // Display download link
      fileTranslationStatus.innerHTML = `
        <div class="translation-success">
          <p>Translation completed successfully!</p>
          <a href="${downloadUrl}" download="${filename}" class="action-btn">
            <i class="icon-download"></i> Download Translated Document
          </a>
        </div>
      `;

      showToast("Document translation completed successfully");
    } catch (error) {
      fileTranslationStatus.innerHTML = `<p class="error-message">${error.message}</p>`;
      showToast(error.message, true);
      console.error("File translation error:", error);
    } finally {
      translateFileBtn.disabled = false;
      translateFileBtn.textContent = "Translate File";
    }
  }

  // Functions - Tab Switching
  function switchTab(tab) {
    if (tab === "text") {
      tabText.classList.add("active");
      tabFile.classList.remove("active");
      textTranslationPanel.classList.add("active");
      fileTranslationPanel.classList.remove("active");
    } else {
      tabText.classList.remove("active");
      tabFile.classList.add("active");
      textTranslationPanel.classList.remove("active");
      fileTranslationPanel.classList.add("active");
    }
  }

  // Utility functions for display
  function displayTranslation(data) {
    targetText.innerHTML = `
            <div class="translation-header">
                <strong>Translated to ${data.target_language}</strong>
            </div>
            <div class="translation-body">
                ${data.translated_text}
            </div>
            <div class="translation-actions">
                <button class="action-btn" onclick="copyToClipboard('${data.translated_text.replace(
                  /'/g,
                  "\\'"
                )}')">
                    <i class="icon-copy"></i> Copy
                </button>
                <button class="action-btn" onclick="downloadTranslation('${data.translated_text.replace(
                  /'/g,
                  "\\'"
                )}', '${data.target_language}')">
                    <i class="icon-download"></i> Download
                </button>
            </div>
        `;
  }

  function displayMessage(message, isError = false) {
    targetText.innerHTML = `
            <p class="${isError ? "error-message" : "info-message"}">
                ${message}
            </p>
        `;
  }

  function setLoading(isLoading) {
    if (isLoading) {
      translateBtn.disabled = true;
      translateBtn.textContent = "Translating...";
      targetText.innerHTML = '<p class="placeholder">Translating...</p>';
    } else {
      translateBtn.disabled = false;
      translateBtn.textContent = "Translate";
    }
  }

  // Initialize
  fetchAvailableLanguages();

  async function fetchAvailableLanguages() {
    try {
      const response = await fetch("/api/languages");
      if (!response.ok) {
        throw new Error("Failed to fetch languages");
      }

      const languages = await response.json();
      populateLanguageDropdown(languages);
    } catch (error) {
      console.error("Error fetching languages:", error);
    }
  }

  function populateLanguageDropdown(languages) {
    // Clear existing options
    targetLanguage.innerHTML = "";

    // Add options from API
    Object.entries(languages).forEach(([code, name]) => {
      const option = document.createElement("option");
      option.value = code;
      option.textContent = name;
      targetLanguage.appendChild(option);
    });
  }

  // Utility functions for copying and downloading translations
  window.copyToClipboard = function (text) {
    navigator.clipboard
      .writeText(text)
      .then(() => {
        showToast("Translation copied to clipboard!");
      })
      .catch((err) => {
        console.error("Could not copy text: ", err);
        showToast("Failed to copy. Please try again.", true);
      });
  };

  window.downloadTranslation = function (text, language) {
    // Create a blob with the text content
    const blob = new Blob([text], { type: "text/plain;charset=utf-8" });

    // Create a link to download the blob
    const downloadLink = document.createElement("a");
    downloadLink.href = URL.createObjectURL(blob);
    downloadLink.download = `translation_${language}_${new Date()
      .toISOString()
      .slice(0, 10)}.txt`;

    // Append to the document, click it, and remove it
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);

    // Revoke the object URL to free up memory
    URL.revokeObjectURL(downloadLink.href);

    showToast("Translation downloaded successfully!");
  };

  // Toast notification system
  function showToast(message, isError = false) {
    // Create toast container if it doesn't exist
    let toastContainer = document.querySelector(".toast-container");
    if (!toastContainer) {
      toastContainer = document.createElement("div");
      toastContainer.className = "toast-container";
      document.body.appendChild(toastContainer);
    }

    // Create new toast element
    const toast = document.createElement("div");
    toast.className = `toast ${isError ? "toast-error" : "toast-success"}`;
    toast.textContent = message;

    // Add to container
    toastContainer.appendChild(toast);

    // Show toast with animation
    setTimeout(() => {
      toast.classList.add("visible");

      // Remove toast after 3 seconds
      setTimeout(() => {
        toast.classList.remove("visible");
        setTimeout(() => {
          toastContainer.removeChild(toast);
        }, 300); // Match with CSS transition time
      }, 3000);
    }, 10);
  }

  // Functions - Load TTS Options and update UI
  async function loadTtsOptions() {
    try {
      const response = await fetch(TTS_OPTIONS_API);
      if (!response.ok) {
        throw new Error("Failed to load TTS options");
      }

      const options = await response.json();
      window.ttsOptions = options; // Store options globally

      // Update UI based on current language selection
      updateTtsOptions();
    } catch (error) {
      console.error("Error loading TTS options:", error);
    }
  }

  function updateTtsOptions() {
    const language = targetLanguage.value;
    const options = window.ttsOptions;

    if (!options) return;

    const engineSelect = document.getElementById("tts-engine");
    const voiceSelect = document.getElementById("tts-voice-gender");

    // If we have a recommended engine for this language, select it
    if (options.recommended && options.recommended[language]) {
      const recommendedEngine = options.recommended[language];

      // Check if the recommended engine is available
      if (
        options.engines.includes(recommendedEngine) ||
        recommendedEngine === "enhanced_gtts"
      ) {
        // Set the select to the recommended engine
        if (engineSelect) {
          Array.from(engineSelect.options).forEach((option) => {
            if (option.value === recommendedEngine) {
              option.selected = true;
            }
          });
        }
      }
    }

    // Update available voices based on language and gender
    if (voiceSelect && options.voices && options.voices[language]) {
      // Voice options are available for this language
      voiceSelect.disabled = false;
    } else {
      // No specific voice options for this language
      if (voiceSelect) voiceSelect.disabled = true;
    }
  }
});
