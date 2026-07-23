import pandas as pd
import collections
import re
import json
import os
from wordcloud import WordCloud
import matplotlib.pyplot as plt

def get_clean_word(word):
    w = word.lower()
    roman_numerals = {'i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii', 'xiii', 'xiv', 'xv'}
    if w in roman_numerals:
        return w.upper()
    acronyms = {'wwii', 'wwi', 'usa', 'uk', 'ussr', 'prc', 'un'}
    if w in acronyms:
        return w.upper()
    return word.capitalize()

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Historical War Concepts Dashboard</title>
  <!-- Google Fonts: Outfit -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  
  <style>
    :root {
      --bg-dark: #070913;
      --bg-card: rgba(20, 26, 48, 0.45);
      --bg-card-hover: rgba(28, 36, 65, 0.6);
      --border-color: rgba(255, 255, 255, 0.08);
      --text-main: #f3f4f6;
      --text-muted: #9ca3af;
      --accent-primary: #8b5cf6; /* Violet */
      --accent-secondary: #06b6d4; /* Cyan */
      --accent-tertiary: #10b981; /* Emerald */
      --font-family: 'Outfit', sans-serif;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      background-color: var(--bg-dark);
      background-image: 
        radial-gradient(circle at 10% 20%, rgba(99, 102, 241, 0.15) 0%, transparent 40%),
        radial-gradient(circle at 90% 80%, rgba(6, 182, 212, 0.1) 0%, transparent 45%);
      color: var(--text-main);
      font-family: var(--font-family);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      overflow-x: hidden;
    }

    /* Premium Header */
    header {
      padding: 1.5rem 2rem;
      border-bottom: 1px solid var(--border-color);
      background: rgba(7, 9, 19, 0.8);
      backdrop-filter: blur(12px);
      position: sticky;
      top: 0;
      z-index: 100;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .header-title-container h1 {
      font-size: 1.75rem;
      font-weight: 800;
      background: linear-gradient(135deg, #c084fc 0%, #6366f1 50%, #06b6d4 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      letter-spacing: -0.5px;
    }

    .header-title-container p {
      font-size: 0.875rem;
      color: var(--text-muted);
      margin-top: 0.25rem;
    }

    .stats-badge-container {
      display: flex;
      gap: 1rem;
    }

    .stat-badge {
      background: var(--bg-card);
      border: 1px solid var(--border-color);
      padding: 0.5rem 1rem;
      border-radius: 9999px;
      font-size: 0.875rem;
      display: flex;
      align-items: center;
      gap: 0.5rem;
    }

    .stat-badge .number {
      font-weight: 700;
      color: var(--accent-secondary);
    }

    /* Main Dashboard Layout */
    .dashboard-container {
      flex: 1;
      display: grid;
      grid-template-columns: 320px 1fr 380px;
      gap: 1.5rem;
      padding: 1.5rem;
      max-width: 1800px;
      margin: 0 auto;
      width: 100%;
      height: calc(100vh - 85px);
    }

    @media (max-width: 1200px) {
      .dashboard-container {
        grid-template-columns: 1fr;
        height: auto;
        overflow-y: auto;
      }
    }

    /* Column Styles */
    .dashboard-col {
      display: flex;
      flex-direction: column;
      gap: 1.5rem;
      height: 100%;
      overflow: hidden;
    }

    @media (max-width: 1200px) {
      .dashboard-col {
        height: auto;
        overflow: visible;
      }
    }

    /* Card Panels */
    .panel-card {
      background: var(--bg-card);
      border: 1px solid var(--border-color);
      border-radius: 16px;
      backdrop-filter: blur(16px);
      display: flex;
      flex-direction: column;
      overflow: hidden;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
      transition: border-color 0.3s ease;
    }

    .panel-card:hover {
      border-color: rgba(255, 255, 255, 0.15);
    }

    .panel-header {
      padding: 1.25rem;
      border-bottom: 1px solid var(--border-color);
      font-weight: 600;
      font-size: 1.1rem;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }

    .panel-body {
      padding: 1.25rem;
      flex: 1;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 1.25rem;
    }

    /* Form & Controls */
    .form-group {
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
    }

    label {
      font-size: 0.875rem;
      font-weight: 500;
      color: var(--text-muted);
    }

    .search-input {
      background: rgba(7, 9, 19, 0.5);
      border: 1px solid var(--border-color);
      border-radius: 8px;
      padding: 0.75rem 1rem;
      color: var(--text-main);
      font-family: var(--font-family);
      font-size: 0.95rem;
      outline: none;
      transition: all 0.3s ease;
    }

    .search-input:focus {
      border-color: var(--accent-primary);
      box-shadow: 0 0 0 2px rgba(139, 92, 246, 0.2);
    }

    /* Switch & Checkbox styling */
    .checkbox-container {
      display: flex;
      align-items: center;
      gap: 0.75rem;
      cursor: pointer;
      font-size: 0.95rem;
      user-select: none;
    }

    .checkbox-container input {
      display: none;
    }

    .checkbox-custom {
      width: 20px;
      height: 20px;
      border: 2px solid var(--border-color);
      border-radius: 6px;
      display: inline-block;
      position: relative;
      transition: all 0.3s ease;
    }

    .checkbox-container input:checked + .checkbox-custom {
      background-color: var(--accent-primary);
      border-color: var(--accent-primary);
    }

    .checkbox-container input:checked + .checkbox-custom::after {
      content: '';
      position: absolute;
      left: 6px;
      top: 2px;
      width: 5px;
      height: 10px;
      border: solid white;
      border-width: 0 2px 2px 0;
      transform: rotate(45deg);
    }

    /* Slider Container */
    .slider-container {
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
    }

    .slider-header {
      display: flex;
      justify-content: space-between;
      font-size: 0.875rem;
    }

    .slider-val {
      color: var(--accent-secondary);
      font-weight: 600;
    }

    input[type="range"] {
      -webkit-appearance: none;
      width: 100%;
      height: 6px;
      border-radius: 3px;
      background: rgba(255, 255, 255, 0.1);
      outline: none;
    }

    input[type="range"]::-webkit-slider-thumb {
      -webkit-appearance: none;
      width: 16px;
      height: 16px;
      border-radius: 50%;
      background: var(--accent-secondary);
      cursor: pointer;
      transition: transform 0.1s ease;
    }

    input[type="range"]::-webkit-slider-thumb:hover {
      transform: scale(1.2);
    }

    /* Radio Group */
    .radio-group {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 0.5rem;
      background: rgba(7, 9, 19, 0.5);
      padding: 0.25rem;
      border-radius: 8px;
      border: 1px solid var(--border-color);
    }

    .radio-label {
      text-align: center;
      padding: 0.5rem;
      border-radius: 6px;
      font-size: 0.85rem;
      cursor: pointer;
      transition: all 0.2s ease;
      font-weight: 600;
    }

    .radio-group input {
      display: none;
    }

    .radio-group input:checked + .radio-label {
      background: var(--accent-primary);
      color: white;
    }

    /* Interactive Canvas Area */
    .canvas-container {
      position: relative;
      flex: 1;
      display: flex;
      align-items: center;
      justify-content: center;
      background: rgba(5, 7, 15, 0.8);
      border-radius: 12px;
      border: 1px solid rgba(255, 255, 255, 0.03);
      overflow: hidden;
    }

    canvas {
      display: block;
      width: 100%;
      height: 100%;
      cursor: default;
    }

    /* Details Panel */
    .word-details-placeholder {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      height: 100%;
      color: var(--text-muted);
      text-align: center;
      padding: 2rem;
      gap: 1rem;
    }

    .word-details-placeholder svg {
      opacity: 0.4;
      width: 48px;
      height: 48px;
    }

    .details-title-section {
      padding-bottom: 1rem;
      border-bottom: 1px solid var(--border-color);
      margin-bottom: 1rem;
    }

    .selected-concept-title {
      font-size: 2rem;
      font-weight: 800;
      color: white;
      text-shadow: 0 0 20px rgba(6, 182, 212, 0.2);
    }

    .selected-concept-meta {
      font-size: 0.9rem;
      color: var(--text-muted);
      margin-top: 0.25rem;
    }

    .selected-concept-meta span {
      color: var(--accent-secondary);
      font-weight: 700;
    }

    .war-list {
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
      overflow-y: auto;
      flex: 1;
      padding-right: 0.25rem;
    }

    .war-item {
      background: rgba(255, 255, 255, 0.02);
      border: 1px solid var(--border-color);
      padding: 0.75rem 1rem;
      border-radius: 8px;
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
      transition: all 0.2s ease;
    }

    .war-item:hover {
      background: rgba(255, 255, 255, 0.05);
      border-color: rgba(255, 255, 255, 0.12);
      transform: translateY(-1px);
    }

    .war-item-header {
      display: flex;
      justify-content: space-between;
      font-weight: 600;
      font-size: 0.95rem;
    }

    .war-item-count {
      color: var(--accent-secondary);
    }

    .war-bar-container {
      width: 100%;
      height: 4px;
      background: rgba(255, 255, 255, 0.05);
      border-radius: 2px;
      overflow: hidden;
    }

    .war-bar {
      height: 100%;
      background: linear-gradient(90deg, var(--accent-primary), var(--accent-secondary));
      border-radius: 2px;
    }

    /* Scrollbar Style */
    ::-webkit-scrollbar {
      width: 6px;
      height: 6px;
    }
    ::-webkit-scrollbar-track {
      background: rgba(0, 0, 0, 0.1);
    }
    ::-webkit-scrollbar-thumb {
      background: rgba(255, 255, 255, 0.1);
      border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb:hover {
      background: rgba(255, 255, 255, 0.25);
    }

    /* Tooltip */
    #tooltip {
      position: absolute;
      background: rgba(15, 23, 42, 0.9);
      border: 1px solid var(--accent-primary);
      padding: 0.5rem 0.75rem;
      border-radius: 8px;
      pointer-events: none;
      font-size: 0.85rem;
      color: var(--text-main);
      box-shadow: 0 4px 15px rgba(0,0,0,0.5);
      backdrop-filter: blur(8px);
      z-index: 1000;
      display: none;
      opacity: 0;
      transition: opacity 0.15s ease;
    }

    #tooltip .tooltip-word {
      font-weight: 700;
      color: var(--text-main);
      margin-bottom: 0.125rem;
    }
    
    #tooltip .tooltip-count {
      color: var(--accent-secondary);
      font-weight: 600;
    }

    /* Top concepts list */
    .top-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 0.5rem 0;
      border-bottom: 1px solid rgba(255, 255, 255, 0.04);
      font-size: 0.9rem;
    }

    .top-item-name {
      font-weight: 500;
      cursor: pointer;
    }

    .top-item-name:hover {
      color: var(--accent-secondary);
      text-decoration: underline;
    }

    .top-item-val {
      font-weight: 600;
      color: var(--accent-tertiary);
    }
  </style>
</head>
<body>

  <header>
    <div class="header-title-container">
      <h1>Historical War Concepts Explorer</h1>
      <p>Data-driven Word Cloud Visualization of War Naming Conventions & Recurring Terms</p>
    </div>
    
    <div class="stats-badge-container">
      <div class="stat-badge">
        <span>Total Battles Indexed:</span>
        <span class="number" id="badge-total-records">-</span>
      </div>
      <div class="stat-badge">
        <span>Unique Wars:</span>
        <span class="number" id="badge-total-wars">-</span>
      </div>
    </div>
  </header>

  <div class="dashboard-container">
    <!-- LEFT PANEL: CONTROLS & STATS -->
    <div class="dashboard-col">
      <div class="panel-card" style="flex: 1;">
        <div class="panel-header">
          <span>Visualization Controls</span>
        </div>
        <div class="panel-body">
          <!-- Search -->
          <div class="form-group">
            <label for="search-input">Search Concept</label>
            <input type="text" id="search-input" class="search-input" placeholder="Type a word (e.g. Civil)...">
          </div>

          <!-- Slider: Word Limit -->
          <div class="slider-container">
            <div class="slider-header">
              <label for="word-limit-range">Max Words on Cloud</label>
              <span class="slider-val" id="word-limit-val">100</span>
            </div>
            <input type="range" id="word-limit-range" min="20" max="250" value="100">
          </div>

          <!-- Slider: Min Freq -->
          <div class="slider-container">
            <div class="slider-header">
              <label for="min-freq-range">Min Word Frequency</label>
              <span class="slider-val" id="min-freq-val">1</span>
            </div>
            <input type="range" id="min-freq-range" min="1" max="50" value="1">
          </div>

          <!-- Scale Type -->
          <div class="form-group">
            <label>Font Scaling Type</label>
            <div class="radio-group">
              <input type="radio" id="scale-linear" name="scaling" value="linear">
              <label for="scale-linear" class="radio-label">Linear</label>
              
              <input type="radio" id="scale-sqrt" name="scaling" value="sqrt" checked>
              <label for="scale-sqrt" class="radio-label">Sqrt</label>
              
              <input type="radio" id="scale-log" name="scaling" value="log">
              <label for="scale-log" class="radio-label">Log</label>
            </div>
          </div>

          <!-- Filtering Toggles -->
          <div class="form-group" style="margin-top: 0.5rem; gap: 0.75rem;">
            <label>Content Filters</label>
            
            <label class="checkbox-container">
              <input type="checkbox" id="filter-war" checked>
              <span class="checkbox-custom"></span>
              Exclude dominant "War/Wars"
            </label>
            
            <label class="checkbox-container">
              <input type="checkbox" id="filter-numbers">
              <span class="checkbox-custom"></span>
              Exclude numbers / Roman numerals
            </label>
          </div>
        </div>
      </div>
      
      <!-- Mini Stats Panel -->
      <div class="panel-card" style="height: 250px;">
        <div class="panel-header">
          <span>Top 5 Concepts</span>
        </div>
        <div class="panel-body" id="top-concepts-container" style="gap: 0.25rem;">
          <!-- Populated by JS -->
        </div>
      </div>
    </div>

    <!-- CENTER PANEL: WORD CLOUD CANVAS -->
    <div class="dashboard-col" style="flex: 1;">
      <div class="panel-card" style="height: 100%;">
        <div class="panel-header">
          <span>Interactive Concept Cloud</span>
          <span style="font-size: 0.8rem; color: var(--text-muted); font-weight: normal;">Hover for details • Click to inspect historical battles</span>
        </div>
        <div class="panel-body" style="padding: 0.5rem; position: relative;">
          <div class="canvas-container" id="canvas-container">
            <canvas id="cloud-canvas"></canvas>
            <div id="tooltip">
              <div class="tooltip-word" id="tooltip-word">Concept</div>
              <div class="tooltip-count">Total Frequency: <span id="tooltip-count-val">0</span></div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- RIGHT PANEL: DETAILS -->
    <div class="dashboard-col">
      <div class="panel-card" style="height: 100%;">
        <div class="panel-header">
          <span>Concept Details</span>
        </div>
        <div class="panel-body" id="details-body">
          <div class="word-details-placeholder" id="details-placeholder">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" d="M10.5 6a7.5 7.5 0 1 0 7.5 7.5h-7.5V6Z" />
              <path stroke-linecap="round" stroke-linejoin="round" d="M13.5 10.5H21A7.5 7.5 0 0 0 13.5 3v7.5Z" />
            </svg>
            <p>Click on any word in the cloud to explore the specific historical wars it appeared in and their frequencies.</p>
          </div>
          
          <div id="details-content" style="display: none; height: 100%; flex-direction: column;">
            <div class="details-title-section">
              <div class="selected-concept-title" id="selected-word-name">Concept</div>
              <div class="selected-concept-meta">Aggregated occurrence: <span id="selected-word-freq">0</span> battles</div>
            </div>
            
            <label style="margin-bottom: 0.5rem; display: block;">Contributing Wars In Dataset:</label>
            <div class="war-list" id="selected-word-wars">
              <!-- Populated by JS -->
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <script>
    // Embedded preprocessed JSON data
    const database = /* DATA_PLACEHOLDER */;

    // UI elements
    const canvas = document.getElementById('cloud-canvas');
    const ctx = canvas.getContext('2d');
    const canvasContainer = document.getElementById('canvas-container');
    const tooltip = document.getElementById('tooltip');
    
    // Inputs
    const searchInput = document.getElementById('search-input');
    const wordLimitRange = document.getElementById('word-limit-range');
    const wordLimitVal = document.getElementById('word-limit-val');
    const minFreqRange = document.getElementById('min-freq-range');
    const minFreqVal = document.getElementById('min-freq-val');
    const filterWarCheck = document.getElementById('filter-war');
    const filterNumbersCheck = document.getElementById('filter-numbers');
    
    // Scaling radios
    const scalingRadios = document.getElementsByName('scaling');

    // Stats
    document.getElementById('badge-total-records').innerText = database.total_records.toLocaleString();
    document.getElementById('badge-total-wars').innerText = database.total_unique_wars.toLocaleString();

    // App state
    let filteredWords = [];
    let placedWords = []; // Bounding boxes for hit testing
    let hoveredWord = null;
    let selectedWord = null;

    // Helper for Roman numerals and numeric checking
    function isNumericOrRoman(str) {
      if (!isNaN(str)) return true;
      const romanRegex = /^(X[CL]|L?[XXX|XX|X]?|I[XV]|V?I{0,3}|XI{0,4}|XII{0,3})$/i;
      return romanRegex.test(str);
    }

    // Process and filter data based on user controls
    function updateFilteredData() {
      const search = searchInput.value.toLowerCase().trim();
      const limit = parseInt(wordLimitRange.value);
      const minFreq = parseInt(minFreqRange.value);
      const excludeWar = filterWarCheck.checked;
      const excludeNum = filterNumbersCheck.checked;

      // Filter words
      let words = database.words;

      if (excludeWar) {
        words = words.filter(item => item.word.toLowerCase() !== 'war' && item.word.toLowerCase() !== 'wars');
      }

      if (excludeNum) {
        words = words.filter(item => !isNumericOrRoman(item.word));
      }

      if (search) {
        words = words.filter(item => item.word.toLowerCase().includes(search));
      }

      words = words.filter(item => item.count >= minFreq);

      // Sort and slice
      filteredWords = words.slice(0, limit);
      
      // Update stats displays
      updateTopConceptsList(words.slice(0, 5));
    }

    function updateTopConceptsList(top5) {
      const container = document.getElementById('top-concepts-container');
      container.innerHTML = '';
      if (top5.length === 0) {
        container.innerHTML = '<div style="color: var(--text-muted); font-size: 0.9rem;">No concepts fit filters.</div>';
        return;
      }
      top5.forEach((item, idx) => {
        const row = document.createElement('div');
        row.className = 'top-item';
        row.innerHTML = `
          <span class="top-item-name" onclick="selectTopConcept('${item.word.replace(/'/g, "\\'")}')">${idx+1}. ${item.word}</span>
          <span class="top-item-val">${item.count}</span>
        `;
        container.appendChild(row);
      });
    }

    window.selectTopConcept = function(word) {
      const wordObj = database.words.find(w => w.word === word);
      if (wordObj) {
        showWordDetails(wordObj);
      }
    };

    // Calculate font sizes using selected scaling
    function getSelectedScaling() {
      for (const r of scalingRadios) {
        if (r.checked) return r.value;
      }
      return 'sqrt';
    }

    function computeFontSizes() {
      if (filteredWords.length === 0) return;
      const maxFreq = filteredWords[0].count;
      const minFreq = filteredWords[filteredWords.length - 1].count;
      const scaling = getSelectedScaling();

      const minFont = 14;
      const maxFont = 76;

      filteredWords.forEach(word => {
        let size = minFont;
        if (maxFreq !== minFreq) {
          const ratio = (word.count - minFreq) / (maxFreq - minFreq);
          if (scaling === 'linear') {
            size = minFont + ratio * (maxFont - minFont);
          } else if (scaling === 'sqrt') {
            size = minFont + Math.sqrt(ratio) * (maxFont - minFont);
          } else if (scaling === 'log') {
            const logMin = Math.log(minFreq || 1);
            const logMax = Math.log(maxFreq);
            const logVal = Math.log(word.count);
            if (logMax !== logMin) {
              size = minFont + ((logVal - logMin) / (logMax - logMin)) * (maxFont - minFont);
            }
          }
        }
        word.fontSize = Math.round(size);
      });
    }

    // High DPI Canvas Setup
    function setupCanvas() {
      const rect = canvasContainer.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      
      canvas.width = rect.width * dpr;
      canvas.height = rect.height * dpr;
      
      ctx.resetTransform();
      ctx.scale(dpr, dpr);
      
      // Return width/height in CSS units
      return { w: rect.width, h: rect.height };
    }

    // Overlap detection
    function intersects(r1, r2) {
      return !(r2.x > r1.x + r1.w || 
               r2.x + r2.w < r1.x || 
               r2.y > r1.y + r1.h ||
               r2.y + r2.h < r1.y);
    }

    // Dynamic word cloud layout (Archimedean spiral)
    function layoutWordCloud() {
      placedWords = [];
      const dims = setupCanvas();
      const w = dims.w;
      const h = dims.h;

      if (filteredWords.length === 0) {
        ctx.clearRect(0, 0, w, h);
        ctx.font = "20px " + varCss('--font-family');
        ctx.fillStyle = varCss('--text-muted');
        ctx.textAlign = 'center';
        ctx.fillText("No concepts match active filter criteria.", w / 2, h / 2);
        return;
      }

      computeFontSizes();

      const centerX = w / 2;
      const centerY = h / 2;
      
      // Aspect ratio correction (makes spiral elliptical to fit canvas shape)
      const aspect = h / w; 

      filteredWords.forEach((wordObj, index) => {
        const size = wordObj.fontSize;
        ctx.font = `800 ${size}px var(--font-family)`;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';

        const metrics = ctx.measureText(wordObj.word);
        
        // Approximate width and height of text box
        const textW = metrics.width + 12; // padding
        const textH = size + 8; // padding

        let placed = false;
        let theta = Math.random() * 2 * Math.PI; // Random start angle
        let r = 0;
        
        // Control variables
        const maxRadius = Math.sqrt(w*w + h*h);
        const spiralSpacing = size * 0.12; 

        let testX = centerX;
        let testY = centerY;

        while (r < maxRadius) {
          testX = centerX + r * Math.cos(theta);
          testY = centerY + r * Math.sin(theta) * aspect;

          const box = {
            x: testX - textW / 2,
            y: testY - textH / 2,
            w: textW,
            h: textH
          };

          // Check overlap with existing placed words
          let overlap = false;
          for (let i = 0; i < placedWords.length; i++) {
            if (intersects(box, placedWords[i].box)) {
              overlap = true;
              break;
            }
          }

          if (!overlap) {
            // Check out of bounds slightly
            if (box.x > 0 && box.x + box.w < w && box.y > 0 && box.y + box.h < h) {
              // Assign HSL color based on rank
              // Highly frequent words get warm cyan/green gradients, less get purple/blues
              const rankRatio = index / filteredWords.length;
              const hue = Math.round(180 + (1 - rankRatio) * 120); // 180 (Cyan) to 300 (Purple)
              const sat = 80 + Math.round((1 - rankRatio) * 20); // 80% to 100%
              const light = 60 + Math.round((1 - rankRatio) * 15); // 60% to 75%
              
              const color = `hsl(${hue}, ${sat}%, ${light}%)`;

              placedWords.push({
                word: wordObj.word,
                count: wordObj.count,
                fontSize: size,
                box: box,
                center: { x: testX, y: testY },
                color: color,
                data: wordObj
              });
              placed = true;
              break;
            }
          }

          // Advance spiral
          theta += 0.15;
          r += 0.45;
        }
      });

      drawCloud();
    }

    function varCss(name) {
      return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    }

    // Render static state onto Canvas
    function drawCloud() {
      const dims = setupCanvas();
      ctx.clearRect(0, 0, dims.w, dims.h);

      placedWords.forEach(pw => {
        const isHovered = (hoveredWord && hoveredWord.word === pw.word);
        const isSelected = (selectedWord && selectedWord.word === pw.word);

        ctx.font = `800 ${pw.fontSize}px var(--font-family)`;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';

        if (isSelected) {
          // Glow effect for selected
          ctx.shadowColor = 'rgba(255,255,255,0.7)';
          ctx.shadowBlur = 15;
          ctx.fillStyle = '#ffffff';
        } else if (isHovered) {
          ctx.shadowColor = pw.color;
          ctx.shadowBlur = 12;
          ctx.fillStyle = '#ffffff';
        } else {
          ctx.shadowBlur = 0;
          ctx.fillStyle = pw.color;
        }

        ctx.fillText(pw.word, pw.center.x, pw.center.y);
      });
      
      // Reset shadows
      ctx.shadowBlur = 0;
    }

    // Word clicking / details display
    function showWordDetails(wordObj) {
      selectedWord = wordObj;
      
      document.getElementById('details-placeholder').style.display = 'none';
      const detailsContent = document.getElementById('details-content');
      detailsContent.style.display = 'flex';
      
      document.getElementById('selected-word-name').innerText = wordObj.word;
      document.getElementById('selected-word-freq').innerText = wordObj.count.toLocaleString();

      const warList = document.getElementById('selected-word-wars');
      warList.innerHTML = '';

      const maxWarCount = Math.max(...wordObj.contributions.map(c => c.count));

      wordObj.contributions.forEach(item => {
        const pct = (item.count / maxWarCount) * 100;
        
        const warEl = document.createElement('div');
        warEl.className = 'war-item';
        warEl.innerHTML = `
          <div class="war-item-header">
            <span>${item.war}</span>
            <span class="war-item-count">${item.count} battle${item.count > 1 ? 's' : ''}</span>
          </div>
          <div class="war-bar-container">
            <div class="war-bar" style="width: ${pct}%;"></div>
          </div>
        `;
        warList.appendChild(warEl);
      });
      
      drawCloud();
    }

    // Interactivity: mouse hover / click
    function getWordAtCoord(clientX, clientY) {
      const rect = canvas.getBoundingClientRect();
      const x = clientX - rect.left;
      const y = clientY - rect.top;

      // Scan placed words (backwards so top layer is clicked first)
      for (let i = placedWords.length - 1; i >= 0; i--) {
        const pw = placedWords[i];
        if (x >= pw.box.x && x <= pw.box.x + pw.box.w &&
            y >= pw.box.y && y <= pw.box.y + pw.box.h) {
          return pw;
        }
      }
      return null;
    }

    canvas.addEventListener('mousemove', (e) => {
      const pw = getWordAtCoord(e.clientX, e.clientY);
      
      if (pw) {
        canvas.style.cursor = 'pointer';
        if (!hoveredWord || hoveredWord.word !== pw.word) {
          hoveredWord = pw;
          drawCloud();
          
          // Tooltip position and content
          const rect = canvasContainer.getBoundingClientRect();
          tooltip.style.left = (e.clientX - rect.left + 15) + 'px';
          tooltip.style.top = (e.clientY - rect.top + 15) + 'px';
          tooltip.style.display = 'block';
          tooltip.style.opacity = 1;
          
          document.getElementById('tooltip-word').innerText = pw.word;
          document.getElementById('tooltip-count-val').innerText = pw.count.toLocaleString();
        } else {
          // Follow cursor
          const rect = canvasContainer.getBoundingClientRect();
          tooltip.style.left = (e.clientX - rect.left + 15) + 'px';
          tooltip.style.top = (e.clientY - rect.top + 15) + 'px';
        }
      } else {
        canvas.style.cursor = 'default';
        if (hoveredWord) {
          hoveredWord = null;
          drawCloud();
          tooltip.style.display = 'none';
          tooltip.style.opacity = 0;
        }
      }
    });

    canvas.addEventListener('mouseleave', () => {
      if (hoveredWord) {
        hoveredWord = null;
        drawCloud();
      }
      tooltip.style.display = 'none';
      tooltip.style.opacity = 0;
    });

    canvas.addEventListener('click', (e) => {
      const pw = getWordAtCoord(e.clientX, e.clientY);
      if (pw) {
        showWordDetails(pw.data);
      }
    });

    // Inputs event listeners
    function onInputChange() {
      updateFilteredData();
      layoutWordCloud();
    }

    searchInput.addEventListener('input', onInputChange);
    
    wordLimitRange.addEventListener('input', () => {
      wordLimitVal.innerText = wordLimitRange.value;
      onInputChange();
    });
    
    minFreqRange.addEventListener('input', () => {
      minFreqVal.innerText = minFreqRange.value;
      onInputChange();
    });

    filterWarCheck.addEventListener('change', onInputChange);
    filterNumbersCheck.addEventListener('change', onInputChange);

    for (const r of scalingRadios) {
      r.addEventListener('change', () => {
        layoutWordCloud();
      });
    }

    // Resize Handler
    let resizeTimeout;
    window.addEventListener('resize', () => {
      clearTimeout(resizeTimeout);
      resizeTimeout = setTimeout(() => {
        layoutWordCloud();
      }, 200);
    });

    // Initial load
    updateFilteredData();
    // Allow canvas size to stabilize before plotting
    setTimeout(() => {
      layoutWordCloud();
    }, 100);

  </script>
</body>
</html>
"""

def main():
    csv_path = "cleaned_wars_history.csv"
    if not os.path.exists(csv_path):
        print(f"Error: {csv_path} not found.")
        return
        
    print("Loading dataset...")
    df = pd.read_csv(csv_path)
    
    # Find War column (case-insensitively)
    war_col = None
    for col in df.columns:
        if col.lower() == 'war':
            war_col = col
            break
            
    if not war_col:
        print("Error: 'War' column not found in CSV.")
        return
        
    print(f"Cleaning '{war_col}' column...")
    # Fill NaN, convert to string, strip whitespace, normalize internal spacing
    war_series = df[war_col].fillna("").astype(str)
    war_series = war_series.apply(lambda x: re.sub(r'\s+', ' ', x.strip()))
    # Filter out empty entries
    war_series = war_series[war_series != ""]
    
    # Count frequency of each exact war name
    war_counts = war_series.value_counts().to_dict()
    print(f"Total entries: {len(war_series)}")
    print(f"Unique wars: {len(war_counts)}")
    
    # Tokenization and Stopwords
    # Standard English stopwords + historical/foreign noise words in names
    stopwords = {
        'the', 'of', 'and', 'in', 'to', 'a', 'for', 'with', 'on', 'by', 'at', 'from',
        'an', 'is', 'as', 'that', 'this', 'it', 'its', 'de', 'la', 'le', 'und', 'et',
        'or', 'over', 'under', 'between', 'against', 'during', 'after', 'before',
        'through', 'into', 'onto', 'out', 'off', 'up', 'down', 'about', 'above',
        'below', 'near', 'far', 'within', 'without', 'around', 'among', 'along',
        'across', 'behind', 'beyond', 'towards', 'upon', 'first', 'second', 'third',
        'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth'
    }
    
    word_freqs = collections.defaultdict(int)
    word_contributions = collections.defaultdict(list)
    
    # Regex to split words (keeps letters, numbers, and interior apostrophes/dashes if wanted)
    word_pattern = re.compile(r"[a-zA-Z0-9]+")
    
    for war_name, count in war_counts.items():
        # Tokenize words
        tokens = word_pattern.findall(war_name)
        # Find unique tokens in this war (to prevent double counting within the same war name)
        unique_tokens = set()
        for tok in tokens:
            cleaned = get_clean_word(tok)
            # Skip stopwords, empty strings, or very short words (excluding 'I' since it's a roman numeral)
            if cleaned.lower() in stopwords:
                continue
            if len(cleaned) < 2 and cleaned != 'I':
                continue
            unique_tokens.add(cleaned)
            
        for clean_tok in unique_tokens:
            word_freqs[clean_tok] += count
            word_contributions[clean_tok].append({
                "war": war_name,
                "count": count
            })
            
    # Sort contributions by count descending
    for tok in word_contributions:
        word_contributions[tok] = sorted(word_contributions[tok], key=lambda x: x['count'], reverse=True)
        
    print(f"Total unique words/concepts identified: {len(word_freqs)}")
    
    # 1. Save static Word Cloud PNG
    print("Generating static word cloud...")
    wc = WordCloud(
        width=1600,
        height=1000,
        background_color='#0a0e17', # Sleek dark background
        colormap='cool', # Vibrant violet-to-cyan colormap
        max_words=250,
        font_path=None,
        prefer_horizontal=0.75,
        min_font_size=10,
        max_font_size=200,
        random_state=42
    )
    
    wc.generate_from_frequencies(word_freqs)
    
    # Plot and save
    plt.figure(figsize=(20, 12.5), facecolor='#0a0e17')
    plt.imshow(wc, interpolation='bilinear')
    plt.axis('off')
    plt.tight_layout(pad=0)
    plt.savefig('war_concepts_wordcloud.png', facecolor='#0a0e17', bbox_inches='tight', dpi=150)
    plt.close()
    print("Static word cloud saved to 'war_concepts_wordcloud.png'")
    
    # Sort words by frequency
    sorted_words = sorted(word_freqs.items(), key=lambda x: x[1], reverse=True)
    
    json_data = {
        "total_records": len(df),
        "total_unique_wars": len(war_counts),
        "total_concepts": len(word_freqs),
        "words": []
    }
    
    for word, freq in sorted_words:
        json_data["words"].append({
            "word": word,
            "count": freq,
            "contributions": word_contributions[word]
        })
        
    json_out_path = "war_frequencies.json"
    with open(json_out_path, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, indent=2, ensure_ascii=False)
    print(f"Interactivity data saved to '{json_out_path}'")
    
    # 2. Write out self-contained HTML Dashboard
    print("Writing HTML dashboard...")
    html_dashboard_content = HTML_TEMPLATE.replace("/* DATA_PLACEHOLDER */", json.dumps(json_data, ensure_ascii=False))
    
    html_out_path = "word_cloud_dashboard.html"
    with open(html_out_path, 'w', encoding='utf-8') as f:
        f.write(html_dashboard_content)
    print(f"Interactive dashboard generated successfully at '{html_out_path}'")
    
    # Print top 15 words/concepts for verification
    print("\nTop 15 Historical War Concepts:")
    for word, freq in sorted_words[:15]:
        print(f"  {word}: {freq}")

if __name__ == "__main__":
    main()
