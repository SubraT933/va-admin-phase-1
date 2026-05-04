# Architecture Decision Record (ADR)

## Personal AI Agent — Architecture Decisions

### ADR-001: 100% Local Deployment
**Status:** FINAL — No hybrid mode  
**Decision:** All processing, storage, and learning runs on the CEO's machine exclusively.  
**Rationale:** C-suite executives will not accept communications, schedules, or confidential documents passing through external servers.  
**Consequences:** Requires high-end hardware. Model selection must account for RAM constraints.

### ADR-002: Tauri 2.0 over Electron
**Status:** FINAL  
**Decision:** Use Tauri 2.0 (Rust + OS webview) instead of Electron for the desktop shell.  
**Rationale:** Ollama + LLM model consumes 4-8GB RAM. Electron adds ~200-400MB overhead, Tauri adds ~30MB. On a machine running LLM inference alongside normal CEO work, this matters significantly.  
**Consequences:** Requires Rust toolchain for builds. Smaller installer (~5MB vs ~150MB shell). IPC via Tauri commands instead of Electron IPC.

### ADR-003: React 19 + Vite for Frontend
**Status:** FINAL  
**Decision:** Use React 19 with Vite bundler for the UI layer inside Tauri.  
**Rationale:** Complex multi-page UI (dashboard, 5 workflow views, settings, learning dashboard, onboarding wizard). React has the largest ecosystem and easiest hiring pipeline.

### ADR-004: Ollama with Model Tier Selection
**Status:** FINAL  
**Decision:** Auto-detect hardware and select model tier:
- <16GB RAM → phi3:mini (3.8B)
- 16GB+ RAM → llama3.2:3b  
- 32GB+ with GPU → llama3.1:8b (future)  
**Rationale:** Balances quality and performance across the target hardware range.

### ADR-005: Action Execution Layer — API First
**Status:** FINAL  
**Decision:** Always prefer REST API over Playwright browser automation. Playwright is the fallback.  
**Rationale:** APIs are faster, more reliable, and immune to UI changes. Playwright is used only when no API exists.  
**Fallback chain:** API → Playwright → Desktop Automation → Notify CEO manually.

### ADR-006: AES-256-GCM for All Data at Rest
**Status:** FINAL  
**Decision:** All locally stored data (emails, calendar, tasks, vault, tokens, audit log, profile) is encrypted with AES-256-GCM.  
**Rationale:** Even local data must be protected against physical device theft.

### ADR-007: Async-First Python Backend
**Status:** FINAL  
**Decision:** All Python backend code uses async/await with asyncio.  
**Rationale:** Multiple concurrent workflows, API calls, and Playwright sessions. Async prevents blocking during I/O-heavy operations.

### ADR-008: ChromaDB for Vector Memory
**Status:** FINAL  
**Decision:** Use ChromaDB (local persistence) for semantic embeddings of CEO preferences and behavior patterns.  
**Rationale:** Enables contextual retrieval ("who does CEO always approve?") without cloud vector DB. Runs entirely on device.

### ADR-009: Hash-Chained Immutable Audit Log
**Status:** FINAL  
**Decision:** Audit trail entries are SHA-256 hash-chained. Each entry's hash includes the previous entry's hash.  
**Rationale:** Prevents tampering. Any modification to a past entry breaks the chain and is detectable via `verify_integrity()`.
