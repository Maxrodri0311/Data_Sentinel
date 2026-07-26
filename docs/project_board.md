# Data Sentinel: Panel de Control y Tablero de Proyecto

Este tablero sirve para monitorear el progreso de las fases, las metas de cada una y qué tareas se encuentran activas en el pipeline de desarrollo.

---

## 📊 Estado de Avance General
`[████░░░░░░░░░░░░░░░░] 20% Completado`
* **Fases Completadas**: 1 de 5
* **Fase Activa**: 📌 Fase 2: Ingesta Segura y Masking de PII
* **Última Actualización**: 6 de Julio, 2026

---

## 🗺️ Mapa de Ruta del Proyecto (Gantt Visual)

```mermaid
graph TD
    %% Nodos de Fases
    F1["Fase 1: Infraestructura DBA<br/>(COMPLETADA)"]
    F2["Fase 2: Ingesta & Seguridad<br/>(ACTIVA - TRABAJANDO)"]
    F3["Fase 3: Conciliación & Ledger<br/>(PENDIENTE)"]
    F4["Fase 4: Anomalias ML<br/>(PENDIENTE)"]
    F5["Fase 5: Reportes & Portafolio<br/>(PENDIENTE)"]

    %% Conexiones
    F1 --> F2
    F2 --> F3
    F3 --> F4
    F4 --> F5

    %% Estilos de Estado
    style F1 fill:#2ecc71,stroke:#27ae60,stroke-width:2px,color:#fff
    style F2 fill:#f1c40f,stroke:#d35400,stroke-width:2px,color:#000
    style F3 fill:#ecf0f1,stroke:#bdc3c7,stroke-width:1px,color:#7f8c8d
    style F4 fill:#ecf0f1,stroke:#bdc3c7,stroke-width:1px,color:#7f8c8d
    style F5 fill:#ecf0f1,stroke:#bdc3c7,stroke-width:1px,color:#7f8c8d
```

---

## 📂 Control de Fases y Tareas

### 🟢 Fase 1: Infraestructura y DB Versionada
> [!NOTE]
> **Meta**: Establecer la base de datos PostgreSQL, la inmutabilidad de logs mediante triggers a nivel motor y asegurar la versionabilidad del esquema con Alembic.

| Tarea | Estado | Entregable |
| :--- | :---: | :--- |
| **1.1 Configuración de Docker** | ✅ | `Dockerfile` y `docker-compose.yml` listos y funcionales. |
| **1.2 Inicialización DDL SQL** | ✅ | `init.sql` con tablas, índices y trigger inmutable. |
| **1.3 Alembic Migraciones** | ✅ | Configuración de entorno y estampe de revisión `head`. |
| **1.4 Conexión ORM y Modelos** | ✅ | `database.py` y `models.py` creados con relaciones mapeadas. |
| **1.5 Tests de Base de Datos** | ✅ | `test_database.py` corriendo y aprobado con 3/3 tests válidos. |

---

### 🟡 Fase 2: Ingesta Segura y Masking de PII
> [!IMPORTANT]
> **Meta**: Desarrollar el pipeline de carga asíncrona de archivos CSV/JSON, procesando en memoria y aplicando enmascaramiento, hashing criptográfico y cifrado simétrico AES-256 para cumplir con regulaciones de privacidad.

| Tarea | Estado | Entregable |
| :--- | :---: | :--- |
| **2.1 Bootstrap de FastAPI** | ⏳ *Siguiente* | Inicialización de `main.py`, CORS y configuración `.env`. |
| **2.2 Endpoint Ingesta Asíncrono** | 💤 | Endpoint `/upload` usando `BackgroundTasks` de FastAPI. |
| **2.3 Criptografía & Masking** | 💤 | Clase `encryption.py` con hashing SHA256 y encriptación simétrica. |
| **2.4 Esquemas Pydantic** | 💤 | Definición de modelos de entrada/salida y validación estricta. |
| **2.5 Tests de Seguridad** | 💤 | Suite `test_security.py` verificando encriptación y hashes. |

---

### ⚪ Fase 3: Conciliación y Ledger Criptográfico
> [!NOTE]
> **Meta**: Desarrollar la lógica de negocio para cruzar facturas contra transacciones y registrar cada acción en un ledger de auditoría encadenado por hash (Hash-Chaining) de forma inalterable.

| Tarea | Estado | Entregable |
| :--- | :---: | :--- |
| **3.1 Algoritmo de Conciliación** | 💤 | Código de cruce, tolerancias y varianzas contables. |
| **3.2 Registro Audit Hash-Chain** | 💤 | Generador de hash encadenado (`SHA256(payload + hash_anterior)`). |
| **3.3 Endpoint Reconcile** | 💤 | Endpoint `/reconcile` que inicia la corrida de conciliación. |
| **3.4 Tests de Conciliación** | 💤 | Suite `test_reconciliation.py` validando cruces lógicos. |

---

### ⚪ Fase 4: Microservicio de ML y Explicabilidad
> [!NOTE]
> **Meta**: Entrenar un modelo de Isolation Forest para detectar anomalías transaccionales y exponer las alertas justificando detalladamente los parámetros que causaron la puntuación.

| Tarea | Estado | Entregable |
| :--- | :---: | :--- |
| **4.1 Script Isolation Forest** | 💤 | Jupyter/Python script de entrenamiento y exportación `.pkl`. |
| **4.2 Inferencia de ML** | 💤 | Módulo `anomaly_detector.py` integrado al flujo del pipeline. |
| **4.3 Endpoint Explicable** | 💤 | Endpoint `/anomalies` con reporte de importancia de features. |
| **4.4 Observabilidad (Correlation)** | 💤 | Middleware de trazabilidad de solicitudes y correlation logs. |

---

### ⚪ Fase 5: Reportes y Documentación de Portafolio
> [!NOTE]
> **Meta**: Generar entregables ejecutivos visuales que los reclutadores puedan examinar de inmediato (Excel styled, dashboards de Tableau e instrucciones claras en el README).

| Tarea | Estado | Entregable |
| :--- | :---: | :--- |
| **5.1 Exportador Excel Styled** | 💤 | Reporte Excel con formato condicional en discrepancias. |
| **5.2 OpenAPI y Documentación** | 💤 | Exportación OpenAPI y actualización de `docs/architecture.md`. |
| **5.3 README & Loom Video** | 💤 | README con diagramas Mermaid integrados y links a video demo. |

---

## 📚 Glosario Tecnológico del Proyecto (Explicación Paso a Paso)

Esta sección explica de forma sencilla qué es cada tecnología que instalamos y por qué es indispensable para el proyecto.

### 1. Docker y Contenedores (La Infraestructura Reproducible)
* **¿Qué es?**: Imagina que quieres preparar una receta de cocina en tu casa y necesitas ciertos utensilios. Si cocinas directamente sobre tu mesada sin limpiar, los ingredientes se mezclan y todo se ensucia. Docker es como tener **cajas de plástico herméticas e independientes** para cada receta. Cada "caja" (contenedor) tiene su propio sistema operativo en miniatura y las herramientas exactas con las versiones que necesita para correr, sin tocar ni ensuciar tu Windows.
* **¿Para qué sirve aquí?**: En lugar de que tengas que instalar PostgreSQL manualmente en tu Windows, configurar contraseñas, instalar puertos y servicios de red pesados, Docker lo hace de forma aislada.
* **¿Por qué le importa a un reclutador?**: Porque en el mundo real, los desarrolladores trabajan en diferentes sistemas (Windows, Mac, Linux). Si tu proyecto se levanta con Docker, el reclutador puede probarlo en su computadora con un solo comando sin tener problemas de compatibilidad.

### 2. PostgreSQL (El Servidor de Base de Datos)
* **¿Qué es?**: Es un motor de base de datos relacional de nivel empresarial. A diferencia de bases de datos simples como SQLite, soporta transacciones masivas, alta concurrencia y extensiones avanzadas de seguridad y cifrado.
* **¿Por qué y para qué?**: Almacena de forma segura a tus proveedores, facturas, transacciones y logs.

### 3. El Trigger de Inmutabilidad (Nuestra Barda de Seguridad GRC)
* **¿Qué es?**: Un trigger (disparador) es una función escrita en lenguaje SQL (`PL/pgSQL`) que se ejecuta automáticamente **dentro** de la base de datos justo antes o después de que alguien intente hacer algo (como un `INSERT`, `UPDATE` o `DELETE`).
* **¿Cómo lo configuramos y para qué?**: Creamos una función que dice: *"Si alguien intenta hacer un UPDATE o DELETE en la tabla `audit_logs`, cancela la operación y lanza un error"*.
* **¿Por qué le importa a un reclutador?**: Esto demuestra habilidades de **GRC y DBA Senior**. Si un hacker o un empleado malintencionado hackea la API e intenta borrar sus huellas (los logs de auditoría), la base de datos misma lo bloquea a nivel de motor. La seguridad no depende solo del código Python, está blindada desde la base de datos.

### 4. SQLAlchemy ORM (El Traductor Python-SQL)
* **¿Qué es?**: ORM significa *Object-Relational Mapping*. Las bases de datos hablan lenguaje SQL. Python habla objetos. Escribir SQL crudo dentro de Python (ej. `"INSERT INTO vendors..."`) es propenso a errores de ortografía. SQLAlchemy actúa como un **traductor**. Te permite interactuar con la base de datos usando clases y objetos de Python.
* **¿Cómo se conecta?**: En `database.py` creamos el `engine` (el cable que conecta Python con PostgreSQL) y `SessionLocal` (que abre y cierra "sesiones" o transacciones para guardar o leer datos). En `models.py` creamos clases de Python que representan exactamente las tablas de la base de datos.

### 5. Alembic (El Git de tu Base de Datos)
* **¿Qué es?**: Si modificas tu archivo de Python `models.py` para agregar la columna "teléfono" a la tabla proveedores, tu base de datos real en PostgreSQL no se entera automáticamente. Alembic es como un control de versiones (un Git) que rastrea los cambios en tu código y genera archivos de migración (ej. `746935f2585f_initial_schema.py`) para actualizar la base de datos sin perder tus datos existentes.

### 6. API, FastAPI y Endpoints (El Mesero del Restaurante)
* **¿Qué es una API?**: Es un puente de comunicación entre dos sistemas.
* **¿Qué es FastAPI?**: Es el framework de Python que usaremos para construir la API. Piensa en FastAPI como el **mesero de un restaurante**. El cliente (frontend/usuario) hace un pedido (ej. subir un archivo), el mesero lleva el pedido a la cocina (nuestro código/base de datos) y te regresa el plato con la comida (datos en formato JSON).
* **¿Qué es un Endpoint?**: Es la dirección URL específica (la mesa donde el mesero atiende). Por ejemplo, `/api/v1/upload` es el endpoint donde se envían los archivos de transacciones.

### 7. BackgroundTasks (El Asistente de Cocina)
* **¿Qué es?**: Si un cliente sube un archivo con 20,000 transacciones, procesarlo (validar campos, enmascarar PII, calcular reconciliaciones) puede tomar 30 segundos. Si el mesero (FastAPI) se queda parado esperando a que la cocina termine, el cliente pensará que el sistema se congeló.
* **¿Cómo funciona?**: Con `BackgroundTasks`, FastAPI responde de inmediato: *"Lote recibido, procesando de fondo"*. El cliente sigue navegando felizmente, mientras que Python procesa la tarea pesada de fondo.

### 8. Seguridad: Hash (SHA256) vs. Cifrado (AES)
* **Hash (SHA256)**: Es una función criptográfica de una sola vía. Convierte un texto (ej. ID de impuestos) en una cadena fija de caracteres. **Es imposible descifrarlo de vuelta**. Sirve para comparar si dos cosas son iguales sin guardar el dato real en la base de datos.
* **Cifrado (AES)**: Es de dos vías. Convierte un dato (ej. número de cuenta bancaria) en bytes ilegibles usando una **Llave Secreta** (clave de cifrado). Solo se puede descifrar si posees esa misma llave.
* **¿Por qué la llave secreta va en el `.env`?**: La llave es la contraseña maestra. Si la dejas escrita directamente en tu código y la subes a GitHub, cualquiera podría descargar tu repositorio y descifrar la información confidencial de tus bases de datos. El archivo `.env` se queda en tu máquina local y **nunca** se sube a internet.

