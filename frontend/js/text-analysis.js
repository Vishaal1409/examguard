/**
 * ExamGuard Lite — Text Analysis Module (Semantic Similarity & Collusion Detection)
 * Handles direct student answers input, CSV batch upload & parsing,
 * backend API integration with POST /analyze-text, ranking of suspicious pairs,
 * risk badge rendering, and sentence-level overlap comparison.
 */

// Current submissions state
let parsedSubmissions = [];

document.addEventListener('DOMContentLoaded', () => {
  initTextAnalysis();
});

function initTextAnalysis() {
  const loadBtn = document.getElementById('load-sample-answers-btn');
  const runBtn = document.getElementById('run-text-analysis-btn');
  const jsonInput = document.getElementById('text-json-input');
  const csvFileInput = document.getElementById('text-csv-input');
  const csvDropZone = document.getElementById('csv-drop-zone');

  const sampleData = [
    {
      student_id: "S01",
      answer: "A neural network is a computational model composed of interconnected layers of artificial neurons that learn feature representations from training data through backpropagation."
    },
    {
      student_id: "S02",
      answer: "A neural network is a computational model composed of interconnected layers of artificial neurons that learn feature representations from training data through iterative gradient descent."
    },
    {
      student_id: "S03",
      answer: "Photosynthesis is the biochemical mechanism by which green flora convert solar photon flux, water, and atmospheric carbon dioxide into glucose polymers and metabolic oxygen."
    },
    {
      student_id: "S04",
      answer: "Photosynthesis lets autotrophs turn sunlight and carbon dioxide into sugars and oxygen during the daytime cycle."
    },
    {
      student_id: "S05",
      answer: "Very short"
    }
  ];

  // Quick action: Load sample submissions
  loadBtn?.addEventListener('click', () => {
    hideTextError();
    parsedSubmissions = [...sampleData];
    if (jsonInput) {
      jsonInput.value = JSON.stringify(sampleData, null, 2);
    }
    showCsvStatus(`Loaded ${sampleData.length} sample submissions (1 short submission will be skipped).`, 'info');
  });

  // CSV File Picker Trigger
  csvDropZone?.addEventListener('click', () => {
    csvFileInput?.click();
  });

  csvFileInput?.addEventListener('change', (e) => {
    if (e.target.files && e.target.files[0]) {
      handleCsvFile(e.target.files[0]);
    }
  });

  // CSV Drag and Drop
  if (csvDropZone) {
    ['dragenter', 'dragover'].forEach(eventName => {
      csvDropZone.addEventListener(eventName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        csvDropZone.classList.add('border-blue-500', 'bg-blue-50/50');
      });
    });

    ['dragleave', 'drop'].forEach(eventName => {
      csvDropZone.addEventListener(eventName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        csvDropZone.classList.remove('border-blue-500', 'bg-blue-50/50');
      });
    });

    csvDropZone.addEventListener('drop', (e) => {
      const dt = e.dataTransfer;
      if (dt.files && dt.files.length > 0) {
        handleCsvFile(dt.files[0]);
      }
    });
  }

  // Run Semantic Analysis Button
  runBtn?.addEventListener('click', () => {
    runTextAnalysis();
  });
}

/**
 * Robust CSV Parsing supporting quotes and commas inside text
 */
function parseCSV(text) {
  const lines = text.split(/\r?\n/).filter(line => line.trim().length > 0);
  if (lines.length === 0) return [];

  const parseRow = (line) => {
    const row = [];
    let insideQuote = false;
    let entry = '';
    for (let i = 0; i < line.length; i++) {
      const char = line[i];
      if (char === '"') {
        if (insideQuote && line[i + 1] === '"') {
          entry += '"';
          i++;
        } else {
          insideQuote = !insideQuote;
        }
      } else if (char === ',' && !insideQuote) {
        row.push(entry.trim());
        entry = '';
      } else {
        entry += char;
      }
    }
    row.push(entry.trim());
    return row;
  };

  const rows = lines.map(parseRow);
  if (rows.length === 0) return [];

  // Check header row
  const header = rows[0].map(h => h.toLowerCase());
  let idIdx = 0;
  let ansIdx = 1;

  const foundId = header.findIndex(h => h.includes('student') || h.includes('id') || h.includes('roll'));
  const foundAns = header.findIndex(h => h.includes('answer') || h.includes('text') || h.includes('response') || h.includes('submission'));

  let startRow = 0;
  if (foundId !== -1 && foundAns !== -1 && foundId !== foundAns) {
    idIdx = foundId;
    ansIdx = foundAns;
    startRow = 1;
  }

  const submissions = [];
  for (let r = startRow; r < rows.length; r++) {
    const row = rows[r];
    if (row.length > Math.max(idIdx, ansIdx)) {
      const student_id = row[idIdx].replace(/^["']|["']$/g, '').trim();
      const answer = row[ansIdx].replace(/^["']|["']$/g, '').trim();
      if (student_id && answer) {
        submissions.push({ student_id, answer });
      }
    }
  }

  return submissions;
}

/**
 * Handle uploaded CSV file
 */
function handleCsvFile(file) {
  hideTextError();
  if (!file.name.toLowerCase().endsWith('.csv')) {
    showTextError('Please upload a valid CSV file (.csv extension).');
    return;
  }

  const reader = new FileReader();
  reader.onload = (e) => {
    try {
      const content = e.target.result;
      const parsed = parseCSV(content);

      if (parsed.length < 2) {
        showTextError(`Found only ${parsed.length} valid submission(s) in CSV. At least 2 submissions are required with columns "student_id, answer".`);
        return;
      }

      parsedSubmissions = parsed;
      const jsonInput = document.getElementById('text-json-input');
      if (jsonInput) {
        jsonInput.value = JSON.stringify(parsed, null, 2);
      }

      showCsvStatus(`Successfully loaded ${parsed.length} student submissions from "${file.name}". Ready to analyze.`, 'success');
    } catch (err) {
      showTextError('Could not parse CSV file. Please verify column formatting (student_id, answer).');
    }
  };
  reader.onerror = () => {
    showTextError('Failed to read the selected CSV file.');
  };
  reader.readAsText(file);
}

function showCsvStatus(message, type = 'info') {
  const statusEl = document.getElementById('csv-status-message');
  if (!statusEl) return;
  const colors = {
    info: 'text-blue-700 bg-blue-50 border-blue-200',
    success: 'text-emerald-700 bg-emerald-50 border-emerald-200',
    error: 'text-rose-700 bg-rose-50 border-rose-200'
  };
  statusEl.className = `p-3 rounded-lg border text-xs font-semibold ${colors[type] || colors.info} flex items-center justify-between`;
  statusEl.innerHTML = `
    <span>${message}</span>
    <button type="button" onclick="this.parentElement.classList.add('hidden')" class="ml-2 text-current">&times;</button>
  `;
  statusEl.classList.remove('hidden');
}

function showTextError(message) {
  const alertEl = document.getElementById('text-error-alert');
  const textEl = document.getElementById('text-error-message');
  if (alertEl && textEl) {
    textEl.textContent = message;
    alertEl.classList.remove('hidden');
    alertEl.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
}

function hideTextError() {
  document.getElementById('text-error-alert')?.classList.add('hidden');
}

/**
 * Run Text Analysis against FastAPI POST /analyze-text
 */
async function runTextAnalysis() {
  hideTextError();

  const titleInput = document.getElementById('text-exam-title');
  const jsonInput = document.getElementById('text-json-input');
  const emptyState = document.getElementById('text-empty-state');
  const resultsContainer = document.getElementById('text-results-container');
  const loadingOverlay = document.getElementById('text-loading-overlay');
  const runBtn = document.getElementById('run-text-analysis-btn');

  let submissions = [];

  // 1. Try reading from textarea if modified
  const rawText = jsonInput ? jsonInput.value.trim() : '';
  if (rawText) {
    try {
      const parsed = JSON.parse(rawText);
      if (Array.isArray(parsed)) {
        submissions = parsed;
      } else {
        showTextError('Input must be a JSON array of submissions: [{"student_id": "...", "answer": "..."}].');
        return;
      }
    } catch {
      // If not JSON, check if it's raw CSV pasted directly
      if (rawText.includes(',')) {
        submissions = parseCSV(rawText);
      } else {
        showTextError('Invalid input. Please provide valid JSON array or upload a CSV file.');
        return;
      }
    }
  } else if (parsedSubmissions.length > 0) {
    submissions = parsedSubmissions;
  }

  // 2. Validate input size
  if (!submissions || submissions.length < 2) {
    showTextError('At least 2 student submissions are required for semantic pairwise comparison.');
    return;
  }

  // Validate format of each item
  for (let i = 0; i < submissions.length; i++) {
    const s = submissions[i];
    if (!s.student_id || typeof s.answer !== 'string') {
      showTextError(`Submission #${i + 1} is missing "student_id" or "answer".`);
      return;
    }
  }

  // 3. UI Loading State
  emptyState?.classList.add('hidden');
  resultsContainer?.classList.add('hidden');
  loadingOverlay?.classList.remove('hidden');
  if (runBtn) {
    runBtn.disabled = true;
    runBtn.classList.add('opacity-50', 'cursor-not-allowed');
  }

  const payload = {
    title: (titleInput && titleInput.value.trim()) || "Cohort Text Analysis",
    submissions: submissions
  };

  const controller = new AbortController();
  const timeoutMs = 40000;
  const timeoutId = window.setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await apiFetch('/analyze-text', {
      method: 'POST',
      body: JSON.stringify(payload),
      signal: controller.signal
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail || `Server returned ${response.status} error.`);
    }

    const data = await response.json();
    loadingOverlay?.classList.add('hidden');
    renderTextResults(data, payload);
  } catch (err) {
    loadingOverlay?.classList.add('hidden');
    if (err.name === 'AbortError' || controller.signal.aborted) {
      showTextError(`The MiniLM analysis timed out after ${timeoutMs / 1000} seconds. The backend may be waking up or still processing; your input has been preserved. Please try again.`);
    } else {
      showTextError(err.message || 'Failed to complete semantic text comparison. Check server availability.');
    }
    emptyState?.classList.remove('hidden');
  } finally {
    window.clearTimeout(timeoutId);
    if (runBtn) {
      runBtn.disabled = false;
      runBtn.classList.remove('opacity-50', 'cursor-not-allowed');
    }
  }
}

/**
 * Render Backend Results (Ranked Pairs, Risk Badges, Sentence Overlap)
 */
function renderTextResults(data, requestPayload) {
  const resultsContainer = document.getElementById('text-results-container');
  const cardsList = document.getElementById('similarity-cards-list');
  const cohortSummary = document.getElementById('cohort-summary-text');
  const highRiskCountBadge = document.getElementById('stat-high-risk-count');
  const lowRiskCountBadge = document.getElementById('stat-low-risk-count');

  if (!resultsContainer || !cardsList) return;

  const pairs = data.pairs || [];
  const skipped = data.skipped || [];
  const totalSubmissions = requestPayload.submissions.length;

  // Counts by risk
  const highRisk = pairs.filter(p => (p.risk || '').toLowerCase() === 'high' || p.similarity >= 0.85);
  const medRisk = pairs.filter(p => (p.risk || '').toLowerCase() === 'medium' || (p.similarity >= 0.70 && p.similarity < 0.85));
  const lowRisk = pairs.filter(p => !highRisk.includes(p) && !medRisk.includes(p));

  // Update summary header
  if (cohortSummary) {
    let summaryText = `Cohort size: ${totalSubmissions} candidates • ${pairs.length} evaluated pairs`;
    if (skipped.length > 0) {
      summaryText += ` • ${skipped.length} short submission(s) skipped (${skipped.join(', ')})`;
    } else {
      summaryText += ` • 0 skipped`;
    }
    cohortSummary.textContent = summaryText;
  }

  if (highRiskCountBadge) {
    highRiskCountBadge.textContent = `${highRisk.length} High Collusion Risk (≥85%)`;
    highRiskCountBadge.className = highRisk.length > 0
      ? 'text-xs font-semibold px-2.5 py-1 rounded bg-rose-50 text-rose-700 border border-rose-200'
      : 'text-xs font-semibold px-2.5 py-1 rounded bg-slate-100 text-slate-600 border border-slate-200';
  }

  if (lowRiskCountBadge) {
    lowRiskCountBadge.textContent = `${medRisk.length} Medium • ${lowRisk.length} Low Risk (<70%)`;
  }

  // Clear previous cards
  cardsList.innerHTML = '';

  if (pairs.length === 0) {
    cardsList.innerHTML = `
      <div class="bg-white rounded-xl border border-slate-200 p-8 text-center text-slate-500 text-xs">
        No answer pairs met the minimum evaluation criteria.
      </div>
    `;
    resultsContainer.classList.remove('hidden');
    resultsContainer.scrollIntoView({ behavior: 'smooth' });
    return;
  }

  // Render each pair card ranked by similarity
  pairs.forEach((pair, index) => {
    const simPct = (pair.similarity * 100).toFixed(1);
    const risk = (pair.risk || 'low').toLowerCase();

    const isHigh = risk === 'high' || pair.similarity >= 0.85;
    const isMed = risk === 'medium' || (pair.similarity >= 0.70 && pair.similarity < 0.85);

    const borderClass = isHigh ? 'border-2 border-rose-300' : isMed ? 'border border-amber-300' : 'border border-slate-200';
    const scoreColor = isHigh ? 'text-rose-600' : isMed ? 'text-amber-600' : 'text-emerald-600';
    const badgeHtml = isHigh
      ? '<span class="px-2.5 py-0.5 rounded text-xs font-extrabold bg-rose-100 text-rose-800 border border-rose-300">High Collusion Risk</span>'
      : isMed
      ? '<span class="px-2.5 py-0.5 rounded text-xs font-bold bg-amber-100 text-amber-800 border border-amber-300">Medium Similarity</span>'
      : '<span class="px-2.5 py-0.5 rounded text-xs font-semibold bg-emerald-50 text-emerald-800 border border-emerald-300">Low / Benign</span>';

    // Matches display
    let matchesHtml = '';
    if (pair.matches && pair.matches.length > 0) {
      matchesHtml = `
        <div class="mt-3 bg-slate-50 rounded-lg p-3 text-xs border border-slate-200 space-y-2">
          <p class="font-bold text-slate-700">Sentence Overlap Match (Cosine Score: ${pair.matches[0].score.toFixed(3)}):</p>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-3 text-slate-600">
            <div class="bg-white p-2.5 rounded border border-slate-200">
              <span class="font-bold text-[11px] text-slate-500 block mb-1">Candidate ${escapeHtml(pair.student_a)}:</span>
              "${escapeHtml(pair.matches[0].a_sentence)}"
            </div>
            <div class="bg-white p-2.5 rounded border border-slate-200">
              <span class="font-bold text-[11px] text-slate-500 block mb-1">Candidate ${escapeHtml(pair.student_b)}:</span>
              "${escapeHtml(pair.matches[0].b_sentence)}"
            </div>
          </div>
        </div>
      `;
    } else {
      matchesHtml = `
        <p class="text-xs text-slate-500 mt-2">No direct sentence-level verbatim match detected between responses.</p>
      `;
    }

    const card = document.createElement('div');
    card.className = `bg-white rounded-xl ${borderClass} p-5 shadow-sm hover:shadow transition-shadow`;
    card.innerHTML = `
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-2 pb-2 border-b border-slate-100">
        <div class="flex items-center space-x-3">
          <span class="text-xs font-bold text-slate-400 font-mono">#${index + 1}</span>
          <span class="text-sm font-bold text-slate-900 font-mono">Candidate ${escapeHtml(pair.student_a)} &bull; Candidate ${escapeHtml(pair.student_b)}</span>
          ${badgeHtml}
        </div>
        <div class="flex items-center space-x-2">
          <span class="text-xs text-slate-500">Similarity Score:</span>
          <span class="text-lg font-black ${scoreColor} font-mono">${simPct}%</span>
        </div>
      </div>
      ${matchesHtml}
    `;
    cardsList.appendChild(card);
  });

  resultsContainer.classList.remove('hidden');
  resultsContainer.scrollIntoView({ behavior: 'smooth' });
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}
