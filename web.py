html = '''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Anti-Game Controller — Админка</title>
<style>
:root {
  --bg-base: #07070a;
  --bg-surface: #0f0e17;
  --bg-card: #151421;
  --bg-input: #0a0910;
  
  --neon-pink: #ff007f;
  --neon-pink-glow: rgba(255, 0, 127, 0.4);
  --neon-pink-dim: rgba(255, 0, 127, 0.15);
  
  --neon-cyan: #00f0ff;
  --neon-green: #00ff88;
  --neon-red: #ff3366;
  
  --text-main: #f1f1f5;
  --text-muted: #88869f;
  --border-color: rgba(255, 0, 127, 0.2);
  --border-subtle: rgba(255, 255, 255, 0.07);
  
  --radius-lg: 16px;
  --radius-md: 10px;
  --radius-sm: 6px;
}

* {
  box-sizing: border-box;
}

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  background-color: var(--bg-base);
  color: var(--text-main);
  margin: 0;
  padding: 0;
  min-height: 100vh;
  background-image: 
    radial-gradient(circle at 15% 15%, rgba(255, 0, 127, 0.08) 0%, transparent 40%),
    radial-gradient(circle at 85% 85%, rgba(0, 240, 255, 0.05) 0%, transparent 40%);
  background-attachment: fixed;
}

/* Header Styles */
header {
  background: rgba(15, 14, 23, 0.8);
  backdrop-filter: blur(12px);
  padding: 16px 24px;
  border-bottom: 1px solid var(--border-color);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.5), 0 1px 0 var(--neon-pink-glow);
  position: sticky;
  top: 0;
  z-index: 100;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

header h1 {
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 0.5px;
  color: #fff;
  text-shadow: 0 0 10px var(--neon-pink-glow);
  display: flex;
  align-items: center;
  gap: 10px;
}

.header-controls {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-main);
  cursor: pointer;
  user-select: none;
  background: rgba(255, 255, 255, 0.04);
  padding: 6px 10px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border-subtle);
  transition: all 0.2s ease;
}

.checkbox-label:hover {
  border-color: var(--neon-pink);
  background: var(--neon-pink-dim);
}

.checkbox-label input {
  cursor: pointer;
  accent-color: var(--neon-pink);
}

/* Main Layout */
main {
  padding: 24px 16px;
  max-width: 1300px;
  margin: 0 auto;
}

/* Collapsible Panel Card */
section.panel {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 20px 24px;
  margin-bottom: 24px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4), inset 0 0 0 1px rgba(255, 255, 255, 0.03);
  position: relative;
  overflow: hidden;
  transition: all 0.3s ease;
}

section.panel::before {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: linear-gradient(90deg, transparent, var(--neon-pink), transparent);
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: default;
  user-select: none;
}

.panel-title-wrapper {
  display: flex;
  align-items: center;
  gap: 10px;
}

.panel h2 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #fff;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.toggle-btn {
  font-size: 12px;
  color: var(--neon-pink);
  background: transparent;
  border: none;
  padding: 4px 8px;
  cursor: pointer;
  text-shadow: 0 0 5px var(--neon-pink-glow);
}

.panel-content {
  display: none;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--border-subtle);
}

section.panel.open .panel-content {
  display: block;
}

/* Config Selector Bar */
.config-select-bar {
  display: flex;
  gap: 12px;
  align-items: center;
  width: 100%;
  background: var(--bg-surface);
  padding: 12px;
  border-radius: var(--radius-md);
  border: 1px solid var(--border-subtle);
  flex-wrap: wrap;
}

.select-wrapper {
  position: relative;
  flex: 1;
  min-width: 200px;
}

.select-wrapper select {
  width: 100%;
  appearance: none;
  background: var(--bg-input);
  color: #fff;
  border: 1px solid var(--border-color);
  padding: 10px 16px;
  padding-right: 36px;
  border-radius: var(--radius-sm);
  font-size: 14px;
  font-weight: 500;
  outline: none;
  cursor: pointer;
  box-shadow: 0 0 10px rgba(0,0,0,0.5);
  transition: all 0.2s ease;
}

.select-wrapper select:focus {
  border-color: var(--neon-pink);
  box-shadow: 0 0 12px var(--neon-pink-glow);
}

.select-wrapper::after {
  content: "▼";
  font-size: 10px;
  color: var(--neon-pink);
  position: absolute;
  right: 14px;
  top: 50%;
  transform: translateY(-50%);
  pointer-events: none;
}

/* Form Controls & Inputs */
.editor-grid {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-top: 16px;
}

.field-group {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 16px;
}

.field-row {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.field-row label {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.8px;
  color: var(--text-muted);
  font-weight: 600;
}

input[type="text"], textarea {
  width: 100%;
  background: var(--bg-input);
  color: var(--text-main);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  padding: 12px 14px;
  font-size: 14px;
  outline: none;
  transition: all 0.2s ease;
}

input[type="text"]:focus, textarea:focus {
  border-color: var(--neon-pink);
  box-shadow: 0 0 10px var(--neon-pink-glow);
}

textarea {
  min-height: 240px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 13px;
  line-height: 1.5;
  resize: vertical;
}

/* Toolbars & Buttons */
.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}

button, .btn-label {
  background: var(--neon-pink-dim);
  color: #fff;
  border: 1px solid var(--neon-pink);
  border-radius: var(--radius-sm);
  padding: 9px 16px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  transition: all 0.2s ease;
  text-shadow: 0 0 5px var(--neon-pink-glow);
  box-shadow: 0 0 10px rgba(255, 0, 127, 0.1);
}

button:hover, .btn-label:hover {
  background: var(--neon-pink);
  color: #000;
  box-shadow: 0 0 15px var(--neon-pink-glow);
  text-shadow: none;
  transform: translateY(-1px);
}

button:active, .btn-label:active {
  transform: translateY(0);
}

button.danger {
  background: rgba(255, 51, 102, 0.15);
  border-color: var(--neon-red);
  color: #ff85a2;
  text-shadow: 0 0 5px rgba(255, 51, 102, 0.5);
}

button.danger:hover {
  background: var(--neon-red);
  color: #fff;
  box-shadow: 0 0 15px rgba(255, 51, 102, 0.6);
}

button.muted {
  background: rgba(255, 255, 255, 0.04);
  border-color: var(--border-subtle);
  color: var(--text-muted);
  text-shadow: none;
  box-shadow: none;
}

button.muted:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  border-color: rgba(255, 255, 255, 0.3);
}

/* Status Badges */
.badge {
  display: inline-flex;
  align-items: center;
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  background: rgba(255, 255, 255, 0.05);
  color: var(--text-muted);
  border: 1px solid var(--border-subtle);
}

.badge.active {
  background: rgba(0, 255, 136, 0.1);
  color: var(--neon-green);
  border-color: rgba(0, 255, 136, 0.3);
  box-shadow: 0 0 10px rgba(0, 255, 136, 0.2);
}

/* Tables Section */
.table-container {
  width: 100%;
  overflow-x: auto;
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
  background: var(--bg-card);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
}

table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}

th, td {
  padding: 14px 16px;
  border-bottom: 1px solid var(--border-subtle);
  font-size: 14px;
}

.browser-tab {
  min-width: 180px;
  margin-top: 10px;
  overflow-wrap: anywhere;
}

th {
  background: var(--bg-surface);
  color: var(--text-muted);
  font-weight: 600;
  text-transform: uppercase;
  font-size: 11px;
  letter-spacing: 1px;
  white-space: nowrap;
}

tr:last-child td {
  border-bottom: none;
}

tr:hover td {
  background: rgba(255, 255, 255, 0.015);
}

/* Status Indicators */
.status-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 12px;
  text-transform: uppercase;
}

.status-pill::before {
  content: "";
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

tr.online .status-pill {
  color: var(--neon-green);
}
tr.online .status-pill::before {
  background: var(--neon-green);
  box-shadow: 0 0 8px var(--neon-green);
}

tr.offline .status-pill {
  color: var(--neon-red);
}
tr.offline .status-pill::before {
  background: var(--neon-red);
  box-shadow: 0 0 8px var(--neon-red);
}

/* Control Buttons Block */
.table-actions {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.table-actions button {
  padding: 6px 10px;
  font-size: 12px;
}

/* Toast Notifications */
#toast {
  position: fixed;
  bottom: 24px;
  right: 24px;
  background: var(--bg-card);
  color: #fff;
  border: 1px solid var(--neon-pink);
  padding: 14px 24px;
  border-radius: var(--radius-md);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.8), 0 0 15px var(--neon-pink-glow);
  display: none;
  z-index: 1000;
  font-weight: 500;
  animation: slideIn 0.3s ease;
}

@keyframes slideIn {
  from { transform: translateY(100px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

.json-status {
  font-size: 11px;
  margin-top: 4px;
  display: flex;
  align-items: center;
  gap: 6px;
}
.json-status.valid { color: var(--neon-green); }
.json-status.invalid { color: var(--neon-red); }

/* Mobile Optimizations - Direct Access to Action Buttons */
@media (max-width: 768px) {
  header {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .header-controls {
    width: 100%;
    justify-content: space-between;
  }
  
  section.panel {
    padding: 16px;
  }
  
  .config-select-bar {
    flex-direction: column;
    align-items: stretch;
  }
  
  .toolbar button, .toolbar .btn-label {
    flex: 1 1 calc(50% - 10px);
  }

  /* Transform table into card layout for mobile screen so actions are on front */
  table, thead, tbody, th, td, tr {
    display: block;
  }

  thead {
    display: none;
  }

  tr {
    border-bottom: 1px solid var(--border-color);
    padding: 12px;
    background: var(--bg-card);
    margin-bottom: 12px;
    border-radius: var(--radius-md);
  }

  td {
    padding: 6px 0;
    border: none;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  td::before {
    content: attr(data-label);
    font-size: 11px;
    text-transform: uppercase;
    color: var(--text-muted);
    font-weight: 600;
  }

  td.actions-cell {
    flex-direction: column;
    align-items: stretch;
    padding-top: 10px;
    margin-top: 6px;
    border-top: 1px dashed var(--border-subtle);
  }

  td.actions-cell::before {
    margin-bottom: 8px;
  }

  .table-actions {
    width: 100%;
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
  }

  .table-actions button {
    width: 100%;
    padding: 10px 6px;
  }
}

:root {
  --bg-base: #0b1220;
  --bg-surface: #111b2b;
  --bg-card: #111b2b;
  --bg-input: #0b1422;
  --neon-pink: #43d9aa;
  --neon-pink-glow: rgba(67, 217, 170, 0.2);
  --neon-pink-dim: rgba(67, 217, 170, 0.1);
  --neon-cyan: #7cc9ff;
  --neon-green: #43d9aa;
  --neon-red: #ff7785;
  --text-main: #e8eef7;
  --text-muted: #9baac0;
  --border-color: #26374d;
  --border-subtle: #243247;
  --radius-lg: 18px;
  --radius-md: 12px;
  --radius-sm: 9px;
}

body {
  background: var(--bg-base);
  color: var(--text-main);
  font-family: "Segoe UI", Arial, sans-serif;
}

header {
  position: sticky;
  display: flex;
  padding: 14px max(20px, calc((100vw - 1380px) / 2));
  background: rgba(11, 18, 32, 0.96);
  border-bottom: 1px solid var(--border-color);
  box-shadow: none;
  backdrop-filter: blur(12px);
}

header h1 {
  font-size: 17px;
  letter-spacing: 0;
  text-shadow: none;
}

.header-controls {
  gap: 8px;
}

.header-controls button,
.header-controls .checkbox-label {
  min-height: 38px;
}

main.page-shell {
  max-width: 1420px;
  padding: 28px 24px 48px;
}

.dashboard-intro,
.section-heading,
.config-select-bar,
.toolbar {
  display: flex;
  align-items: center;
}

.dashboard-intro,
.section-heading {
  justify-content: space-between;
  gap: 16px;
}

.dashboard-intro {
  margin: 4px 0 22px;
}

.dashboard-intro h2,
.section-heading h2 {
  margin: 0;
  font-size: clamp(21px, 3vw, 28px);
  letter-spacing: -0.5px;
  text-transform: none;
}

.dashboard-intro p,
.section-heading p,
.agent-meta,
.last-seen {
  margin: 6px 0 0;
  color: var(--text-muted);
  font-size: 13px;
}

.section-heading {
  margin: 28px 0 14px;
}

.section-heading p {
  margin-bottom: 0;
}

section.panel {
  padding: 0;
  overflow: visible;
  background: var(--bg-card);
  border-color: var(--border-color);
  box-shadow: none;
}

section.panel::before {
  display: none;
}

.panel-header {
  min-height: 58px;
  padding: 14px 18px;
}

.panel h2 {
  font-size: 15px;
  text-transform: none;
  letter-spacing: 0;
}

.panel-content {
  margin: 0 18px 18px;
  padding-top: 16px;
}

.config-select-bar {
  gap: 8px;
  padding: 10px;
  background: transparent;
}

.select-wrapper {
  min-width: 160px;
}

input[type="text"],
textarea,
.select-wrapper select {
  border-color: var(--border-color);
  box-shadow: none;
}

textarea {
  min-height: 210px;
}

button,
.btn-label {
  min-height: 38px;
  padding: 8px 13px;
  background: var(--neon-pink-dim);
  border-color: #398f7a;
  color: #baf4e1;
  box-shadow: none;
  text-shadow: none;
}

button:hover,
.btn-label:hover {
  background: #287c68;
  border-color: #55c9a5;
  color: #fff;
  box-shadow: none;
  transform: none;
}

button:focus-visible,
input:focus-visible,
select:focus-visible,
textarea:focus-visible,
summary:focus-visible {
  outline: 2px solid var(--neon-cyan);
  outline-offset: 2px;
}

button:disabled {
  cursor: not-allowed;
  opacity: 0.45;
  transform: none;
}

button.danger {
  border-color: #8a4655;
  background: rgba(255, 119, 133, 0.1);
  color: #ffadb5;
}

button.danger:hover {
  background: #9e4c5b;
  border-color: #c96b78;
}

button.muted {
  border-color: var(--border-color);
  background: #18263a;
  color: var(--text-main);
}

.checkbox-label {
  border-color: var(--border-color);
  background: #152238;
}

.header-stat {
  display: inline-flex;
  min-height: 38px;
  align-items: center;
  gap: 6px;
  padding: 0 11px;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-sm);
  color: var(--text-muted);
  font-size: 13px;
  white-space: nowrap;
}

.header-stat strong {
  color: var(--text-main);
}

.focus-app {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.focus-app-info {
  min-width: 0;
}

.focus-app-info strong,
.focus-app-info span {
  display: block;
  overflow-wrap: anywhere;
}

.focus-app-info span {
  margin-top: 4px;
  color: var(--text-muted);
  font-size: 12px;
}

.focus-app button {
  flex: 0 0 auto;
}

.browser-tab {
  margin-top: 10px;
  padding: 11px 13px;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  overflow-wrap: anywhere;
}

.browser-tab-label {
  margin-bottom: 5px;
  color: var(--text-muted);
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
}

#toast {
  right: max(16px, env(safe-area-inset-right));
  bottom: max(16px, env(safe-area-inset-bottom));
  max-width: min(420px, calc(100vw - 32px));
  padding: 12px 16px;
  border-color: var(--border-color);
  background: #19263a;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
}

@media (max-width: 760px) {
  header {
    position: static;
    align-items: flex-start;
    padding: 14px 16px;
  }

  .header-controls {
    width: 100%;
    justify-content: flex-start;
  }

  main.page-shell {
    padding: 18px 14px 32px;
  }

  .dashboard-intro,
  .section-heading {
    align-items: flex-start;
  }

  .header-controls button {
    flex: 1 1 auto;
  }

  .config-select-bar {
    align-items: stretch;
  }

  .config-select-bar > button {
    flex: 1 1 40%;
  }

  .group-toolbar > * {
    flex: 1 1 44%;
    min-width: 0;
  }

  .group-filter,
  .group-toolbar input {
    flex: 1 1 100%;
  }

  .data-row {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  }

  .overview-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .primary-nav {
    width: 100%;
    overflow-x: auto;
    flex-wrap: nowrap;
    scrollbar-width: none;
  }

  .primary-nav::-webkit-scrollbar {
    display: none;
  }

  .field-group {
    grid-template-columns: minmax(0, 1fr);
  }

  .toolbar > button,
  .toolbar > .btn-label {
    flex: 1 1 44%;
  }

}

@media (max-width: 480px) {
  header {
    gap: 10px;
  }

  header h1 {
    font-size: 16px;
  }

  .header-controls {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .header-controls .checkbox-label,
  .header-controls .header-stat,
  .header-controls button {
    width: 100%;
    justify-content: center;
    font-size: 12px;
  }

  .dashboard-intro {
    align-items: stretch;
    flex-direction: column;
  }

  .dashboard-intro > button {
    align-self: flex-start;
  }

  .section-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  section.panel {
    border-radius: var(--radius-md);
  }

  .panel-header {
    padding: 12px;
  }

  .panel-content {
    margin: 0 10px 12px;
  }

  .focus-app {
    align-items: stretch;
    flex-direction: column;
  }

  .focus-app button {
    width: 100%;
  }

  .overview-card {
    padding: 12px;
  }

  .overview-card strong {
    font-size: 21px;
  }
}

.brand-subtitle {
  margin-left: 6px;
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 500;
}

.group-toolbar,
.events-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: end;
  gap: 10px;
  margin: 12px 0;
}

.group-filter,
.events-toolbar label {
  display: grid;
  gap: 5px;
  color: var(--text-muted);
  font-size: 12px;
}

.group-toolbar input,
.group-toolbar select,
.events-toolbar select,
.agent-group-select {
  min-width: 140px;
  min-height: 38px;
  padding: 7px 10px;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-sm);
  background: var(--bg-input);
  color: var(--text-main);
}

.group-assignment-label {
  display: block;
  margin: 8px 0 4px;
  color: var(--text-muted);
  font-size: 11px;
}

.data-panel {
  min-width: 0;
  overflow: hidden;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
}

.responsive-data-table {
  display: grid;
}

.data-row {
  display: grid;
  grid-template-columns: minmax(110px, 1fr) minmax(150px, 1.2fr) minmax(130px, 1fr) minmax(150px, 1fr);
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  border-bottom: 1px solid var(--border-subtle);
  overflow-wrap: anywhere;
}

.data-row:last-child { border-bottom: 0; }
.data-row small { grid-column: 1 / -1; color: var(--text-muted); }
.command-status { font-weight: 600; }
.status-queued, .status-received { color: #f2c66d; }
.status-completed { color: var(--neon-green); }
.status-failed, .event-error { color: var(--neon-red); }
.event-warning { color: #f2c66d; }
.event-severity { font-size: 11px; font-weight: 700; }
.data-row time { color: var(--text-muted); font-size: 12px; }
.event-summary { color: var(--text-muted); font-size: 13px; }
.empty-state { padding: 18px; color: var(--text-muted); text-align: center; }

.admin-section { margin-top: 28px; }

.lockscreen-panel {
  margin-top: 28px;
  overflow: hidden;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  background: var(--bg-card);
}

.lockscreen-summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 15px 18px;
  cursor: pointer;
}

.lockscreen-summary h2 {
  margin: 0;
  font-size: 16px;
}

.lockscreen-summary p {
  margin: 5px 0 0;
  color: var(--text-muted);
  font-size: 13px;
}

.lockscreen-summary-action {
  flex: 0 0 auto;
  color: var(--neon-cyan);
  font-size: 13px;
}

.lockscreen-summary-action .expanded {
  display: none;
}

.lockscreen-panel[open] .lockscreen-summary-action .collapsed {
  display: none;
}

.lockscreen-panel[open] .lockscreen-summary-action .expanded {
  display: inline;
}

.lockscreen-summary-action::after {
  display: inline-block;
  width: 8px;
  height: 8px;
  margin: 0 3px 3px 8px;
  border-right: 1.5px solid currentColor;
  border-bottom: 1.5px solid currentColor;
  content: "";
  transform: rotate(45deg);
}

.lockscreen-panel[open] .lockscreen-summary-action::after {
  margin-bottom: 0;
  transform: rotate(225deg);
}

.lockscreen-panel[open] .lockscreen-summary {
  border-bottom: 1px solid var(--border-subtle);
}

.lockscreen-panel-content {
  padding: 18px;
}

.lockscreen-editor {
  display: grid;
  gap: 14px;
  max-width: 860px;
}

.lockscreen-editor > label {
  display: grid;
  gap: 6px;
  color: var(--text-muted);
  font-size: 13px;
}

.lockscreen-editor select,
.lockscreen-editor input,
.lockscreen-editor textarea {
  width: 100%;
}

.lockscreen-preview {
  min-height: 120px;
  display: grid;
  align-content: center;
  gap: 10px;
  padding: 18px;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  background: #0d0d0d;
  text-align: center;
}

#lockscreenPreviewText {
  color: #fff;
  font-size: clamp(18px, 3vw, 28px);
  font-weight: 700;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.lockscreen-help {
  margin: 0;
  color: var(--text-muted);
  font-size: 13px;
}

@media (max-width: 640px) {
  .lockscreen-summary {
    padding: 12px;
  }

  .lockscreen-panel-content {
    padding: 12px;
  }
}

.primary-nav {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}

.primary-nav a {
  padding: 7px 10px;
  border-radius: var(--radius-sm);
  color: var(--text-muted);
  font-size: 13px;
  text-decoration: none;
}

.primary-nav a:hover,
.primary-nav a:focus-visible {
  background: #18263a;
  color: var(--text-main);
  outline: none;
}

.visually-hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

.overview-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
  margin: 0 0 18px;
}

.overview-card {
  min-width: 0;
  padding: 16px 18px;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  background: linear-gradient(145deg, #142238, #111b2b);
}

.overview-card span,
.overview-card strong {
  display: block;
}

.overview-card span {
  color: var(--text-muted);
  font-size: 12px;
}

.overview-card strong {
  margin-top: 8px;
  font-size: 25px;
  line-height: 1;
}

.overview-card.online strong { color: var(--neon-green); }
.overview-card.protected strong { color: var(--neon-cyan); }

.agent-search {
  display: flex;
  flex: 1 1 220px;
  gap: 6px;
  min-width: min(100%, 240px);
}

.agent-search input {
  min-width: 0;
  flex: 1 1 auto;
}

.agent-load-error {
  margin: 12px 0;
  padding: 12px 14px;
  border: 1px solid #8a4655;
  border-radius: var(--radius-sm);
  background: rgba(255, 119, 133, 0.1);
  color: #ffadb5;
}

.agent-load-error[hidden],
#agentsEmpty[hidden] {
  display: none;
}

.table-container {
  overflow: visible;
  border: 0;
  background: transparent;
  box-shadow: none;
}

#agentsTable,
#agentsTable tbody {
  display: block;
  width: 100%;
}

#agentsTable thead {
  display: none;
}

#agentsTable tbody {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 390px), 1fr));
  align-items: start;
  gap: 14px;
}

#agentsTable tbody tr {
  display: flex;
  min-width: 0;
  flex-direction: column;
  margin: 0;
  padding: 15px;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  background: var(--bg-card);
}

#agentsTable tbody tr:hover td {
  background: transparent;
}

#agentsTable tbody td {
  display: block;
  min-width: 0;
  padding: 7px 0;
  border: 0;
  overflow-wrap: anywhere;
}

#agentsTable tbody td::before {
  display: block;
  margin-bottom: 5px;
  color: var(--text-muted);
  font-size: 10px;
  letter-spacing: 0.5px;
}

#agentsTable td[data-label="Статус"],
#agentsTable td[data-label="Защита"] {
  display: inline-flex;
  align-items: center;
  padding: 3px 0;
}

#agentsTable td[data-label="Статус"]::before,
#agentsTable td[data-label="Защита"]::before {
  display: none;
}

#agentsTable td[data-label="Имя ПК"] b {
  display: block;
  font-size: 17px;
}

#agentsTable td[data-label="Имя ПК"] input {
  flex: 1 1 auto;
  min-width: 0;
  padding: 8px 10px !important;
}

#agentsTable td[data-label="Имя ПК"] button {
  flex: 0 0 auto;
  min-height: 34px;
  white-space: nowrap;
}

#agentsTable td[data-label="Agent ID"],
#agentsTable td[data-label="Контакт"] {
  color: var(--text-muted);
  font-size: 11px;
}

#agentsTable td[data-label="Конфиг"] .select-wrapper {
  min-width: 0 !important;
}

#agentsTable .focus-app {
  flex-wrap: wrap;
}

#agentsTable .focus-app-info {
  min-width: 160px;
  flex: 1 1 160px;
}

#agentsTable .focus-app button,
#agentsTable .browser-tab button {
  min-height: 34px;
  padding: 7px 10px;
}

#agentsTable .browser-tab {
  min-width: 0;
}

#agentsTable .browser-tab-label {
  margin: 2px 0 5px;
}

#agentsTable td.actions-cell {
  padding-top: 11px;
  border-top: 1px solid var(--border-subtle);
}

#agentsTable td.actions-cell::before {
  margin-bottom: 8px;
}

#agentsTable .table-actions {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 7px;
}

#agentsTable .table-actions button {
  min-width: 0;
  min-height: 40px;
  padding: 7px;
}

#agentsTable .table-actions button:last-child {
  grid-column: 1 / -1;
}

@media (max-width: 760px) {
  header {
    flex-direction: column;
  }

  .overview-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .primary-nav {
    width: 100%;
    overflow-x: auto;
    flex-wrap: nowrap;
  }

  .group-toolbar > * {
    flex: 1 1 44%;
    min-width: 0;
  }

  .group-filter,
  .agent-search,
  .group-toolbar > input {
    flex: 1 1 100%;
  }

  .agent-search input {
    min-width: 0;
  }

  .data-row {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  }

  #agentsTable tbody {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 480px) {
  header h1 {
    align-items: baseline;
    flex-wrap: wrap;
  }

  .brand-subtitle {
    margin-left: 0;
  }

  .overview-card {
    padding: 12px;
  }

  .overview-card strong {
    font-size: 21px;
  }

  #agentsTable tbody tr {
    padding: 12px;
    border-radius: var(--radius-md);
  }

  #agentsTable tbody td[data-label="Имя ПК"] > div {
    display: flex !important;
    flex-wrap: wrap;
  }

  #agentsTable td[data-label="Имя ПК"] input {
    flex: 1 1 170px;
  }

  #agentsTable .focus-app {
    align-items: stretch;
    flex-direction: column;
  }

  #agentsTable .focus-app button,
  #agentsTable .browser-tab button {
    width: 100%;
  }
}
</style>
</head>
<body>

<header>
  <h1>🛡️ Anti-Game Controller <span class="brand-subtitle">Сетевая панель</span></h1>
  <nav class="primary-nav" aria-label="Быстрый переход">
    <a href="#agentsHeading">Компьютеры</a>
    <a href="#configPanel">Конфигурации</a>
    <a href="#lockscreenSection">Экран блокировки</a>
    <a href="#commandsHeading">Команды</a>
    <a href="#eventsHeading">События</a>
  </nav>
  <div class="header-controls">
    <label class="checkbox-label">
      <input type="checkbox" id="onlyOnlineCheck" onchange="toggleOnlyOnline(this.checked)">
      Только в сети
    </label>
    <span class="header-stat">ПК <strong id="agentCount">0</strong></span>
    <span class="header-stat">Конфиги <strong id="configCount">0</strong></span>
    <button type="button" class="muted" onclick="loadAgents()">↻ Обновить</button>
    <button type="button" class="danger" onclick="cleanupOfflineAgents()">Очистить offline</button>
  </div>
</header>

<main class="page-shell">
  <section class="dashboard-intro">
    <div>
      <h2>Устройства</h2>
      <p>Состояние компьютеров, приложение в фокусе и быстрые действия.</p>
    </div>
  </section>

  <section class="overview-grid" aria-label="Сводка сети">
    <article class="overview-card">
      <span>Всего компьютеров</span>
      <strong id="summaryTotal">0</strong>
    </article>
    <article class="overview-card online">
      <span>В сети</span>
      <strong id="summaryOnline">0</strong>
    </article>
    <article class="overview-card protected">
      <span>Защита включена</span>
      <strong id="summaryProtected">0</strong>
    </article>
    <article class="overview-card">
      <span>Групп</span>
      <strong id="summaryGroups">0</strong>
    </article>
  </section>

  <!-- Collapsible Section -->
  <section class="panel" id="configPanel">
    <div class="panel-header">
      <div class="panel-title-wrapper">
        <h2>Управление Конфигурациями</h2>
      </div>
      <button type="button" class="toggle-btn" id="togglePanelBtn"
        aria-expanded="false" aria-controls="configContent" onclick="toggleConfigPanel()">Развернуть</button>
    </div>

    <div class="panel-content" id="configContent">
      <!-- Top Dropdown & Actions Bar -->
      <div class="config-select-bar">
        <div class="select-wrapper">
          <select id="configSelect" onchange="onConfigDropdownChange(this.value)">
            <option value="">-- Выберите конфиг --</option>
          </select>
        </div>
        <button type="button" onclick="newConfig()">+ Новый</button>
        <button type="button" class="muted" onclick="loadConfigs()">↻ Обновить список</button>
      </div>

      <div class="editor-grid">
        <div class="field-group">
          <div class="field-row">
            <label for="configName">Название конфига</label>
            <input id="configName" type="text" placeholder="Например: Класс 5А">
          </div>
          <div class="field-row">
            <label for="agentName">Имя компьютера по умолчанию</label>
            <input id="agentName" type="text" placeholder="Например: Класс 5А - ПК1">
          </div>
        </div>

        <div class="field-group">
          <div class="field-row">
            <label for="blockedProcesses">Запрещённые процессы (по одному на строку)</label>
            <textarea id="blockedProcesses" spellcheck="false" placeholder="game.exe"></textarea>
          </div>
          <div class="field-row">
            <label for="blockedWebsites">Запрещённые сайты (по одному на строку)</label>
            <textarea id="blockedWebsites" spellcheck="false" placeholder="example.com"></textarea>
          </div>
        </div>
        <div class="field-group">
          <div class="field-row">
            <label for="checkInterval">Интервал проверки, секунд</label>
            <input id="checkInterval" type="number" min="1" max="60" value="5">
          </div>
          <div class="field-row">
            <label for="configTheme">Тема приложения</label>
            <select id="configTheme">
              <option value="dark">Тёмная</option>
              <option value="light">Светлая</option>
            </select>
          </div>
        </div>
        <div class="field-group config-checkboxes">
          <label class="checkbox-label"><input id="configAutoStart" type="checkbox"> Запускать защиту автоматически</label>
          <label class="checkbox-label"><input id="configProcessProtection" type="checkbox"> Защищать процессы</label>
          <label class="checkbox-label"><input id="configAutostartTask" type="checkbox"> Запускать программу при входе</label>
          <label class="checkbox-label"><input id="configNotifications" type="checkbox"> Показывать уведомления</label>
        </div>
        <div class="field-row">
          <label for="notificationMessage">Текст уведомления</label>
          <textarea id="notificationMessage" spellcheck="false"></textarea>
        </div>

        <div class="toolbar">
          <button type="button" onclick="saveConfig()">💾 Сохранить</button>
          <button type="button" class="danger" onclick="deleteConfig()">🗑️ Удалить</button>
          <button type="button" class="muted" onclick="applyConfigToAllAgents()">⚡ Назначить всем ПК</button>
          <button type="button" class="muted" onclick="exportSelectedConfig()">📤 Экспорт JSON</button>
          <button type="button" class="muted" onclick="exportAllConfigs()">📦 Экспорт всех</button>
          
          <label class="btn-label muted">
            <input id="configImportFile" type="file" accept=".json,application/json" style="display:none" onchange="importConfigFile(event)">
            📥 Импорт JSON
          </label>
        </div>
      </div>
    </div>
  </section>

  <section class="agent-section" aria-labelledby="agentsHeading">
    <div class="section-heading">
      <div>
        <h2 id="agentsHeading">Компьютеры</h2>
        <p>Последний контакт и команды обновляются автоматически.</p>
      </div>
      <span class="header-stat">В сети <strong id="onlineCount">0</strong></span>
    </div>
    <div class="group-toolbar">
      <div class="agent-search">
        <label class="visually-hidden" for="agentSearch">Поиск компьютеров</label>
        <input id="agentSearch" type="text" placeholder="Поиск по имени, IP, процессу…"
          title="Быстрый поиск (клавиша /)" oninput="filterAgents(this.value)">
        <button type="button" class="muted" onclick="clearAgentSearch()" aria-label="Очистить поиск">Очистить</button>
      </div>
      <div class="group-filter">
        <label for="groupFilter">Группа</label>
        <select id="groupFilter" onchange="loadAgents()">
          <option value="">Все компьютеры</option>
          <option value="__none__">Без группы</option>
        </select>
      </div>
      <input id="newGroupName" type="text" maxlength="80" placeholder="Новая группа">
      <button type="button" onclick="createGroup()">Создать группу</button>
      <button type="button" class="danger" onclick="deleteSelectedGroup()">Удалить группу</button>
      <button type="button" onclick="runGroupCommand('start_protection')">▶ Включить защиту группе</button>
      <button type="button" class="muted" onclick="runGroupCommand('stop_protection')">■ Остановить защиту группе</button>
      <button type="button" class="muted" onclick="applyConfigToGroup()">Назначить конфиг группе</button>
    </div>
    <div class="table-container">
      <table id="agentsTable">
        <thead>
          <tr>
            <th>Статус</th>
            <th>Имя ПК</th>
            <th>Agent ID</th>
            <th>IP</th>
            <th>Защита</th>
            <th>Конфиг</th>
            <th>Сейчас в фокусе</th>
            <th>Последний контакт</th>
            <th>Действия</th>
          </tr>
        </thead>
        <tbody></tbody>
      </table>
    </div>
    <div id="agentsEmpty" class="empty-state" hidden></div>
    <div id="agentLoadError" class="agent-load-error" role="status" hidden></div>
  </section>

  <details class="lockscreen-panel" id="lockscreenSection" aria-labelledby="lockscreenHeading">
    <summary class="lockscreen-summary">
      <div>
        <h2 id="lockscreenHeading">Экран блокировки</h2>
        <p>Настройки текста и картинки для выбранного компьютера</p>
      </div>
      <span class="lockscreen-summary-action">
        <span class="collapsed">Настроить</span>
        <span class="expanded">Свернуть</span>
      </span>
    </summary>
    <div class="lockscreen-panel-content">
      <div class="lockscreen-editor">
        <label for="lockscreenAgentSelect">Компьютер
          <select id="lockscreenAgentSelect" onchange="onLockscreenAgentChange(this.value)">
            <option value="">Загрузка компьютеров…</option>
          </select>
        </label>
        <label for="lockscreenTheme">Готовая тема
          <select id="lockscreenTheme" onchange="applyLockscreenTheme(this.value)">
            <option value="">Свой текст</option>
            <option value="focus">Фокус-покус</option>
            <option value="quest">Миссия: сосредоточиться</option>
            <option value="space">Космопатруль</option>
            <option value="cat">Кот-сисадмин</option>
            <option value="boss">Режим босса</option>
          </select>
        </label>
        <label for="lockscreenText">Текст на экране (до 500 символов)
          <textarea id="lockscreenText" rows="5" maxlength="500"
            oninput="onLockscreenTextInput()"></textarea>
        </label>
        <label for="lockscreenImageUrl">Ссылка на картинку (необязательно)
          <input id="lockscreenImageUrl" type="url" maxlength="2048"
            placeholder="https://example.com/picture.png"
            oninput="onLockscreenImageUrlInput()">
        </label>
        <p class="lockscreen-help">
          Картинка скачивается на выбранный ПК. На экране блокировки показывается
          только локально сохранённая картинка и текст — ссылка там не отображается.
          Если скачать или показать картинку не удастся, останется только текст.
        </p>
        <div class="lockscreen-preview" aria-live="polite">
          <strong>Пример текста на экране</strong>
          <div id="lockscreenPreviewText"></div>
        </div>
        <button type="button" onclick="saveLockscreenSettings()">
          Сохранить и отправить на ПК
        </button>
        <div id="lockscreenSettingsStatus" role="status" class="lockscreen-help"></div>
      </div>
    </div>
  </details>

  <section class="admin-section" aria-labelledby="commandsHeading">
    <div class="section-heading">
      <div>
        <h2 id="commandsHeading">Выполнение команд</h2>
        <p>Статус отправленных действий на компьютерах.</p>
      </div>
      <button type="button" class="muted" onclick="loadCommandStatuses()">Обновить</button>
    </div>
    <div id="commandStatuses" class="data-panel"></div>
  </section>

  <section class="admin-section" aria-labelledby="eventsHeading">
    <div class="section-heading">
      <div>
        <h2 id="eventsHeading">События</h2>
        <p>Блокировки, изменения состояния и ошибки агентов.</p>
      </div>
      <button type="button" class="muted" onclick="loadEvents()">Обновить</button>
    </div>
    <div class="events-toolbar">
      <label>Период
        <select id="eventPeriod" onchange="loadEvents()">
          <option value="1">Последний час</option>
          <option value="24" selected>24 часа</option>
          <option value="168">7 дней</option>
          <option value="720">30 дней</option>
        </select>
      </label>
      <label>Хранить
        <select id="eventRetention" onchange="saveEventRetention(this.value)">
          <option value="7">7 дней</option>
          <option value="30" selected>30 дней</option>
          <option value="90">90 дней</option>
        </select>
      </label>
      <span id="eventSummary" class="event-summary"></span>
    </div>
    <div id="eventList" class="data-panel"></div>
  </section>
</main>

<div id="toast"></div>

<script>
let selectedConfigId = "";
let cachedConfigs = [];
let configEditorDirty = false;
let agentsRequestInFlight = false;
let lastAgentsRenderKey = "";
let configAdditionalFields = {};
let cachedGroups = [];
let cachedAgents = [];
let agentSearchTimer = null;
let commandStatusRequestInFlight = false;
let eventsRequestInFlight = false;
let selectedLockscreenAgentId = "";
let lockscreenEditorDirty = false;
const LOCKSCREEN_THEMES = {
  focus: "ФОКУС ПОКУС\\n\\nКОМПЬЮТЕР В БЛОКУС\\n\\nВЫ УСТАНОВИЛИ МАЙНЕР\\n\\nКОМПЬЮТЕР ДОБЫВАЕТ НАМ $$$",
  quest: "МИССИЯ: СОСРЕДОТОЧИТЬСЯ\\n\\nАГЕНТ, ВЕРНИСЬ К ЗАДАНИЮ!\\n\\nНАГРАДА: МОЗГИ +100",
  space: "КОСМОПАТРУЛЬ НА СВЯЗИ\\n\\nОТКЛОНЕНИЕ К ИГРАМ\\n\\nЗАБЛОКИРОВАНО!",
  cat: "КОТ-СИСАДМИН СЛЕДИТ\\n\\nМЯУ — ПОРА ЗАНИМАТЬСЯ ДЕЛОМ",
  boss: "РЕЖИМ БОССА\\n\\nСНАЧАЛА ЗАДАНИЕ\\n\\nПОТОМ ПОБЕДНЫЙ ЛУТ!",
};

// Cookie Helpers
function setCookie(name, value, days = 365) {
    const expires = new Date(Date.now() + days * 864e5).toUTCString();
    document.cookie = `${name}=${encodeURIComponent(value)}; expires=${expires}; path=/`;
}

function getCookie(name) {
    return document.cookie.split('; ').reduce((acc, curr) => {
        const [key, val] = curr.split('=');
        return key === name ? decodeURIComponent(val || '') : acc;
    }, '');
}

function initOnlineFilter() {
    const saved = getCookie("only_online_filter");
    const checkbox = document.getElementById("onlyOnlineCheck");
    if (checkbox) {
        checkbox.checked = saved === "true";
    }
}

function toggleOnlyOnline(checked) {
    setCookie("only_online_filter", checked);
    loadAgents();
}

function toggleConfigPanel() {
    const panel = document.getElementById("configPanel");
    const btn = document.getElementById("togglePanelBtn");
    panel.classList.toggle("open");
    if (panel.classList.contains("open")) {
        btn.textContent = "Свернуть";
        btn.setAttribute("aria-expanded", "true");
    } else {
        btn.textContent = "Развернуть";
        btn.setAttribute("aria-expanded", "false");
    }
}

function filterAgents(value) {
    if (agentSearchTimer) clearTimeout(agentSearchTimer);
    agentSearchTimer = setTimeout(() => {
        agentSearchTimer = null;
        lastAgentsRenderKey = "";
        loadAgents();
    }, 180);
}

function clearAgentSearch() {
    const search = document.getElementById("agentSearch");
    search.value = "";
    filterAgents("");
    search.focus();
}

function markConfigEditorDirty() {
    configEditorDirty = true;
}

function defaultConfigBody() {
    return JSON.stringify({
        agent_name: "",
        blocked_processes: [],
        blocked_websites: [],
        check_interval: 5,
        auto_start: true,
        show_notifications: true,
        notification_message: "⚠️ Доступ запрещен!",
        enable_autostart: true,
        enable_process_protection: true,
        theme: "dark"
    }, null, 2);
}

function escapeAttr(value) {
    return String(value || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function russianCountForm(count, forms) {
    const lastTwo = Math.abs(count) % 100;
    const last = lastTwo % 10;
    if (lastTwo >= 11 && lastTwo <= 14) return forms[2];
    if (last === 1) return forms[0];
    if (last >= 2 && last <= 4) return forms[1];
    return forms[2];
}

function fillConfigForm(body) {
    if (!body || typeof body !== "object" || Array.isArray(body)) {
        throw new Error("Конфигурация должна быть JSON-объектом");
    }
    const fields = [
        "agent_name", "blocked_processes", "blocked_websites", "check_interval",
        "auto_start", "show_notifications", "notification_message",
        "enable_autostart", "enable_process_protection", "theme"
    ];
    configAdditionalFields = Object.fromEntries(
        Object.entries(body || {}).filter(([key]) => !fields.includes(key))
    );
    document.getElementById("agentName").value = body.agent_name || "";
    document.getElementById("blockedProcesses").value =
        (body.blocked_processes || []).join("\\n");
    document.getElementById("blockedWebsites").value =
        (body.blocked_websites || []).join("\\n");
    document.getElementById("checkInterval").value = body.check_interval || 5;
    document.getElementById("configTheme").value = body.theme || "dark";
    document.getElementById("configAutoStart").checked = body.auto_start !== false;
    document.getElementById("configProcessProtection").checked =
        body.enable_process_protection !== false;
    document.getElementById("configAutostartTask").checked =
        body.enable_autostart !== false;
    document.getElementById("configNotifications").checked =
        body.show_notifications !== false;
    document.getElementById("notificationMessage").value =
        body.notification_message || "";
}

function readConfigForm() {
    const interval = Number(document.getElementById("checkInterval").value);
    if (!Number.isInteger(interval) || interval < 1 || interval > 60) {
        throw new Error("Интервал проверки должен быть от 1 до 60 секунд");
    }
    const parseLines = id => document.getElementById(id).value
        .split(/[\\n,]+/)
        .map(value => value.trim())
        .filter(Boolean);
    const processes = parseLines("blockedProcesses").map(name =>
        name.toLowerCase().endsWith(".exe") ? name : `${name}.exe`
    );
    const websites = parseLines("blockedWebsites").map(site =>
        site.toLowerCase()
            .replace(/^https?:\/\//, "")
            .replace(/^www\./, "")
            .split("/")[0]
    ).filter(Boolean);
    return {
        ...configAdditionalFields,
        agent_name: document.getElementById("agentName").value.trim(),
        blocked_processes: [...new Set(processes)],
        blocked_websites: [...new Set(websites)],
        check_interval: interval,
        auto_start: document.getElementById("configAutoStart").checked,
        enable_process_protection: document.getElementById("configProcessProtection").checked,
        enable_autostart: document.getElementById("configAutostartTask").checked,
        show_notifications: document.getElementById("configNotifications").checked,
        notification_message: document.getElementById("notificationMessage").value,
        theme: document.getElementById("configTheme").value,
    };
}

function renderConfigDropdown() {
    const select = document.getElementById("configSelect");
    select.innerHTML = '<option value="">-- Выберите конфиг --</option>';
    document.getElementById("configCount").textContent = cachedConfigs.length;
    
    for (const cfg of cachedConfigs) {
        const opt = document.createElement("option");
        opt.value = cfg.id;
        opt.textContent = `${cfg.name || "Без названия"} (${cfg.id})`;
        if (cfg.id === selectedConfigId) {
            opt.selected = true;
        }
        select.appendChild(opt);
    }
}

function onConfigDropdownChange(val) {
    if (configEditorDirty && !confirm("Отбросить несохранённые изменения конфига?")) {
        document.getElementById("configSelect").value = selectedConfigId;
        return;
    }
    configEditorDirty = false;
    if (val) {
        loadConfigIntoEditor(val);
    } else {
        newConfig();
    }
}

async function loadConfigs() {
    if (configEditorDirty) {
        return;
    }
    try {
        const r = await fetch("/api/configs");
        const data = await r.json();
        cachedConfigs = data.configs || [];
        renderConfigDropdown();
        
        if (!selectedConfigId && cachedConfigs.length) {
            await loadConfigIntoEditor(cachedConfigs[0].id);
        }
        if (!cachedConfigs.length && !document.getElementById("configName").value.trim()) {
            document.getElementById("configName").value = "";
            fillConfigForm(JSON.parse(defaultConfigBody()));
        }
    } catch (e) {
        toast("Ошибка связи с сервером");
    }
}

async function loadConfigIntoEditor(configId) {
    const r = await fetch(`/api/configs/${configId}`);
    if (!r.ok) {
        toast("Не удалось загрузить конфиг");
        return;
    }
    const cfg = await r.json();
    selectedConfigId = cfg.id;
    document.getElementById("configName").value = cfg.name || "";
    const body = cfg.body || {};
    fillConfigForm(body);
    configEditorDirty = false;
    renderConfigDropdown();
}

function newConfig() {
    if (configEditorDirty && !confirm("Отбросить несохранённые изменения конфига?")) {
        return;
    }
    selectedConfigId = "";
    document.getElementById("configName").value = "";
    document.getElementById("configName").value = "";
    fillConfigForm(JSON.parse(defaultConfigBody()));
    configEditorDirty = false;
    renderConfigDropdown();
}

async function saveConfig() {
    let body;
    try {
        body = readConfigForm();
    } catch (e) {
        toast(e.message);
        return;
    }
    const payload = {
        name: document.getElementById("configName").value.trim() || "Без названия",
        body
    };
    if (selectedConfigId) {
        payload.id = selectedConfigId;
    }
    const r = await fetch("/api/configs", {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify(payload)
    });
    const data = await r.json();
    if (!r.ok) {
        toast(data.error || "Не удалось сохранить конфиг");
        return;
    }
    selectedConfigId = data.id;
    configEditorDirty = false;
    toast("Конфиг сохранён");
    await loadConfigs();
    await loadConfigIntoEditor(selectedConfigId);
}

async function deleteConfig() {
    if (!selectedConfigId) {
        toast("Сначала выберите конфиг");
        return;
    }
    if (!confirm("Удалить выбранный конфиг?")) {
        return;
    }
    try {
        const response = await fetch(`/api/configs/${encodeURIComponent(selectedConfigId)}`, {
            method: "POST"
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Не удалось удалить конфиг");
        selectedConfigId = "";
        configEditorDirty = false;
        newConfig();
        toast("Конфиг удалён");
        await loadConfigs();
    } catch (e) {
        toast(e.message);
    }
}

async function importConfigFile(event) {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    
    const text = await file.text();
    let data;
    try {
        data = JSON.parse(text);
    } catch (e) {
        toast("Файл не является валидным JSON");
        return;
    }
    try {
        if (data && typeof data === "object" && !Array.isArray(data) && data.body && data.name) {
            document.getElementById("configName").value = data.name;
            fillConfigForm(data.body);
        } else {
            document.getElementById("configName").value = file.name.replace(/\.json$/i, "") || "Импортированный конфиг";
            fillConfigForm(data);
        }
    } catch (e) {
        toast(e.message);
        event.target.value = "";
        return;
    }
    selectedConfigId = "";
    configEditorDirty = true;
    renderConfigDropdown();
    toast("JSON загружен в редактор");
    event.target.value = "";
}

async function applyConfigToAllAgents() {
    if (!selectedConfigId) {
        toast("Сначала выберите и сохраните конфиг");
        return;
    }
    try {
        const response = await fetch("/api/agents");
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();
        const agents = data.agents || [];
        for (const agent of agents) {
            const commandResponse = await fetch(
                `/api/agents/${encodeURIComponent(agent.agent_id)}/command`,
                {
                    method: "POST",
                    headers: {"Content-Type":"application/json"},
                    body: JSON.stringify({
                        command: "apply_config",
                        config_id: selectedConfigId
                    })
                }
            );
            if (!commandResponse.ok) {
                throw new Error(
                    `Не удалось отправить конфиг на ${agent.agent_name || agent.agent_id}`
                );
            }
        }
        await loadCommandStatuses();
        toast("Конфиг отправлен на все ПК");
        setTimeout(loadAgents, 1500);
    } catch (e) {
        toast(e.message || "Не удалось назначить конфиг");
    }
}

function downloadJson(filename, payload) {
    const blob = new Blob([JSON.stringify(payload, null, 2)], {type: "application/json;charset=utf-8"});
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
}

async function exportSelectedConfig() {
    if (!selectedConfigId) {
        toast("Сначала выберите конфиг");
        return;
    }
    const r = await fetch(`/api/configs/${selectedConfigId}`);
    if (!r.ok) {
        toast("Не удалось экспортировать конфиг");
        return;
    }
    const cfg = await r.json();
    downloadJson(`${(cfg.name || "config").replace(/[\\/:*?"<>|]+/g, "_")}.json`, cfg);
    toast("Конфиг выгружен в JSON");
}

async function exportAllConfigs() {
    const r = await fetch("/api/configs/export");
    if (!r.ok) {
        toast("Не удалось выгрузить конфиги");
        return;
    }
    const data = await r.json();
    downloadJson("antigamecontroller-configs.json", data);
    toast("Все конфиги выгружены");
}

async function loadAgents() {
  const active = document.activeElement;
  if (
    active
    && active.closest("#agentsTable")
    && (active.matches("input, textarea, select") || active.isContentEditable)
  ) {
    return;
  }
  if (agentsRequestInFlight) return;
  agentsRequestInFlight = true;

  try {
    const r = await fetch("/api/agents");
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const data = await r.json();
    const tb = document.querySelector("#agentsTable tbody");
    const onlyOnline = document.getElementById("onlyOnlineCheck") ? document.getElementById("onlyOnlineCheck").checked : false;
    const agents = data.agents || [];
    cachedAgents = agents;
    cachedGroups = data.groups || [];
    renderGroupFilter();
    renderLockscreenAgentSelector();
    const selectedGroup = document.getElementById("groupFilter").value;
    const searchTerm = document.getElementById("agentSearch").value.trim().toLocaleLowerCase();
    const now = Date.now() / 1000;
    const onlineAgents = agents.filter(a => a.last_seen && now - a.last_seen < 90);
    document.getElementById("summaryTotal").textContent = agents.length;
    document.getElementById("summaryOnline").textContent = onlineAgents.length;
    document.getElementById("summaryProtected").textContent =
      agents.filter(a => a.is_monitoring).length;
    document.getElementById("summaryGroups").textContent = cachedGroups.length;
    const renderKey = JSON.stringify([
      agents,
      data.configs || [],
      cachedGroups,
      onlyOnline,
      selectedGroup,
      searchTerm,
      agents.map(a => Boolean(a.last_seen && now - a.last_seen < 90)),
    ]);
    document.getElementById("agentLoadError").hidden = true;
    if (renderKey === lastAgentsRenderKey) return;
    lastAgentsRenderKey = renderKey;
    tb.innerHTML = "";

    const sortedAgents = agents.sort((a, b) => {
      const aOnline = a.last_seen && (now - a.last_seen < 90);
      const bOnline = b.last_seen && (now - b.last_seen < 90);
      return bOnline - aOnline;
    });

    let renderedCount = 0;

    for (const a of sortedAgents) {
      const isOnline = a.last_seen && (Date.now()/1000 - a.last_seen < 90);
      
      if (onlyOnline && !isOnline) {
        continue;
      }
      if (
        selectedGroup
        && (selectedGroup === "__none__" ? a.group_id : a.group_id !== selectedGroup)
      ) {
        continue;
      }
      const searchable = [
        a.agent_name, a.hostname, a.agent_id, a.ip,
        a.active_process && a.active_process.process_name,
        a.active_browser_tab && a.active_browser_tab.title,
      ].join(" ").toLocaleLowerCase();
      if (searchTerm && !searchable.includes(searchTerm)) continue;
      renderedCount++;

      const tr = document.createElement("tr");
      tr.dataset.agentId = a.agent_id;
      tr.className = isOnline ? "online" : "offline";
      const lastSeen = a.last_seen ? new Date(a.last_seen * 1000).toLocaleTimeString() : "Нет данных";
      
      const cfgOpts = (data.configs || [])
        .map(c => `<option value="${escapeAttr(c.id)}" ${c.id===a.config_id?"selected":""}>${escapeAttr(c.name || "Без названия")}</option>`)
        .join("");
      const groupOpts = cachedGroups
        .map(group => `<option value="${escapeAttr(group.id)}" ${group.id === a.group_id ? "selected" : ""}>${escapeAttr(group.name)}</option>`)
        .join("");
        
      tr.innerHTML = `
        <td data-label="Статус"><span class="status-pill">${isOnline ? "В сети" : "Не в сети"}</span></td>
        <td data-label="Имя ПК">
          <b>${escapeAttr(a.agent_name || "Без имени")}</b>
          <div style="display:flex; gap:4px; margin-top:6px;">
            <input id="agentName_${escapeAttr(a.agent_id)}" type="text" value="${escapeAttr(a.agent_name || "")}" placeholder="Новое имя" style="padding:4px 8px; font-size:12px;">
            <button type="button" class="muted" style="padding:4px 8px;" data-rename-agent>Сохранить</button>
          </div>
        </td>
          <td data-label="Agent ID"><code>${escapeAttr(a.agent_id)}</code></td>
          <td data-label="IP">${escapeAttr(a.ip || "-")}</td>
        <td data-label="Защита">${a.is_monitoring ? '<span class="badge active">ВКЛ</span>' : '<span class="badge">ВЫКЛ</span>'}</td>
        <td data-label="Конфиг">
          <div class="select-wrapper" style="min-width:140px;">
            <select class="agent-config-select" style="padding:6px 10px; font-size:12px;">
              <option value="">По умолчанию</option>${cfgOpts}
            </select>
          </div>
          <label class="group-assignment-label">Группа</label>
          <select class="agent-group-select">
            <option value="">Без группы</option>${groupOpts}
          </select>
        </td>
        <td data-label="Сейчас в фокусе">
          ${a.active_process && a.active_process.process_name
            ? `<div class="focus-app">
                <div class="focus-app-info">
                  <strong>${escapeAttr(a.active_process.process_name)}</strong>
                  <span>PID ${escapeAttr(a.active_process.pid)}</span>
                </div>
                <button type="button" class="muted" data-block-process="${escapeAttr(a.active_process.process_name)}">В список запрета</button>
              </div>`
            : '<span class="agent-meta">Нет данных о приложении в фокусе</span>'}
          ${a.active_browser_tab && a.active_browser_tab.title
            ? `<div class="browser-tab">
                <div class="browser-tab-label">Активная вкладка</div>
                <div>${escapeAttr(a.active_browser_tab.title)}</div>
                <button type="button" class="danger"
                  data-close-tab-title="${escapeAttr(a.active_browser_tab.title)}"
                  data-close-tab-process="${escapeAttr(a.active_browser_tab.process_name || "")}"
                  data-close-tab-pid="${escapeAttr(a.active_browser_tab.pid)}"
                  data-close-tab-window="${escapeAttr(a.active_browser_tab.window_handle)}">Закрыть вкладку</button>
              </div>`
            : ""}
        </td>
        <td data-label="Контакт">${lastSeen}</td>
        <td data-label="Управление" class="actions-cell">
          <div class="table-actions">
            <button data-command="start_protection">▶ Включить</button>
            <button class="danger" data-command="stop_protection">■ Выключить</button>
            <button class="muted" data-command="lockscreen_on">🔒 Блок экрана</button>
            <button class="muted" data-command="lockscreen_off">🔓 Разблокировать</button>
            <button class="danger" data-command="shutdown_pc">⏻ Выключить ПК</button>
          </div>
        </td>`;
      tb.appendChild(tr);
      for (const button of tr.querySelectorAll("[data-command]")) {
        button.addEventListener("click", () => {
          if (
            button.dataset.command === "shutdown_pc"
            && !confirm(`Выключить компьютер «${a.agent_name || a.agent_id}»?`)
          ) return;
          cmd(a.agent_id, button.dataset.command);
        });
      }
      const renameButton = tr.querySelector("[data-rename-agent]");
      if (renameButton) {
        renameButton.addEventListener("click", () => renameAgent(a.agent_id));
      }
      const configSelect = tr.querySelector(".agent-config-select");
      if (configSelect) {
        configSelect.addEventListener("change", () => assignConfig(a.agent_id, configSelect.value));
      }
      for (const button of tr.querySelectorAll("[data-block-process]")) {
        button.addEventListener("click", () => {
          blockProcess(a.agent_id, button.dataset.blockProcess);
        });
      }
      const closeTabButton = tr.querySelector("[data-close-tab-title]");
      if (closeTabButton) {
        closeTabButton.addEventListener("click", () => {
          closeBrowserTab(
            a.agent_id,
            closeTabButton.dataset.closeTabTitle,
            closeTabButton.dataset.closeTabProcess,
            Number(closeTabButton.dataset.closeTabPid),
            Number(closeTabButton.dataset.closeTabWindow),
          );
        });
      }
    }
    document.getElementById("agentCount").textContent = renderedCount;
    document.getElementById("onlineCount").textContent = sortedAgents.filter(
      a => a.last_seen && now - a.last_seen < 90
    ).length;
    const emptyState = document.getElementById("agentsEmpty");
    emptyState.hidden = renderedCount > 0;
    emptyState.textContent = searchTerm
      ? "По вашему запросу компьютеры не найдены."
      : "Нет компьютеров, подходящих под выбранные фильтры.";
    for (const row of tb.querySelectorAll("tr")) {
      const groupSelect = row.querySelector(".agent-group-select");
      if (groupSelect) {
        groupSelect.addEventListener("change", () => {
          groupSelect.blur();
          assignAgentGroup(row.dataset.agentId, groupSelect.value);
        });
      }
    }
  } catch (e) {
    console.error(e);
    const error = document.getElementById("agentLoadError");
    error.textContent = "Не удалось обновить список компьютеров. Проверьте соединение и попробуйте обновить страницу.";
    error.hidden = false;
  } finally {
    agentsRequestInFlight = false;
  }
}

  function renderGroupFilter() {
    const select = document.getElementById("groupFilter");
    const selected = select.value;
    const ungroupedCount = cachedAgents.filter(agent => !agent.group_id).length;
    select.innerHTML = `<option value="">Все группы (${cachedAgents.length})</option><option value="__none__">Без группы (${ungroupedCount})</option>`;
    for (const group of cachedGroups) {
      const option = document.createElement("option");
      option.value = group.id;
      const count = cachedAgents.filter(agent => agent.group_id === group.id).length;
      option.textContent = `${group.name} (${count})`;
      select.appendChild(option);
    }
    select.value = [...select.options].some(option => option.value === selected)
      ? selected
      : "";
  }

  function renderLockscreenAgentSelector() {
    const select = document.getElementById("lockscreenAgentSelect");
    const previousId = selectedLockscreenAgentId;
    select.innerHTML = "";
    if (!cachedAgents.length) {
      select.add(new Option("Нет компьютеров", ""));
      select.disabled = true;
      selectedLockscreenAgentId = "";
      if (previousId) loadLockscreenSettings("");
      return;
    }

    select.disabled = false;
    for (const agent of cachedAgents) {
      const option = new Option(
        `${agent.agent_name || agent.hostname || "Без имени"} (${agent.ip || agent.agent_id})`,
        agent.agent_id
      );
      select.add(option);
    }
    selectedLockscreenAgentId = cachedAgents.some(
      agent => agent.agent_id === previousId
    ) ? previousId : cachedAgents[0].agent_id;
    select.value = selectedLockscreenAgentId;
    if (selectedLockscreenAgentId !== previousId) {
      loadLockscreenSettings(selectedLockscreenAgentId);
    }
  }

  async function onLockscreenAgentChange(agentId) {
    if (
      lockscreenEditorDirty
      && !confirm("Отбросить несохранённые настройки экрана блокировки?")
    ) {
      document.getElementById("lockscreenAgentSelect").value =
        selectedLockscreenAgentId;
      return;
    }
    selectedLockscreenAgentId = agentId;
    await loadLockscreenSettings(agentId);
  }

  async function loadLockscreenSettings(agentId) {
    const textInput = document.getElementById("lockscreenText");
    const imageInput = document.getElementById("lockscreenImageUrl");
    const status = document.getElementById("lockscreenSettingsStatus");
    if (!agentId) {
      textInput.value = "";
      imageInput.value = "";
      document.getElementById("lockscreenTheme").value = "";
      updateLockscreenPreview();
      status.textContent = "Сначала подключите компьютер.";
      lockscreenEditorDirty = false;
      return;
    }

    status.textContent = "Загрузка сохранённых настроек…";
    try {
      const response = await fetch(
        `/api/agents/${encodeURIComponent(agentId)}/lockscreen`
      );
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
      if (agentId !== selectedLockscreenAgentId) return;
      textInput.value = data.text || LOCKSCREEN_THEMES.focus;
      imageInput.value = data.image_url || "";
      const matchingTheme = Object.entries(LOCKSCREEN_THEMES).find(
        ([, text]) => text === textInput.value
      );
      document.getElementById("lockscreenTheme").value =
        matchingTheme ? matchingTheme[0] : "";
      lockscreenEditorDirty = false;
      status.textContent = "Настройки загружены.";
      updateLockscreenPreview();
    } catch (e) {
      status.textContent = "Не удалось загрузить настройки.";
      toast(e.message || "Не удалось загрузить настройки экрана блокировки");
    }
  }

  function onLockscreenTextInput() {
    lockscreenEditorDirty = true;
    const text = document.getElementById("lockscreenText").value;
    const matchingTheme = Object.entries(LOCKSCREEN_THEMES).find(
      ([, themeText]) => themeText === text
    );
    document.getElementById("lockscreenTheme").value =
      matchingTheme ? matchingTheme[0] : "";
    updateLockscreenPreview();
  }

  function onLockscreenImageUrlInput() {
    lockscreenEditorDirty = true;
  }

  function applyLockscreenTheme(theme) {
    if (theme && LOCKSCREEN_THEMES[theme]) {
      document.getElementById("lockscreenText").value =
        LOCKSCREEN_THEMES[theme];
    }
    lockscreenEditorDirty = true;
    updateLockscreenPreview();
  }

  function updateLockscreenPreview() {
    document.getElementById("lockscreenPreviewText").textContent =
      document.getElementById("lockscreenText").value;
  }

  async function saveLockscreenSettings() {
    const agentId = selectedLockscreenAgentId;
    if (!agentId) {
      toast("Сначала выберите компьютер");
      return;
    }
    const text = document.getElementById("lockscreenText").value.trim();
    const imageUrl = document.getElementById("lockscreenImageUrl").value.trim();
    if (!text || text.length > 500) {
      toast("Введите текст длиной от 1 до 500 символов");
      return;
    }
    if (imageUrl) {
      try {
        const parsedUrl = new URL(imageUrl);
        if (
          parsedUrl.protocol !== "https:"
          || parsedUrl.username
          || parsedUrl.password
          || (parsedUrl.port && parsedUrl.port !== "443")
          || parsedUrl.hash
        ) {
          throw new Error("Укажите HTTPS-ссылку на картинку без логина и пароля");
        }
      } catch (e) {
        toast(e.message || "Некорректная ссылка на картинку");
        return;
      }
    }

    try {
      const response = await fetch(
        `/api/agents/${encodeURIComponent(agentId)}/lockscreen`,
        {
          method: "POST",
          headers: {"Content-Type":"application/json"},
          body: JSON.stringify({text, image_url:imageUrl})
        }
      );
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
      lockscreenEditorDirty = false;
      document.getElementById("lockscreenSettingsStatus").textContent =
        "Сохранено на сервере; команда отправлена выбранному ПК.";
      toast("Настройки экрана сохранены и отправлены на ПК");
      await loadCommandStatuses();
    } catch (e) {
      toast(e.message || "Не удалось сохранить настройки экрана блокировки");
    }
  }

  async function createGroup() {
    const input = document.getElementById("newGroupName");
    const name = input.value.trim();
    if (!name) {
      toast("Введите название группы");
      return;
    }
    try {
      const response = await fetch("/api/groups", {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({name})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Не удалось создать группу");
      input.value = "";
      await loadAgents();
      document.getElementById("groupFilter").value = data.id;
      await loadAgents();
      toast("Группа создана");
    } catch (e) {
      toast(e.message);
    }
  }

  async function deleteSelectedGroup() {
    const groupId = document.getElementById("groupFilter").value;
    const group = cachedGroups.find(item => item.id === groupId);
    if (!group) {
      toast("Выберите группу для удаления");
      return;
    }
    if (!confirm(`Удалить группу «${group.name}»? Компьютеры останутся без группы.`)) return;
    try {
      const response = await fetch(`/api/groups/${encodeURIComponent(groupId)}`, {method: "POST"});
      if (!response.ok) throw new Error("Не удалось удалить группу");
      document.getElementById("groupFilter").value = "";
      await loadAgents();
      toast("Группа удалена");
    } catch (e) {
      toast(e.message);
    }
  }

  async function assignAgentGroup(agentId, groupId) {
    try {
      const response = await fetch(`/api/agents/${encodeURIComponent(agentId)}/group`, {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({group_id:groupId})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Не удалось изменить группу");
      lastAgentsRenderKey = "";
      await loadAgents();
      toast("Группа компьютера обновлена");
    } catch (e) {
      toast(e.message);
    }
  }

  const COMMAND_LABELS = {
    start_protection: "Запустить защиту",
    stop_protection: "Остановить защиту",
    lockscreen_on: "Заблокировать экран",
    lockscreen_off: "Разблокировать экран",
    shutdown_pc: "Выключить компьютер",
    apply_config: "Применить конфигурацию",
    block_process: "Добавить процесс в запрет",
    close_browser_tab: "Закрыть вкладку",
    set_lockscreen_content: "Обновить экран блокировки",
    rename_agent: "Переименовать компьютер",
  };

  const COMMAND_STATUS_LABELS = {
    queued: "В очереди",
    received: "Получена",
    completed: "Выполнена",
    failed: "Ошибка",
  };

  async function loadCommandStatuses() {
    if (commandStatusRequestInFlight) return;
    commandStatusRequestInFlight = true;
    try {
      const response = await fetch("/api/commands");
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      const commands = data.commands || [];
      document.getElementById("commandStatuses").innerHTML = commands.length
        ? `<div class="responsive-data-table">
            ${commands.map(item => `<article class="data-row">
              <strong>${escapeAttr(item.agent_name)}</strong>
              <span>${escapeAttr(COMMAND_LABELS[item.command] || item.command)}</span>
              <span class="command-status status-${escapeAttr(item.status)}">${escapeAttr(COMMAND_STATUS_LABELS[item.status] || item.status)}</span>
              <time>${escapeAttr(new Date(item.updated_at * 1000).toLocaleString())}</time>
              ${item.result ? `<small>${escapeAttr(item.result)}</small>` : ""}
            </article>`).join("")}
          </div>`
        : '<div class="empty-state">Команд пока нет.</div>';
    } catch (e) {
      console.error(e);
      document.getElementById("commandStatuses").textContent =
        "Не удалось загрузить статусы команд.";
    } finally {
      commandStatusRequestInFlight = false;
    }
  }

  async function loadEvents() {
    if (eventsRequestInFlight) return;
    eventsRequestInFlight = true;
    const hours = Number(document.getElementById("eventPeriod").value);
    try {
      const response = await fetch(`/api/events?hours=${hours}&limit=100`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      document.getElementById("eventRetention").value = String(data.retention_days);
      document.getElementById("eventSummary").textContent =
        `${data.total} ${russianCountForm(data.total, ["событие", "события", "событий"])} · `
        + `${data.counts.error} ${russianCountForm(data.counts.error, ["ошибка", "ошибки", "ошибок"])} · `
        + `${data.counts.warning} ${russianCountForm(data.counts.warning, ["предупреждение", "предупреждения", "предупреждений"])}`;
      const events = data.events || [];
      document.getElementById("eventList").innerHTML = events.length
        ? `<div class="responsive-data-table">
            ${events.map(event => `<article class="data-row event-${escapeAttr(event.severity)}">
              <span class="event-severity">${escapeAttr(event.severity.toUpperCase())}</span>
              <strong>${escapeAttr(event.agent_name || event.agent_id || "Система")}</strong>
              <span>${escapeAttr(event.message)}</span>
              <time>${escapeAttr(new Date(event.created_at * 1000).toLocaleString())}</time>
            </article>`).join("")}
          </div>`
        : '<div class="empty-state">За выбранный период событий нет.</div>';
    } catch (e) {
      console.error(e);
      document.getElementById("eventList").textContent =
        "Не удалось загрузить события.";
    } finally {
      eventsRequestInFlight = false;
    }
  }

  async function saveEventRetention(days) {
    try {
      const response = await fetch("/api/events/retention", {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({days:Number(days)})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Не удалось изменить срок хранения");
      toast(`События хранятся ${data.retention_days} дней`);
      await loadEvents();
    } catch (e) {
      toast(e.message);
    }
  }

  async function runGroupCommand(command) {
    const groupId = document.getElementById("groupFilter").value;
    if (!groupId || groupId === "__none__") {
      toast("Сначала выберите группу");
      return;
    }
    try {
      const agentsResponse = await fetch("/api/agents");
      if (!agentsResponse.ok) throw new Error(`HTTP ${agentsResponse.status}`);
      const agents = (await agentsResponse.json()).agents || [];
      const members = agents.filter(agent => agent.group_id === groupId);
      if (!members.length) {
        toast("В группе нет компьютеров");
        return;
      }
      if (
        command === "stop_protection"
        && !confirm(`Остановить защиту на ${members.length} компьютерах группы?`)
      ) return;
      for (const agent of members) {
        const response = await fetch(`/api/agents/${encodeURIComponent(agent.agent_id)}/command`, {
          method: "POST",
          headers: {"Content-Type":"application/json"},
          body: JSON.stringify({command})
        });
        if (!response.ok) throw new Error(`Не удалось отправить команду на ${agent.agent_name || agent.agent_id}`);
      }
      toast(`Команда отправлена на ${members.length} ПК`);
      loadCommandStatuses();
    } catch (e) {
      toast(e.message);
    }
  }

  async function applyConfigToGroup() {
    const groupId = document.getElementById("groupFilter").value;
    if (!groupId || groupId === "__none__") {
      toast("Сначала выберите группу");
      return;
    }
    if (!selectedConfigId) {
      toast("Сначала выберите и сохраните конфиг");
      return;
    }
    try {
      const agentsResponse = await fetch("/api/agents");
      if (!agentsResponse.ok) throw new Error(`HTTP ${agentsResponse.status}`);
      const agents = (await agentsResponse.json()).agents || [];
      const members = agents.filter(agent => agent.group_id === groupId);
      if (!members.length) {
        toast("В группе нет компьютеров");
        return;
      }
      for (const agent of members) {
        const response = await fetch(`/api/agents/${encodeURIComponent(agent.agent_id)}/command`, {
          method: "POST",
          headers: {"Content-Type":"application/json"},
          body: JSON.stringify({command:"apply_config", config_id:selectedConfigId})
        });
        if (!response.ok) {
          throw new Error(`Не удалось назначить конфиг на ${agent.agent_name || agent.agent_id}`);
        }
      }
      toast(`Конфиг назначен ${members.length} ПК`);
      loadCommandStatuses();
    } catch (e) {
      toast(e.message);
    }
  }

async function blockProcess(agentId, processName) {
  try {
    const r = await fetch(`/api/agents/${agentId}/command`, {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({command:"block_process", process_name:processName})
    });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    toast(`Блокировка отправлена: ${processName}`);
    setTimeout(loadAgents, 1500);
  } catch (e) {
    console.error(e);
    toast("Не удалось отправить команду блокировки");
  }
}

async function closeBrowserTab(agentId, title, processName, pid, windowHandle) {
  try {
    const r = await fetch(`/api/agents/${agentId}/command`, {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({
        command:"close_browser_tab",
        title,
        process_name:processName,
        pid,
        window_handle:windowHandle
      })
    });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    toast("Команда закрытия вкладки отправлена");
  } catch (e) {
    console.error(e);
    toast("Не удалось отправить команду закрытия вкладки");
  }
}

async function cleanupOfflineAgents() {
  if (!confirm("Удалить компьютеры, которые не отвечали более 90 секунд?")) {
    return;
  }
  try {
  const response = await fetch("/api/agents/cleanup-offline", {method: "POST"});
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
  toast(`Удалено offline: ${data.removed || 0}`);
  await loadAgents();
  } catch (e) {
  toast(e.message || "Не удалось очистить список offline-компьютеров");
  }
}

async function cmd(agentId, command) {
  try {
  const response = await fetch(
    `/api/agents/${encodeURIComponent(agentId)}/command`,
    {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify({command})
    }
  );
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
  toast("Команда отправлена: " + command);
  await loadCommandStatuses();
  setTimeout(loadAgents, 1500);
  } catch (e) {
  toast(e.message || "Не удалось отправить команду");
  }
}

async function assignConfig(agentId, configId) {
  try {
  const response = await fetch(
    `/api/agents/${encodeURIComponent(agentId)}/command`,
    {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify({command:"apply_config", config_id:configId})
    }
  );
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
  toast("Команда назначения конфига отправлена");
  await loadCommandStatuses();
  } catch (e) {
  toast(e.message || "Не удалось назначить конфиг");
  }
}

async function renameAgent(agentId) {
    const input = document.getElementById(`agentName_${agentId}`);
    const agentName = (input && input.value || "").trim();
    if (!agentName) {
        toast("Введите имя компьютера");
        return;
    }
    try {
        const response = await fetch(
            `/api/agents/${encodeURIComponent(agentId)}/command`,
            {
                method: "POST",
                headers: {"Content-Type":"application/json"},
                body: JSON.stringify({command:"rename_agent", agent_name:agentName})
            }
        );
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
        toast("Команда переименования отправлена");
        if (input) input.blur();
        await loadCommandStatuses();
        setTimeout(loadAgents, 1500);
    } catch (e) {
        toast(e.message || "Не удалось переименовать компьютер");
    }
}

function toast(msg) {
  const t = document.getElementById("toast");
  t.textContent = msg; 
  t.style.display = "block";
  setTimeout(() => t.style.display = "none", 2500);
}

// Initialization
initOnlineFilter();
newConfig();
loadConfigs();
loadAgents();
for (const control of document.querySelectorAll(
  "#configPanel .editor-grid input:not([type=file]), #configPanel .editor-grid textarea, #configPanel .editor-grid select"
)) {
  control.addEventListener("input", markConfigEditorDirty);
  control.addEventListener("change", markConfigEditorDirty);
}
loadCommandStatuses();
loadEvents();
document.addEventListener("keydown", event => {
  const target = event.target;
  const typing = target instanceof HTMLElement
    && (target.matches("input, textarea, select") || target.isContentEditable);
  if (event.key === "/" && !typing) {
    event.preventDefault();
    document.getElementById("agentSearch").focus();
  } else if (
    event.key === "Escape"
    && target === document.getElementById("agentSearch")
    && target.value
  ) {
    clearAgentSearch();
  }
});
window.addEventListener("beforeunload", event => {
  if (configEditorDirty) {
    event.preventDefault();
    event.returnValue = "";
  }
});
setInterval(loadConfigs, 15000);
setInterval(loadAgents, 5000);
setInterval(loadCommandStatuses, 5000);
setInterval(loadEvents, 15000);
</script>
</body>
</html>'''