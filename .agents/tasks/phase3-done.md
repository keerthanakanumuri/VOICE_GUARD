# Phase 3 — Frontend Build

## Summary

Built the complete React frontend using Vite 5, Tailwind CSS 3, React Router 6, Recharts 2, and Axios.

## Key Decision: Dependency Downgrade

The scaffolded project used Vite 8 / `@vitejs/plugin-react` 6 / Tailwind 4, all of which require Node >= 20.19.0. The workspace runs Node 20.18.3. These packages were pinned to compatible versions:

| Package | Scaffolded | Pinned |
|---|---|---|
| vite | ^8.4.0 | ^5.4.11 |
| @vitejs/plugin-react | ^6.3.0 | ^4.3.4 |
| tailwindcss | ^4.3.5 | ^3.4.17 |
| react / react-dom | ^19.3.1 | ^18.3.1 |
| react-router-dom | ^7.18.7 | ^6.28.0 |
| recharts | ^3.11.3 | ^2.13.3 |

## Files Written

| File | Description |
|---|---|
| `frontend/package.json` | Pinned compatible deps, removed oxlint |
| `frontend/vite.config.js` | Vite config with `/api` proxy to backend port 8000 |
| `frontend/tailwind.config.js` | Content paths for all JSX/TSX files |
| `frontend/src/index.css` | Tailwind directives only |
| `frontend/src/main.jsx` | React root entry point |
| `frontend/src/App.jsx` | BrowserRouter + nested routes under Layout |
| `frontend/src/api/client.js` | Axios instance with error normalisation |
| `frontend/src/api/voiceguard.js` | API calls: analyzeCall, getAuditRecords, getAuditRecord, getMetrics |
| `frontend/src/components/RiskBadge.jsx` | Colour-coded risk level pill |
| `frontend/src/components/ComplianceBadge.jsx` | Compliant / Non-Compliant pill |
| `frontend/src/components/ViolationCard.jsx` | Per-violation display card |
| `frontend/src/components/Layout.jsx` | Sidebar nav + Outlet |
| `frontend/src/pages/Dashboard.jsx` | Stat cards, pie chart, recent calls table |
| `frontend/src/pages/Analyze.jsx` | Transcript submission form + inline results |
| `frontend/src/pages/AuditHistory.jsx` | Paginated audit records table |
| `frontend/src/pages/CallDetails.jsx` | Full record view for a single call ID |
| `frontend/src/pages/Policies.jsx` | Static table of all 10 policy rules |

## Build Output

```
vite v5.4.21 building for production...
✓ 699 modules transformed.
dist/index.html                   0.46 kB │ gzip:   0.29 kB
dist/assets/index-v6kgNJuv.css   13.95 kB │ gzip:   3.33 kB
dist/assets/index-U5Mui2ei.js   617.88 kB │ gzip: 183.35 kB
✓ built in 11.04s
```

One non-blocking warning: the JS chunk exceeds 500 kB (recharts + lodash are large). This is a build warning, not an error; code-splitting was not in scope.

## Commit

`898499c` — feat: add React frontend with Vite, Tailwind CSS, and all pages/components
