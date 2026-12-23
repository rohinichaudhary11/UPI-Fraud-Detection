(() => {
  const panel = document.getElementById("batch-analysis");
  const history = document.getElementById("history");
  const fileInput = document.getElementById("batch-file");
  const fileName = document.getElementById("batch-file-name");
  const submitButton = document.getElementById("batch-submit");
  const status = document.getElementById("batch-status");
  const resultsPanel = document.getElementById("batch-results");
  const resultsBody = document.getElementById("batch-result-rows");
  const summary = document.getElementById("batch-summary");
  const maxBytes = 1_000_000;

  history.before(panel);

  const nav = document.querySelector('.nav[aria-label="Workspace"]');
  const navLink = document.createElement("a");
  navLink.href = "#batch-analysis";
  navLink.innerHTML = '<i data-lucide="file-spreadsheet"></i>Batch CSV analysis';
  nav.append(navLink);
  navLink.addEventListener("click", () => {
    document.getElementById("sidebar").classList.remove("open");
  });
  if (window.lucide) lucide.createIcons();

  const money = new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  });

  function csrfToken() {
    const cookie = document.cookie.split("; ").find((item) => item.startsWith("csrftoken="));
    return cookie ? decodeURIComponent(cookie.split("=")[1]) : "";
  }

  function downloadCsv(filename, rows) {
    const content = rows.map((row) => row.map((value) => {
      const escaped = String(value ?? "").replace(/"/g, '""');
      return `"${escaped}"`;
    }).join(",")).join("\r\n");
    const url = URL.createObjectURL(new Blob([content], { type: "text/csv;charset=utf-8" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(url);
  }

  document.getElementById("batch-template").addEventListener("click", () => {
    downloadCsv("rupeeshield-template.csv", [
      ["type", "amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest", "newbalanceDest", "hour"],
      ["TRANSFER", "100", "500", "400", "200", "300", "9"],
    ]);
  });

  fileInput.addEventListener("change", () => {
    setSelectedFile(fileInput.files[0]);
  });

  function setSelectedFile(file) {
    fileName.textContent = file ? `${file.name} · ${(file.size / 1024).toFixed(1)} KB` : "Choose or drop a CSV file";
    submitButton.disabled = !file;
    resultsPanel.hidden = true;
    status.textContent = file ? "Ready to validate and analyze this file." : "Only transaction fields are processed; other columns are ignored.";
  }

  ["dragenter", "dragover"].forEach((eventName) => panel.addEventListener(eventName, (event) => {
    if (!event.dataTransfer?.types.includes("Files")) return;
    event.preventDefault();
    panel.classList.add("is-dragging");
  }));
  ["dragleave", "drop"].forEach((eventName) => panel.addEventListener(eventName, (event) => {
    event.preventDefault();
    if (eventName === "drop" && event.dataTransfer?.files.length) {
      const transfer = new DataTransfer();
      transfer.items.add(event.dataTransfer.files[0]);
      fileInput.files = transfer.files;
      setSelectedFile(fileInput.files[0]);
    }
    panel.classList.remove("is-dragging");
  }));

  function addCell(row, value, className) {
    const cell = document.createElement("td");
    cell.textContent = value;
    if (className) cell.className = className;
    row.append(cell);
  }

  function renderResults(data) {
    resultsBody.replaceChildren();
    data.results.forEach((result) => {
      const row = document.createElement("tr");
      if (result.error) {
        addCell(row, String(result.row));
        addCell(row, "—");
        addCell(row, "—");
        addCell(row, "Invalid row");
        addCell(row, "—");
        addCell(row, result.error);
      } else {
        addCell(row, String(result.row));
        addCell(row, result.type);
        addCell(row, money.format(result.amount), "amount");
        addCell(row, result.is_fraud ? "Flagged for review" : "Lower risk");
        addCell(row, `${(result.probability * 100).toFixed(1)}%`);
        addCell(row, result.rule_reason || (result.rule_flagged ? "Transaction rule triggered" : "Model assessment"));
      }
      resultsBody.append(row);
    });
    summary.textContent = `${data.analyzed} analyzed · ${data.failed} invalid · ${data.total} rows`;
    resultsPanel.hidden = false;
  }

  submitButton.addEventListener("click", async () => {
    const file = fileInput.files[0];
    if (!file) return;
    if (!file.name.toLowerCase().endsWith(".csv")) {
      status.textContent = "Choose a file with the .csv extension.";
      return;
    }
    if (file.size > maxBytes) {
      status.textContent = "This file is larger than the 1 MB limit.";
      return;
    }

    submitButton.disabled = true;
    submitButton.textContent = "Analyzing…";
    status.textContent = "Validating rows and running the model…";
    try {
      const formData = new FormData();
      formData.append("file", file);
      const response = await fetch("/api/batch-predict", {
        method: "POST",
        headers: { "X-CSRFToken": csrfToken() },
        body: formData,
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Batch analysis could not be completed.");
      renderResults(data);
      status.textContent = data.failed
        ? "Some rows need correction. Valid rows have been saved to this session."
        : "Batch analysis complete. Results have been saved to this session.";
      try {
        await window.refreshTransactions();
      } catch {
        status.textContent = "Batch results were saved, but the dashboard history could not be refreshed.";
      }
    } catch (error) {
      status.textContent = error.message || "Could not analyze this CSV file.";
    } finally {
      submitButton.disabled = false;
      submitButton.textContent = "Analyze CSV";
    }
  });

  document.getElementById("batch-export").addEventListener("click", () => {
    const rows = [["CSV row", "Type", "Amount (INR)", "Assessment", "Probability", "Details"]];
    resultsBody.querySelectorAll("tr").forEach((row) => {
      rows.push(Array.from(row.cells, (cell) => cell.textContent));
    });
    downloadCsv("rupeeshield-batch-results.csv", rows);
  });

  document.querySelectorAll(".nav a").forEach((link) => {
    link.addEventListener("click", () => {
      document.querySelectorAll(".nav a").forEach((item) => item.classList.toggle("active", item === link));
    });
  });
  const observer = new IntersectionObserver((entries) => {
    if (entries.some((entry) => entry.isIntersecting)) {
      document.querySelectorAll(".nav a").forEach((link) => {
        link.classList.toggle("active", link === navLink);
      });
    }
  }, { threshold: 0.35 });
  observer.observe(panel);
})();
