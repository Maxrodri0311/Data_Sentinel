# Perplexity Research Guide: Portfolio Project Planner
This guide contains a highly optimized, structured prompt designed for **Perplexity AI** to research and design competitive, production-grade portfolio projects. It also includes strategic advice for building and showcasing your projects to recruiters.

---

## 1. Perplexity System Prompt (Copy and Paste)

Copy the prompt below and paste it into Perplexity. For the best results, use **Perplexity Pro** with **Writing** or **Search** mode turned on, and **upload** the `compiled_applications_today.md` file as context.

```markdown
System Prompt / Request:

You are an expert Principal Data Scientist and Technical Architect specializing in designing elite, production-grade portfolio projects for software developers and data analysts. 

I have uploaded a file ("compiled_applications_today.md") containing my tailored CVs and Cover Letters for 6 distinct roles I applied to today:
1. Associate Business Analyst (GRC/Audit focus)
2. Junior Database Administrator (SQL Server/Oracle/MySQL focus)
3. Financial Data Analyst (Excel, SQL, Tableau dashboards)
4. FP&A Data Specialist (Power BI, ERP/Data migrations, reconciliations)
5. Supply Chain Analyst Intern (Logistics, shipping tracking, Zoho CRM)
6. Graduate Data Scientist (Data pipeline design, data correctness validation)

My Technical Profile Summary:
- Ongoing B.S. in Cyber Defense (strong logic, GRC compliance, security mindsets).
- Certified in Oracle Cloud Infrastructure (OCI) Foundations.
- Microsoft AI Skills Fest credentials & IBM Cybersecurity GRC credentials.
- Graduated as an Electromechanical Technician (strong step-by-step diagnostic/troubleshooting logic).
- Core Stack: Python (Pandas, Numpy, Scikit-Learn, FastAPI), SQL, Power BI, Tableau, Advanced Excel.

Goal:
I want to design ONE or TWO highly competitive, innovative, and self-executable portfolio projects that I can build on GitHub. These projects must serve as concrete, undeniable proof of my capabilities to the recruiters hiring for the 6 roles listed above.

Instructions for your response:
To prevent vague or superficial recommendations, you must follow these rules strictly:
1. DO NOT suggest "toy" projects (e.g., Titanic survival, basic Iris classification, simple sentiment analysis, generic Todo apps, or simple sales dashboards).
2. For each project, you must provide a detailed blueprint following this layout:
   - Project Name & Core Concept: A business-focused, professional title.
   - Cross-Role Value Mapping: Explain exactly how this project proves my skills for the 6 target roles (e.g., how it shows DBA security, how it shows FP&A data correctness, how it shows supply chain logistics, etc.).
   - Detailed System Architecture: Describe the inputs, database schemas, processing pipelines, AI components, and output interfaces (use text diagrams if possible).
   - Tech Stack & Libraries: Specify the exact libraries, databases, and services to use (e.g., pgvector, FastAPI, Pydantic, Pypdf, etc.).
   - Specific Open-Source Datasets to Search: Provide actual names of public datasets (e.g., on Kaggle, AWS Public Registry, US Government Open Data) or mock data generators that I can use.
   - Implementation Milestones: 4 concrete, sequential building phases.
   - "Wow Factor" Feature: An innovative edge (like integrating LLM auditing, an automated compliance check, or anomaly alerting).
3. Provide a structured checklist of what Perplexity search terms I should use next to find code templates, API integrations, or dataset downloads for these projects.

Do not summarize. Provide an extensive, deep-dive architectural document.
```

---

## 2. Strategic Advice: How to Maximize the Project Impact

When you build this project, recruiters will look at your GitHub repository and profile. To convert their views into interviews, apply these practices:

### A. The "README is your Landing Page" Rule
Recruiters and hiring managers rarely clone a repository and run code locally. They evaluate the project by reading the `README.md`. Your README must include:
1. **The Business Problem**: Explain the "Why" before the "How". (e.g., *"Large organizations lose millions due to database schema conflicts and corrupted logs during ERP migrations. This project automates the reconciliation..."*).
2. **Interactive System Architecture Diagram**: Use clean Mermaid diagrams (like the ones we built today) or image cards to show how data flows.
3. **A 2-Minute Walkthrough Video**: Record a video using **Loom** or **YouTube**. Walk through the working code or the dashboard, explaining your choices. *A link to a video increases recruiter engagement by over 300%.*
4. **Concrete Metrics**: State the outcome (e.g., *"Processes 10,000 transaction rows in under 2 seconds; flags discrepancies with 94% precision"*).

### B. Proving "Data Correctness" & DBA Skills
Since you are targeting database and data scientist roles:
* **Add Unit Tests**: Write actual Python tests (using `pytest`) that validate data schemas, check for null inputs, and verify that calculations are mathematically correct. *A repository with unit tests immediately separates you from 95% of junior applicants.*
* **Show Your Schema**: Include the SQL DDL file (`schema.sql`) in the repository. Show that you know how to write primary keys, foreign keys, indexes for query performance, and constraints.
* **Sensitive Data Masking**: Since you study Cyber Defense, write a script or function that masks sensitive fields (like emails, phone numbers, or financial amounts) using cryptographic hashing or simple masking algorithms. Document this as "Security GRC compliance".

### C. Leveraging Your Electromechanical Logic
In your interviews, frame your technical school background as your **diagnostic superpower**:
* *"In electromechanics, if a motor fails, you don't guess. You trace the current, test the relays, and isolate the fault systematically. I approach database latency, corrupt data schemas, and pipeline errors with the exact same structured diagnostic logic."*
* Your portfolio project should have a **logging / monitoring component** (e.g., generating audit logs to a file or database), proving that you design systems with diagnostics in mind.
