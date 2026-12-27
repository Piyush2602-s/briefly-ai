
// ==========================================
// BRIEFLY AI - COMPLETE FRONTEND JAVASCRIPT
// ==========================================


// Get HTML elements
const inputText = document.getElementById("inputText");

const wordCount = document.getElementById("wordCount");

const summaryWordCount =
    document.getElementById("summaryWordCount");

const summaryOutput =
    document.getElementById("summaryOutput");

const clearButton =
    document.getElementById("clearButton");

const copyButton =
    document.getElementById("copyButton");

const summarizeButton =
    document.getElementById("summarizeButton");

const summaryLength =
    document.getElementById("summaryLength");

const themeToggle =
    document.getElementById("themeToggle");


// ==========================================
// 1. WORD COUNTER
// ==========================================

function countWords(text) {

    const trimmedText = text.trim();

    if (!trimmedText) {
        return 0;
    }

    return trimmedText.split(/\s+/).length;
}


// ==========================================
// 2. LIVE INPUT WORD COUNTER
// ==========================================

inputText.addEventListener("input", function () {

    const words = countWords(inputText.value);

    wordCount.textContent = `${words} words`;

});


// ==========================================
// 3. CLEAR INPUT
// ==========================================

clearButton.addEventListener("click", function () {

    inputText.value = "";

    wordCount.textContent = "0 words";

    inputText.focus();

});


// ==========================================
// 4. GENERATE AI SUMMARY
// ==========================================

summarizeButton.addEventListener("click", async function () {

    const text = inputText.value.trim();

    const length = summaryLength.value;

    // Validate input
    if (!text) {

        alert("Please enter some text first.");

        inputText.focus();

        return;

    }

    // Loading state
    summarizeButton.disabled = true;

    summarizeButton.innerHTML = "✦ Generating summary...";

    summaryOutput.textContent = "Analysing your text...";

    summaryWordCount.textContent = "Processing...";

    summaryOutput.dataset.hasSummary = "false";

    try {

        // Send request to Flask
        const response = await fetch("/summarize", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                text: text,

                length: length

            })

        });


        const data = await response.json();


        // Check response
        if (!response.ok || !data.success) {

            throw new Error(
                data.error || "Unable to generate summary."
            );

        }


        // Display generated summary
        summaryOutput.textContent = data.summary;

        summaryOutput.classList.add("summary-text");

        summaryOutput.dataset.hasSummary = "true";


        // Update summary word count
        const words = countWords(data.summary);

        summaryWordCount.textContent = `${words} words`;


    } catch (error) {

        console.error("Summarization error:", error);

        summaryOutput.textContent =
            error.message || "Something went wrong. Please try again.";

        summaryWordCount.textContent = "0 words";

        summaryOutput.dataset.hasSummary = "false";


    } finally {

        // Restore button
        summarizeButton.disabled = false;

        summarizeButton.innerHTML =
            '✦ Generate Summary <span>→</span>';

    }

});


// ==========================================
// 5. COPY SUMMARY
// ==========================================

copyButton.addEventListener("click", async function () {

    const summary = summaryOutput.textContent.trim();

    if (summaryOutput.dataset.hasSummary !== "true" || !summary) {

        alert("Generate a summary before copying.");

        return;

    }

    try {

        await navigator.clipboard.writeText(summary);

        copyButton.textContent = "Copied! ✓";

        setTimeout(function () {

            copyButton.textContent = "Copy summary";

        }, 2000);

    } catch (error) {

        console.error("Copy error:", error);

        alert("Unable to copy the summary.");

    }

});


// ==========================================
// 6. LIGHT / DARK THEME TOGGLE
// ==========================================

themeToggle.addEventListener("click", function () {

    document.body.classList.toggle("light");

});

// ==========================================
// BRIEFLY AI - DOCUMENT UPLOAD FUNCTIONALITY
// ==========================================

const uploadArea = document.getElementById("uploadArea");
const uploadInput = document.getElementById("uploadInput");
const browseButton = document.getElementById("browseButton");
const fileInfo = document.getElementById("fileInfo");
const uploadStatus = document.getElementById("uploadStatus");

// Open file browser
browseButton.addEventListener("click", function () {
    uploadInput.click();
});

// Handle selected file
uploadInput.addEventListener("change", function () {
    if (uploadInput.files.length > 0) {
        uploadDocument(uploadInput.files[0]);
    }
});

// Drag and drop events
uploadArea.addEventListener("dragover", function (event) {
    event.preventDefault();
    uploadArea.classList.add("drag-active");
});

uploadArea.addEventListener("dragleave", function () {
    uploadArea.classList.remove("drag-active");
});

uploadArea.addEventListener("drop", function (event) {
    event.preventDefault();
    uploadArea.classList.remove("drag-active");

    const file = event.dataTransfer.files[0];

    if (file) {
        uploadDocument(file);
    }
});

// Upload document to Flask
async function uploadDocument(file) {

    const allowedExtensions = ["pdf", "docx", "txt"];
    const extension = file.name.split(".").pop().toLowerCase();

    if (!allowedExtensions.includes(extension)) {
        uploadStatus.textContent = "Unsupported file format.";
        return;
    }

    if (file.size > 10 * 1024 * 1024) {
        uploadStatus.textContent = "File must be smaller than 10 MB.";
        return;
    }

    if (file.size === 0) {
        uploadStatus.textContent = "The selected file is empty.";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    fileInfo.textContent = file.name;
    uploadStatus.textContent = "Uploading and extracting text...";
    browseButton.disabled = true;

    try {
        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || "Upload failed.");
        }

        inputText.value = data.text;
        inputText.dispatchEvent(new Event("input"));

        uploadStatus.textContent =
            "✓ Document uploaded successfully!";

    } catch (error) {

        console.error("Upload error:", error);
        uploadStatus.textContent = error.message;

    } finally {

        browseButton.disabled = false;
        uploadInput.value = "";
    }
}

// ==========================================
// BRIEFLY AI - DOWNLOAD SUMMARY FUNCTIONALITY
// ==========================================

const downloadButton = document.getElementById("downloadButton");

downloadButton.addEventListener("click", function () {

    const summary = summaryOutput.textContent.trim();

    if (!summary || summary === "Your summary will appear here...") {
        alert("Please generate a summary first!");
        return;
    }

    const blob = new Blob([summary], {
        type: "text/plain;charset=utf-8"
    });

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");
    link.href = url;
    link.download = "Briefly_AI_Summary.txt";

    document.body.appendChild(link);
    link.click();

    document.body.removeChild(link);
    URL.revokeObjectURL(url);

});

// ==========================================
// BRIEFLY AI - PDF DOWNLOAD FUNCTIONALITY
// ==========================================

const downloadPdfButton = document.getElementById("downloadPdfButton");

downloadPdfButton.addEventListener("click", async function () {

    const summary = summaryOutput.textContent.trim();

    if (!summary) {
        alert("Please generate a summary first!");
        return;
    }

    downloadPdfButton.disabled = true;
    downloadPdfButton.textContent = "Generating PDF...";

    try {
        const response = await fetch("/download-pdf", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                summary: summary
            })
        });

        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.error || "PDF download failed.");
        }

        const blob = await response.blob();
        const url = URL.createObjectURL(blob);

        const link = document.createElement("a");
        link.href = url;
        link.download = "Briefly_AI_Summary.pdf";

        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);

        URL.revokeObjectURL(url);

    } catch (error) {
        alert(error.message);
        console.error("PDF download error:", error);

    } finally {
        downloadPdfButton.disabled = false;
        downloadPdfButton.innerHTML = "<span>↓</span> Download PDF";
    }

});

// ==========================================
// BRIEFLY AI - SUMMARY HISTORY
// ==========================================

const historyList = document.getElementById("historyList");
const refreshHistory = document.getElementById("refreshHistory");

async function loadSummaryHistory() {
    historyList.innerHTML =
        '<p class="history-loading">Loading your summaries...</p>';

    try {
        const response = await fetch("/history");
        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error("Unable to load summary history.");
        }

        if (data.history.length === 0) {
            historyList.innerHTML =
                '<p class="history-empty">No saved summaries yet. Generate your first summary!</p>';
            return;
        }

        historyList.innerHTML = "";

        data.history.forEach(item => {
            const card = document.createElement("div");
            card.className = "history-card";

            const heading = document.createElement("h3");
            heading.textContent = `Summary #${item.id}`;

           const summary = document.createElement("p");
summary.textContent = item.summary;
summary.className = "history-summary";

const viewButton = document.createElement("button");
viewButton.type = "button";
viewButton.className = "view-summary-button";
viewButton.textContent = "View Full Summary";

viewButton.addEventListener("click", function () {
    const isExpanded = summary.classList.toggle("expanded");

    viewButton.textContent = isExpanded
        ? "Show Less"
        : "View Full Summary";
});

const meta = document.createElement("div");
            meta.className = "history-meta";

            const length = document.createElement("span");
            length.textContent = `Length: ${item.summary_length}`;

            const date = document.createElement("span");
            date.textContent = `Created: ${item.created_at}`;

            meta.appendChild(length);
            meta.appendChild(date);

            card.appendChild(heading);
            card.appendChild(summary);
card.appendChild(viewButton);
card.appendChild(meta);

            historyList.appendChild(card);
        });

    } catch (error) {
        console.error("History error:", error);
        historyList.innerHTML =
            '<p class="history-empty">Could not load history. Please try again.</p>';
    }
}

refreshHistory.addEventListener("click", loadSummaryHistory);

// Load history when the page opens
loadSummaryHistory();