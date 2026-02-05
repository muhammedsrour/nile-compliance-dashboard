# Copilot Instructions for Nile Finance GRC Dashboard

## Project Overview

This is a single-file **Executive Compliance Dashboard** (`grc.html`) for Nile Finance Services—a FinTech company. It's designed to visualize:
- ISO 27001:2022 & PCI DSS v4.0 compliance status
- Risk assessment with likelihood/impact heatmap
- Asset inventory and governance structure
- Gap analysis against mandatory controls

**Tech Stack**: Vanilla HTML/CSS/JS + Tailwind CSS + Chart.js (no frameworks, no build step)

---

## Architecture & Data Flow

### Single-File SPA Pattern
- **No external API calls** — all data is embedded in the `appData` object
- **View-based routing** — `currentState.view` determines which section renders (overview, governance, risk, gap)
- **DOM regeneration** — `loadView()` clears `#content-area` and rebuilds sections dynamically

### Key Data Structure (`appData`)
- `overview`: Client profile, services, regulatory drivers, deliverables
- `governance`: Organizational roles & stakeholders
- `assets`: List of systems with criticality (Critical/Medium) and PCI scope
- `risks`: Threat register (Cardholder data breach, payment gateway compromise, etc.)
- `gaps`: Control assessment findings with status (Implemented/Partial/Incomplete/Limited)

### Interaction Points
1. **Risk Heatmap** (`filterRisk()`) — 3×3 grid, clicking cells filters the risk detail panel
2. **Gap Chart** (`filterGaps()`) — Bar chart is clickable to filter the gap list below
3. **Navigation** — 4 tabs (Overview, Governance, Risk, Gap) trigger view reload

---

## Critical Development Patterns

### Adding New Data
1. Add records to the appropriate `appData` section (e.g., `appData.gaps`)
2. Ensure fields match the structure expected by the renderer (field names are critical—see examples below)
3. No database layer—all content changes are hardcoded in JavaScript object

### Rendering Sections
- Each view has a dedicated render function: `renderOverview()`, `renderGovernance()`, `renderRisk()`, `renderGap()`
- All use vanilla DOM manipulation: `document.createElement()`, `.innerHTML +=`, `.appendChild()`
- Helper function `createCard()` wraps content in a styled card container

**Example pattern (Gap rendering)**:
```javascript
// Gap object structure: { area, status, impact, detail }
// Status colors mapped in getStatusTextColor(): Implemented (green), Partial (yellow), Incomplete (red)
filtered.forEach(g => {
    const item = document.createElement('div');
    item.innerHTML = `<h4>${g.area}</h4><p>${g.detail}</p>`;
    list.appendChild(item);
});
```

### Chart.js Integration
- **Doughnut chart** (Asset Classification) — shows Critical vs Medium ratio
- **Bar charts** (Overview Threats, Gap Status) — horizontal/vertical, often clickable for filtering
- All charts are inside `.chart-container` (fixed 300-400px height, responsive max-width)
- Chart instances are created inline without global references (can't update without re-rendering)

**Limitation**: Charts cannot be updated post-initialization without full DOM refresh. If adding chart state changes, consider storing chart instances in `currentState`.

---

## Style & Branding Conventions

### Color Palette (Tailwind Classes)
- **Primary**: `bg-blue-600` / `text-blue-600` (royal blue, button states)
- **Success**: `bg-green-{100|500}` (implemented controls, positive states)
- **Warning**: `bg-yellow-{100|500}` (partial implementation, medium risk)
- **Critical**: `bg-red-{100|500}` (incomplete, extreme risk)
- **Neutral**: `bg-slate-{50|100|200|800}` (backgrounds, text, panels)

### Layout Conventions
- **Cards**: `bg-white p-6 rounded-xl shadow-sm border border-slate-200`
- **Sections**: `grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6` (responsive 3-col on desktop, 1-col mobile)
- **Lists**: `.space-y-3` for vertical stacking (consistent gap)
- **Header/Footer**: Fixed height with padding (`h-16`, `py-8`)
- **Chart containers**: Always `.chart-container` class for consistent sizing

---

## Common Workflows & Quick Edits

### To Add a New Risk Entry
1. Add object to `appData.risks` with fields: `title`, `like` (likelihood), `impact`, `rating`, `desc`
2. Ensure `like` and `impact` match risk heatmap coordinates: 'Low'/'Medium'/'High' for both
3. Update `filterRisk()` logic if introducing new rating tier beyond Extreme/High/Medium/Low

### To Add a New Gap Finding
1. Add object to `appData.gaps`: `area`, `status` (Implemented/Partial/Incomplete/Limited), `impact` (e.g., "PCI Req 3"), `detail`
2. Status colors are auto-mapped in `getStatusTextColor()`
3. Chart counts auto-calculate from `appData.gaps`

### To Modify Governance Section
- Edit `appData.governance.roles` (title, resp) or `appData.governance.stakeholders` (name, req, type)
- Type field determines badge color: 'External' = amber, 'Internal' = purple

### To Change Chart Data
- For **overview threats**: Modify `new Chart()` call in `renderOverview()` — hardcoded labels/data
- For **asset classification**: Auto-calculated from `appData.assets` (Critical/Medium count)
- For **gap status**: Auto-calculated from `appData.gaps` (status frequency)

---

## No-Go Zones & Constraints

1. **No external APIs** — this is a standalone offline dashboard
2. **No SVG or Mermaid graphics** — confirmed in file header (grid-based heatmap only)
3. **No charting library updates** — Chart.js v3+ (via CDN), no version upgrades without testing responsiveness
4. **No state persistence** — no localStorage, no backend calls; refresh = reset state
5. **Single-file format** — no CSS/JS splitting; all embedded for simplicity

---

## Testing & Validation Checklist

When modifying content:
- [ ] Verify all data objects have required fields (missing = rendering errors)
- [ ] Check responsive layout on mobile (grid breakpoints: 1-col mobile, 2-col tablet, 3-col desktop)
- [ ] Test risk heatmap clicks filter details correctly
- [ ] Confirm chart tooltip/legend displays cleanly
- [ ] Verify color badges display correct status (no typo in status field)
- [ ] Open in browser (no build required) and check console for errors

---

## File Structure Summary

```
e:/Projects.prog/Grc/
├── grc.html (734 lines)
│   ├── <head> — Tailwind CDN, Chart.js CDN, Inter font
│   ├── <body>
│   │   ├── Header (logo, client name, standards badges)
│   │   ├── Navigation (4 view tabs)
│   │   ├── Main content area (#content-area — dynamically populated)
│   │   └── Footer (confidential notice)
│   └── <script> (entire JS app, ~500 lines)
│       ├── appData (content store)
│       ├── currentState (view tracking)
│       ├── View renderers (renderOverview, renderGovernance, renderRisk, renderGap)
│       └── Helper functions (createCard, filterRisk, filterGaps, etc.)
```

---

## Known Limitations & Future Considerations

- **Chart updating**: Currently requires full re-render; consider storing chart instances if real-time updates needed
- **Offline-only**: No export/report generation; would require new renderer
- **No form inputs**: All content is read-only visualization
- **Mobile responsiveness**: Tested at common breakpoints but not systematically; test before major layout changes
