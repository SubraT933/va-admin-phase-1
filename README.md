# Personal AI Agent

**On-Device CEO Automation Platform**

> Replaces the Personal Assistant · Runs 100% Locally · Learns the CEO

---

## Overview

A fully local desktop product that automates the complete workflow of a CEO, replacing the need for a Personal Assistant. The agent handles five complete workflows — **Briefing**, **Mails**, **Calendar**, **Task Tracking**, and **Confidential Work** — executing them through a combination of direct API calls and Playwright browser automation.

**Zero data ever leaves the CEO's machine.**

## Architecture

| Layer | Technology |
|---|---|
| Desktop Shell | Tauri 2.0 (Rust) |
| Frontend UI | React 19 + Vite |
| Workflow Engine | Python + LangChain |
| AI Runtime | Ollama (phi3 / llama3) |
| Browser Automation | Playwright (Python) |
| Vector Memory | ChromaDB (local) |
| Structured Storage | SQLite |
| Encryption | AES-256-GCM |

## Project Structure

```
src/
├── desktop_shell/       → Frontend Engineer (Tauri + React)
├── workflow_engine/     → Backend Engineers (5 workflow modules)
├── action_layer/        → Automation Engineer (API + Playwright + Desktop)
├── ai_engine/           → ML/AI Engineer (Ollama + prompts)
├── learning/            → ML/AI Engineer (behavior + adaptation)
├── memory/              → Backend Engineers (ChromaDB + SQLite)
├── security/            → Security Engineer (vault + MFA + audit)
├── reliability/         → DevOps Engineer (watchdog + health)
└── connectors/          → Backend Engineers (Gmail, Calendar, CRM)
```

## Engineer Ownership

| Role | Directories | SDLC Phases |
|---|---|---|
| Product Manager | `docs/` | 1-2, 10 |
| Backend Engineers (×2) | `workflow_engine/`, `connectors/`, `memory/` | 3-7 |
| Frontend Engineer | `desktop_shell/` | 3, 9-10 |
| ML/AI Engineer | `ai_engine/`, `learning/` | 3, 6-7 |
| Automation Engineer | `action_layer/` | 5, 7, 9 |
| Security Engineer | `security/`, `workflow_engine/confidential/` | 4E, 7-8 |
| QA Engineer | `tests/` | 7-9 |
| DevOps Engineer | `installer/`, `reliability/`, `.github/` | 3, 9-10 |

## Getting Started

```bash
# 1. Install Python dependencies
pip install -e .

# 2. Install frontend dependencies
cd src/desktop_shell
npm install

# 3. Run the frontend dev server
npm run tauri dev

# 4. Run backend tests
pytest tests/
```

## Hardware Requirements

| Spec | Minimum | Recommended |
|---|---|---|
| RAM | 16 GB | 32 GB+ |
| CPU | Intel i7 Gen 10+ / Ryzen 7 | Apple M-series / Intel i9 |
| Storage | 15 GB free | 30 GB free |
| OS | Windows 10 64-bit / macOS 12 | Windows 11 / macOS 14 |
