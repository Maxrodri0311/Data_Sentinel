# Changelog: Data Sentinel Development Log
Todos los cambios y decisiones de diseño del proyecto se registran en este documento para mantener la trazabilidad del desarrollo e integraciones.

---

## [0.1.0] - 2026-07-06
### Añadido
- **Especificación Técnica de Arquitectura (`docs/architecture.md`)**: Definición de los tres pilares del proyecto (DBA, GRC y Reconciliación). Diseño del DDL de PostgreSQL con hash-chaining inmutable y enmascaramiento de PII.
- **Guía de Búsqueda y Contexto (`docs/compiled_applications_today.md`, `docs/perplexity_search_guide.md`, `docs/perplexity_data_sentinel_prompt.md`)**: Configuración de los prompts de ingeniería para Perplexity y consolidación de perfiles profesionales.
- **Plan de Trabajo Detallado (`docs/project_tasks.md`)**: Definición del roadmap granular dividido en 5 fases y subtareas específicas.

## [0.2.0] - 2026-07-06
### Añadido
- **Fase 1: Infraestructura y DB Versionada completada**:
  - Configuración de Docker Compose (`docker-compose.yml`, `Dockerfile`, `requirements.txt`).
  - Creación de base de datos PostgreSQL (`sentinel_db`) con script `init.sql`.
  - Configuración de Alembic para migraciones versionadas y estampe de la revisión `746935f2585f`.
  - Creación de conexión ORM SQLAlchemy (`database.py` y `models.py`).
  - Suite de tests unitarios (`tests/test_database.py`) aprobados con 100% de éxito (conexión, CHECK constraints y trigger PL/pgSQL append-only).
