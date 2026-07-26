# Mejoras a Futuro (Backlog Arquitectónico)

Este documento registra decisiones de diseño y posibles mejoras futuras que pueden implementarse para escalar la seguridad o el rendimiento del sistema Data Sentinel.

## 1. Hashing de Identificadores Sensibles (Tax IDs)

**Decisión Actual:**
Se implementó un hashing irreversible (`SHA-256`) utilizando un **Salt Estático Global** (cargado desde una variable de entorno o constante de la aplicación). 
- *Ventaja:* Permite búsquedas rápidas en la base de datos (por ejemplo, buscar todas las transacciones de un RFC o CUIT específico) porque el hash para un mismo identificador siempre será idéntico.
- *Desventaja:* Menor resistencia ante ataques de diccionario pre-calculados masivos si el salt llegara a filtrarse, en comparación con un salt único por registro.

**Mejora Propuesta:**
Migrar hacia un esquema de **Salt Dinámico (por registro)** utilizando algoritmos de derivación de claves como `Argon2id` o `bcrypt`.
- *Implicación Arquitectónica:* Ya no sería posible hacer un `SELECT * FROM vendors WHERE tax_id_hash = '...'` directamente. Para encontrar a un usuario, habría que iterar y validar todos los hashes, o implementar una técnica híbrida (ej. cifrado determinista para búsqueda + hash fuerte, o un índice ciego "Blind Index").
- *Cuándo implementarlo:* Si el proyecto escala a un entorno donde los requisitos de cumplimiento (ej. PCI-DSS estricto) exigen máxima protección contra fuerza bruta por encima de la velocidad de lectura directa.
