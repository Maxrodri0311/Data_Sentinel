<div align="center">
  
# 🛡️ Data Sentinel
### *Financial Reconciliation, Cryptographic Auditing & XAI Anomaly Detection Backend*

<br/>

[![CI Pipeline](https://img.shields.io/badge/CI_Pipeline-Passing-10B981?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/ci.yml)
[![Live Interactive Demo](https://img.shields.io/badge/Live_Demo-GitHub_Pages-0284C7?style=for-the-badge&logo=googlechrome&logoColor=white)](https://Maxrodri0311.github.io/Data_Sentinel/)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

<br/>

**[🌐 Launch Live Web Dashboard](https://Maxrodri0311.github.io/Data_Sentinel/)** &nbsp;•&nbsp; **[🧪 Pytest Suite (100% Green)](tests/)** &nbsp;•&nbsp; **[🐳 Docker Compose Quickstart](docker-compose.yml)**

<br/>

</div>

---

## 🎯 Overview & Business Value

**Data Sentinel** is a layered FastAPI backend for financial ledger-vs-invoice reconciliation, application-level cryptographic auditing (**AES-256-GCM** + **SHA-256 hash-chained trail**), and explainable anomaly scoring (**Isolation Forest + SHAP**), backed by PostgreSQL 15, Alembic, Celery, and Redis.

```mermaid
flowchart LR
    subgraph Ingestion ["1. Zero-Trust Ingestion"]
        TX["💳 Financial Transaction"] --> API["FastAPI Gateway"]
        API --> SEC["🛡️ AES-256-GCM Encryptor & PII Tokenizer"]
    end

    subgraph Core ["2. Reconciliation & XAI"]
        SEC --> REC["⚖️ Idempotent Reconciliation Engine"]
        SEC --> ML["🧠 Isolation Forest + SHAP Explainer"]
    end

    subgraph Storage ["3. Immutable Storage"]
        REC --> DB[("🐘 PostgreSQL Partitioned Logs")]
        ML --> AUDIT["🔗 SHA-256 Hash-Chained Trail"]
    end

    style Ingestion fill:#0B0F19,stroke:#38BDF8,stroke-width:2px,color:#FFFFFF
    style Core fill:#0B0F19,stroke:#34D399,stroke-width:2px,color:#FFFFFF
    style Storage fill:#0B0F19,stroke:#818CF8,stroke-width:2px,color:#FFFFFF
```

---

## Architecture Highlights

- **Idempotent Multi-Tolerance Reconciliation:** Matches ledger entries with external invoices within a configurable $0.5\%$ variance window without duplicating state.
- **Application-Level Cryptography:** Sensitive banking records and PII are encrypted with versioned AES-256 keys prior to database ingestion.
- **Explainable Machine Learning (XAI):** Uses `TreeExplainer` from SHAP to provide natural-language causal narratives for flagged transactions, compliant with regulatory GRC standards.
- **Immutable State Auditing:** Every financial event generates a cryptographically linked SHA-256 hash chain, guaranteeing zero-tampering auditability.

---

## ⚙️ Local Development vs. Production Notes

- **Event Bus (`app/infrastructure/event_bus.py`):** The Redpanda/Kafka event producer currently runs in **mock/stub mode** for local development, while asynchronous background tasks are wired via Celery + Redis in `docker-compose.yml`.
- **Encryption Keys (`app/infrastructure/security/encryption.py`):** Includes a fallback AES-256 key and static salt **strictly for local development and unit tests**. Production deployments must supply `ENCRYPTION_KEY` (and managed salts/KMS keys) via environment variables.

---

## 📦 Quickstart & Running Tests

```bash
# 1. Clone the repository
git clone https://github.com/Maxrodri0311/Data_Sentinel.git
cd Data_Sentinel

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run Automated Pytest Suite
python -m pytest tests/ -v --tb=short

# 4. Spin up Docker Infrastructure (PostgreSQL + Redis)
docker-compose up -d
```

---

## 👨‍💻 Engineering & Architecture

**Maximiliano Rodriguez**  
*Data Analyst • Applied AI Engineer • Data Architect*  

<br/>

[![LinkedIn Profile](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/maximiliano-rodriguez-982674375/)
[![GitHub Profile](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Maxrodri0311)
[![Email Contact](https://img.shields.io/badge/Gmail-EA4335?style=for-the-badge&logo=gmail&logoColor=white)](mailto:maxrodri0311@gmail.com)

<br/>

* 💼 **LinkedIn:** [maximiliano-rodriguez-982674375](https://www.linkedin.com/in/maximiliano-rodriguez-982674375/)
* 🐙 **GitHub:** [Maxrodri0311](https://github.com/Maxrodri0311)
* 📧 **Email:** `maxrodri0311@gmail.com`
