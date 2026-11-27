# Enterprise Software Development & Distributed Systems Blueprint

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/rafaelmatsuyama/FIAP-AOJ-EngineeringSoftwareDevelopment)
[![FIAP MBA](https://img.shields.io/badge/FIAP-MBA%20Engenharia%20de%20Software-ED145B?logo=fiap&logoColor=white)](https://www.fiap.com.br/mba/mba-em-engenharia-de-software/)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white)
![pytest-bdd](https://img.shields.io/badge/BDD-pytest--bdd%20%7C%20Gherkin-0A9EDC?logo=pytest&logoColor=white)
![Tenacity](https://img.shields.io/badge/Resilience-Tenacity%20Backoff-4B8BBE)
![SlowAPI](https://img.shields.io/badge/Edge%20Protection-SlowAPI%20429-8A2BE2)
![Code License](https://img.shields.io/badge/Code-Apache%202.0-green.svg)
![Content License](https://img.shields.io/badge/Content-CC%20BY--NC--SA%204.0-orange.svg)

> **Official reference architecture and interactive hands-on lab suite developed for the [MBA em Engenharia de Software (AOJ)](https://www.fiap.com.br/mba/mba-em-engenharia-de-software/) at FIAP.**  
> *Covering SOLID & GRASP Domain Modeling, Executable BDD Specifications, Timeout Budgets & Exponential Backoff, SAGA Compensating Transactions, API Gateway/BFF Aggregation, Rate Limiting, and Browser Micro Frontends.*

---

![Enterprise Software Development & Distributed Systems Reference Architecture](assets/architecture.jpg)

---

## 🎯 Executive Overview & The Paradigm Shift

Modern distributed engineering faces the **Monolithic Spaghetti & Distributed Cascade Failure Paradox**: legacy services concentrate pricing, persistence, and notifications inside rigid *God Classes* and anemic domain models that break on every business rule change. Once split into microservices, naive synchronous calls without timeout budgets, compensating transactions, or edge protection turn minor downstream latency spikes into system-wide cascading outages.

This repository delivers an end-to-end, production-inspired **Reference Architecture** taking engineers step by step from clean object-oriented domain design to resilient distributed orchestration and decoupled edge/UI composition.

### The Four Architectural Pillars:

1. **Clean OOP & Contract Design (Labs 01–03):** Dismantling *God Classes* and *Anemic Domain Models* using **SOLID** (`Strategy Pattern`, Dependency Injection), **GRASP** (*Information Expert*, *Creator*), and **BDD Executable Specifications** (`Gherkin` + `pytest-bdd`).
2. **Resilient Microservices & SAGA Compensation (Labs 04–05):** Enforcing strict **Timeout Budgets**, **Exponential Backoff Retries**, and **Safe Fallbacks** (`tenacity`) alongside orchestrated **SAGA Compensating Transactions** to preserve eventual consistency under partial failures.
3. **Edge API Gateway & BFF Protection (Lab 06):** Consolidating chatty mobile round-trips into parallel async **BFF** fan-out (`httpx` + `asyncio.gather`) while shielding backend endpoints from bot floods with IP **Rate Limiting** (`slowapi` HTTP `429`).
4. **Decoupled Micro Frontends (Lab 07):** Eliminating cross-team front-end lock-in by connecting independent JavaScript UI fragments (`Catalog` and `Cart`) through a native browser **`CustomEvent` Bus** backed by a FastAPI BFF.

---

## 🏗️ End-to-End Architectural Flow

![End-to-End Distributed Order & Resilience Flow](assets/architectural_flow.jpg)

### Lifecycle Architecture Matrix

| Stage | Architectural Phase | Domain Responsibility & Core Actions | Standards & Technology Stack | Production Guarantees & Deliverables |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Domain Core & Contracts** (Labs 01–03) | Encapsulates business rules in polymorphic strategies, expert aggregates, and living specs. | Python `abc.ABC`, `pytest`, `pytest-bdd` (Gherkin), `ruff` | Extensible OCP strategies, non-anemic domain methods, and green test nets |
| **2** | **Resilience Shield** (Lab 04) | Protects caller threads against downstream Anti-Fraud latency spikes within strict SLAs. | `tenacity` (`@retry`, `wait_exponential`), `requests`, `responses` | Fail-fast `< 1.0s` response budget (`0.2s` timeout + `MANUAL_REVIEW` fallback) |
| **3** | **SAGA Orchestrator** (Lab 05) | Coordinates multi-service checkout steps and issues compensating refunds on stock failure. | Domain Exceptions (`InventoryUnavailableError`), `pytest-bdd` | Eventual consistency (`CANCELLED_WITH_REFUND`) & double-failure detection |
| **4** | **Edge API Gateway & BFF** (Lab 06) | Aggregates user and order APIs concurrently while throttling excessive client traffic. | FastAPI, `httpx.AsyncClient` (`ASGITransport`), `slowapi` | Parallel fan-out (`200 /mobile-home`) and deterministic bot throttling (`429`) |
| **5** | **Micro Frontends Shell** (Lab 07) | Renders independent Catalog and Cart UI fragments communicating solely via browser events. | HTML5, Vanilla JS `CustomEvent` Bus, FastAPI `StaticFiles` | Zero cross-team script coupling; single-payload BFF showcase hydration |

---

## 🧪 Modular Hands-on Lab Suite

The repository is structured into 7 self-contained, sequential hands-on laboratories following a **Red -> Green** refactoring and resilience workflow:

| Module | Guides / Roteiros | Enterprise Pain Point | Technical Solution & Modern Stack | Key Deliverable & Artifact |
| :--- | :--- | :--- | :--- | :--- |
| [`lab01-solid`](./lab01-solid) | [🇧🇷 PT-BR](./lab01-solid/Lab%2001%20-%20Roteiro%20Aluno.md) \| [🇺🇸 EN](./lab01-solid/Lab%2001%20-%20Student%20Guide.md) | Rigid *God Class* mixing validation, pricing, I/O, and notifications | **SOLID** (`SRP`, `OCP`, `DIP`) + `abc.ABC` **Strategy Pattern** | Decoupled [`thundermegazord.py`](./lab01-solid/thundermegazord.py) with injected repositories & strategies |
| [`lab02-bdd`](./lab02-bdd) | [🇧🇷 PT-BR](./lab02-bdd/Lab%2002%20-%20Roteiro%20Aluno.md) \| [🇺🇸 EN](./lab02-bdd/Lab%2002%20-%20Student%20Guide.md) | Business acceptance rules disconnected from automated tests | **BDD** with **Gherkin** (`.feature`) & `pytest-bdd` | Executable specs bridging PO criteria to [`EnergyCalculator`](./lab02-bdd/src/calculators.py) |
| [`lab03-grasp`](./lab03-grasp) | [🇧🇷 PT-BR](./lab03-grasp/Lab%2003%20-%20Roteiro%20Aluno.md) \| [🇺🇸 EN](./lab03-grasp/Lab%2003%20-%20Student%20Guide.md) | *Anemic Domain Model* where services manipulate object internals | **GRASP** (*Information Expert* & *Creator*) | Domain-driven [`tavern.py`](./lab03-grasp/tavern.py) isolating Guild Magic Tax rules |
| [`lab04-resilience`](./lab04-resilience) | [🇧🇷 PT-BR](./lab04-resilience/Lab%2004%20-%20Roteiro%20Aluno.md) \| [🇺🇸 EN](./lab04-resilience/Lab%2004%20-%20Student%20Guide.md) | Thread exhaustion and cascading outages from slow partners | **Timeout Budgets** + `tenacity` Exponential Backoff + Fallback | Fail-fast [`checkout_service.py`](./lab04-resilience/checkout_service.py) verified via `responses` lag simulation |
| [`lab05-saga`](./lab05-saga) | [🇧🇷 PT-BR](./lab05-saga/Lab%2005%20-%20Roteiro%20Aluno.md) \| [🇺🇸 EN](./lab05-saga/Lab%2005%20-%20Student%20Guide.md) | Distributed inconsistency ("stuck charge") when inventory fails | Orchestrated **SAGA** + `InventoryUnavailableError` compensation | Compensating rollback in [`saga_service.py`](./lab05-saga/saga_service.py) verified via BDD |
| [`lab06-gateway`](./lab06-gateway) | [🇧🇷 PT-BR](./lab06-gateway/Lab%2006%20-%20Roteiro%20Aluno.md) \| [🇺🇸 EN](./lab06-gateway/Lab%2006%20-%20Student%20Guide.md) | Mobile round-trip latency and unprotected endpoints hit by bots | **FastAPI BFF** (`ASGITransport` + `asyncio.gather`) & **`slowapi`** | Consolidated `/mobile-home` & `5/second` rate-limited `/prices/list` |
| [`lab07-microfrontends`](./lab07-microfrontends) | [🇧🇷 PT-BR](./lab07-microfrontends/Lab%2007%20-%20Roteiro%20Aluno.md) \| [🇺🇸 EN](./lab07-microfrontends/Lab%2007%20-%20Student%20Guide.md) | Tightly coupled front-end scripts and chatty UI API requests | Browser **`CustomEvent` Bus** + **FastAPI BFF** (`/api/bff/home`) | Decoupled [`catalog.js`](./lab07-microfrontends/static/catalog.js) & [`cart.js`](./lab07-microfrontends/static/cart.js) fragments |

---

## 🚀 One-Click Quickstart (Zero-Friction Bootstrap)

### Option A: GitHub Codespaces (Recommended)

Click below to launch a pre-configured Linux DevContainer (Python 3.11+, FastAPI, `pytest`, `tenacity`, `slowapi`, `httpx2`):

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/rafaelmatsuyama/FIAP-AOJ-EngineeringSoftwareDevelopment)

*Once Codespaces finishes provisioning:*
```bash
# 1. Navigate to any laboratory module (e.g., Lab 04)
cd lab04-resilience

# 2. Follow the bilingual instructions
cat "Lab 04 - Student Guide.md"       # 🇺🇸 English Guide
# or: cat "Lab 04 - Roteiro Aluno.md" # 🇧🇷 Portuguese Guide

# 3. Run the lab test suite
pytest -v
```

### Option B: Local Machine Execution

**Prerequisites:** Python 3.11+, Git.

```bash
# Clone the repository
git clone https://github.com/rafaelmatsuyama/FIAP-AOJ-EngineeringSoftwareDevelopment.git
cd FIAP-AOJ-EngineeringSoftwareDevelopment

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install all laboratory dependencies
pip install -r requirements.txt
```

---

## ⚙️ Key Architectural Patterns & Production Hardening

This reference suite incorporates critical engineering safeguards validated during live classroom and test-harness runs:

* **Timeout Budget Accounting & Realistic Network Mocks (Lab 04):**
  `responses` intercepts HTTP calls in memory before a real TCP socket opens, meaning `requests.get(..., timeout=0.2)` would be ignored by a naive `time.sleep(2.0)` callback. [`test_checkout.py`](./lab04-resilience/test_checkout.py) inspects `request.req_kwargs.get("timeout")` and raises `requests.exceptions.ReadTimeout` when the configured budget is below server latency, proving that `3 × 0.2s + backoff (0.05s + 0.10s) = 0.75s` stays safely under the `< 1.0s` SLA.
* **Module-Scope `tenacity` Fallbacks:**
  In Python, `retry_error_callback` passed to `@retry` on a class method is evaluated before methods are bound; defining `safe_fallback(retry_state)` at module scope avoids `NameError` and signature mismatches at class import time.
* **Hermetic ASGI BFF Testing & `httpx2` Compatibility (Labs 06 & 07):**
  Using `httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://testserver")` with `asyncio.gather` allows the `/mobile-home` BFF to run concurrently inside FastAPI's `TestClient` without requiring a separate `uvicorn` process on port `8000`. Pinning `httpx2>=2.0.0` in [`requirements.txt`](./requirements.txt) eliminates `StarletteDeprecationWarning` on Starlette `1.10+`, and resolving static directories via `Path(__file__).resolve().parent / "static"` in [`main.py`](./lab07-microfrontends/main.py) guarantees root-level test execution.
* **Zero-Coupling Micro Frontend Event Bus (Lab 07):**
  Publishing domain events (`window.dispatchEvent(new CustomEvent("cart:add", { detail }))`) isolates deployment and framework choices across UI teams while consolidating initial page hydration through `/api/bff/home`.

---

## 🎓 Academic Validation & Field Hardening

This framework and interactive lab suite were architected, refined, and battle-tested by **Rafael Matsuyama** for the **Engineering Software Development (10AOJR)** curriculum in the **Executive MBA in Software Engineering at FIAP** (São Paulo, Brazil).

Engineers, tech leads, and software architects across enterprise cohorts have executed and stress-tested these labs, iterating on failure modes, edge protection, and test-driven refactoring workflows grounded in real-world distributed systems.

---

## 🏷️ Release Cadence & Versioning Policy

This repository follows **Calendar Versioning with Cycle and Patch semantics (CalVer)** (`vYYYY.CYCLE.PATCH`):

```text
  v2026 . 1 . 0
    │     │   │
    │     │   └── PATCH: Hotfixes, dependency bumps & documentation errata
    │     └────── CYCLE: Major curriculum milestones or new lab modules
    └──────────── YEAR:  Annual technology stack baseline & MBA edition
```

* **Deterministic Reproducibility:** Each tagged release pins tested DevContainer manifests, dependency constraints (`requirements.txt`), and bilingual lab guides.
* **Academic Cohort Pinning:**
  ```bash
  git checkout tags/v2026.1.0
  ```
* Official releases are published on the [GitHub Releases](https://github.com/rafaelmatsuyama/FIAP-AOJ-EngineeringSoftwareDevelopment/releases) page.

---

## 👨‍💻 Author & Leadership

**Rafael Matsuyama**  
*Solutions Architect & Distributed Systems Specialist*  
Engineering graduate from **Escola Politécnica da Universidade de São Paulo (Poli-USP)** with over two decades of experience across Cloud Architecture, Distributed Systems, Mission-Critical Platforms, and Academic Leadership.

* 🌐 **LinkedIn:** [linkedin.com/in/rafaelmatsuyama](https://www.linkedin.com/in/rafaelmatsuyama)
* 🐙 **GitHub:** [github.com/rafaelmatsuyama](https://github.com/rafaelmatsuyama)

---

## 📜 Dual Licensing Model

This repository employs a **dual-licensing structure** to support enterprise code adoption while protecting educational materials from unauthorized commercial resale:

* 💻 **Code, Scripts & Configurations (`*.py`, `*.feature`, `*.html`, `*.js`, `*.json`):** Licensed under the **[Apache 2.0 License](LICENSE)**. Permissive and free to use, adapt, and integrate into production environments.
* 📚 **Educational Content & Manuals (`*.md` lab guides, diagrams):** Licensed under **[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)](https://creativecommons.org/licenses/by-nc-sa/4.0/)**. Free for personal study and educational reference; commercial reproduction or course packaging by third parties is prohibited.
