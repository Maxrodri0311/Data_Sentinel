# Mega Prompt para Perplexity: Arquitectura y Mejores Prácticas de Data Sentinel

Copia y pega el siguiente bloque de texto en **Perplexity** (usando el modelo de búsqueda/pro o modo escritura para una investigación profunda) para estructurar el proyecto *Data Sentinel* desde cero con estándares de nivel Senior:

```markdown
Actúa como un Arquitecto de Datos Principal (Principal Data Architect) y Experto en Ciberseguridad. Quiero diseñar un proyecto de portafolio para GitHub altamente competitivo, de nivel de producción real (no un prototipo educativo o de juguete) llamado: 

"Data Sentinel: An Enterprise Data Quality & Security Pipeline"

Este proyecto debe servir para validar mis conocimientos técnicos cruzados ante reclutadores de 4 áreas críticas:
1. Administración de Bases de Datos (DBA): Diseño lógico de PostgreSQL, integridad referencial, logs inmutables, transacciones seguras y optimización de índices.
2. Ciberdefensa / GRC: Detección y enmascaramiento criptográfico de datos sensibles (PII/emails/teléfonos) en tránsito, auditorías e higiene de datos.
3. Data Science & Machine Learning: Pipelines de datos modulares en Python y un modelo de ML (FastAPI + Scikit-Learn) para clasificar anomalías y transacciones financieras de alto riesgo en tiempo de ejecución.
4. Analítica Financiera y de Negocio: Reconciliación de montos financieros y reportes automatizados de conciliación para su posterior visualización (Tableau/Power BI).

Investiga en la web y bases de conocimiento actuales las mejores prácticas de la industria (industria financiera, GRC y ciberseguridad) y genera un documento técnico de arquitectura detallado. No resumas, sé exhaustivo. El documento debe contener los siguientes puntos estructurados:

1. INVESTIGACIÓN DE MEJORES PRÁCTICAS Y DOCUMENTACIÓN:
   - ¿Qué estándares o guías reales (como NIST, OWASP para APIs, GDPR/HIPAA para enmascaramiento de datos y estándares de reconciliación contable) deben regir la arquitectura de este pipeline?
   - Lista al menos 3 fuentes de documentación técnica de referencia o herramientas de código abierto (por ejemplo, Pydantic, Alembic, PostgreSQL pg_crypto, Scikit-Learn, Great Expectations) que respalden el diseño.

2. 10 RECOMENDACIONES TÉCNICAS DE NIVEL SENIOR:
   - Proporciona 10 recomendaciones de ingeniería avanzadas al construir este sistema (por ejemplo, cómo estructurar las capas de la base de datos, cómo implementar el logging inmutable para GRC, técnicas de indexación para logs grandes, manejo seguro de secretos, pruebas unitarias para validaciones numéricas, etc.).

3. ESTRUCTURA COMPLETA DEL DIRECTORIO Y ARCHIVOS:
   - Diseña la estructura jerárquica de archivos del repositorio de forma que respete un patrón de diseño limpio y escalable (Clean Architecture o Domain-Driven Design simplificado). 
   - Explica brevemente el propósito de cada archivo clave (ej. config, base de datos, validadores, API endpoints, modelos de ML, tests, Dockerfiles).

4. ESPECIFICACIÓN DE ENDPOINTS DEL API (FastAPI):
   - Detalla al menos 3 endpoints clave que expondrá la API de FastAPI para procesar los datos:
     - Método HTTP, ruta, datos de entrada (JSON/File payload) y estructura detallada del JSON de respuesta.
     - Ejemplos: `/upload` para procesar archivos de transacciones, `/reconcile` para ejecutar la lógica de conciliación, `/anomalies` para obtener los registros sospechosos evaluados por el modelo de ML.

5. DISEÑO DEL ESQUEMA OPERATIVO DE POSTGRESQL (Script DDL):
   - Proporciona el script SQL DDL para crear las tablas esenciales, asegurando:
     - Relación clara entre proveedores, facturas, transacciones operativas y logs inmutables de auditoría.
     - Tipos de datos correctos, restricciones (Foreign Keys, Check Constraints) e índices sugeridos para optimizar la búsqueda de registros reconciliados y anomalías.

Investiga exhaustivamente antes de responder. Quiero un plano técnico listo para ser implementado, no una guía conceptual o descriptiva.
```
