# Guía del Estudiante: Conceptos de Ingeniería de Datos y Seguridad
**Profesor**: IA Technical Mentor  
**Estudiante**: Maximiliano S. Rodriguez  

Bienvenido a la guía conceptual de **Data Sentinel**. Este documento está diseñado para explicarte el **¿por qué?** y el **¿para qué?** de cada componente tecnológico que utilizamos en el sistema. Consúltalo cada vez que quieras entender cómo funciona la fontanería interna del proyecto.

---

## 1. Contenedores y Docker: El Entorno Aislado

### El Por qué (El problema)
En el desarrollo de software tradicional, instalar bases de datos, librerías y lenguajes directamente en tu sistema operativo (Windows) genera conflictos. Si un proyecto requiere la versión A de una librería y otro proyecto requiere la versión B, tu entorno se rompe. Además, levantar bases de datos de forma nativa en Windows suele requerir configuraciones de red complejas, servicios de fondo e instaladores pesados que dejan residuos.

### El Para qué (La solución)
**Docker** es una tecnología de virtualización ligera basada en contenedores. 
* Un **contenedor** es un paquete de software independiente que incluye todo lo necesario para ejecutarse (código, tiempo de ejecución, herramientas del sistema, bibliotecas y configuraciones).
* Es como un "minicomputador virtual" que corre de forma aislada dentro de tu máquina real.

```
┌────────────────────────────────────────────────────────┐
│                   TU SISTEMA WINDOWS                   │
├────────────────────────────────────────────────────────┤
│  ┌───────────────────────┐   ┌──────────────────────┐  │
│  │ Contenedor PostgreSQL │   │ Contenedor FastAPI   │  │
│  │   (Puerto 5432)       │   │   (Puerto 8000)      │  │
│  └───────────────────────┘   └──────────────────────┘  │
│         ▲                            ▲                 │
│         └────────────── Docker ──────┴─────────────────┘
└────────────────────────────────────────────────────────┘
```

**Docker Compose** es la herramienta que nos permite coordinar múltiples contenedores a la vez usando un archivo de configuración simple (`docker-compose.yml`). En este proyecto, Docker Compose levanta y conecta la base de datos PostgreSQL y la API en segundo plano con un solo comando.

---

## 2. PostgreSQL y Motores Relacionales

### El Por qué (El problema)
Necesitamos un lugar donde almacenar de manera persistente la información de negocio (proveedores, facturas, transacciones). No podemos guardarlo en memoria RAM porque se borraría al apagar la aplicación, ni en archivos de texto plano (como CSV) porque no garantizan la integridad de los datos ni soportan consultas complejas de forma rápida.

### El Para qué (La solución)
**PostgreSQL** es un motor de base de datos relacional (RDBMS) de código abierto y nivel empresarial.
* **Relacional**: Significa que los datos están estructurados en tablas (filas y columnas) que se conectan entre sí mediante identificadores compartidos (Foreign Keys o llaves foráneas).
* **pgcrypto**: Es una extensión de PostgreSQL que nos permite realizar operaciones criptográficas avanzadas (cifrar y descifrar columnas enteras) directamente en la base de datos sin necesidad de sobrecargar la aplicación Python.

---

## 3. Triggers en Base de Datos (Inmutabilidad)

### El Por qué (El problema)
En seguridad de la información y cumplimiento normativo (GRC / NIST), existe el concepto de **Logs de Auditoría Inmutables**. Si un atacante compromete tu servidor web o si un empleado interno malintencionado intenta alterar los registros de transacciones financieras, el primer paso que darán será borrar los logs para ocultar su rastro. Si el bloqueo de borrado está escrito solo en Python, un atacante que acceda directamente a la base de datos podrá borrarlos fácilmente.

### El Para qué (La solución)
Un **Trigger (disparador)** es un script escrito en lenguaje SQL (`PL/pgSQL`) que reside y se ejecuta **dentro del motor de la base de datos**.
* El trigger está atento a eventos específicos (como `INSERT`, `UPDATE` o `DELETE`) en una tabla específica.
* En `audit_logs`, configuramos un trigger que se activa **antes** de cualquier actualización o borrado:

```
[Consulta SQL: UPDATE/DELETE] ──► (Motor PostgreSQL) 
                                        │
                                        ▼
                           ┌──────────────────────────┐
                           │   Trigger de Seguridad   │
                           ├──────────────────────────┤
                           │  ¿Es UPDATE o DELETE?    │
                           │  ──► SÍ: Lanza Error!    │
                           │  ──► Aborta Transacción  │
                           └──────────────────────────┘
```

Al hacerlo a nivel de base de datos, garantizamos inmutabilidad absoluta, sin importar qué herramienta o usuario intente alterar los logs.

---

## 4. SQLAlchemy (El Traductor ORM)

### El Por qué (El problema)
Las bases de datos hablan lenguaje SQL. Las aplicaciones modernas hablan lenguajes orientados a objetos (como Python). Si escribiéramos SQL manual en nuestro código de Python, tendríamos cadenas de texto gigantescas:
```python
query = "INSERT INTO vendors (vendor_name, tax_id_hash) VALUES ('" + name + "', '" + tax_hash + "')"
```
Esto es propenso a errores tipográficos, difícil de mantener y vulnerable a ataques de inyección SQL.

### El Para qué (La solución)
**SQLAlchemy** es un **ORM (Object-Relational Mapping)**. Es un software traductor.
* Mapea las tablas de la base de datos a clases de Python (Modelos).
* Para insertar un registro, simplemente creamos un objeto de Python y lo añadimos a la sesión:
```python
nuevo_proveedor = Vendor(vendor_name="Aero Logistics", tax_id_hash="xyz")
db.add(nuevo_proveedor)
db.commit()
```
SQLAlchemy traduce automáticamente ese objeto a la consulta SQL correspondiente y la ejecuta en PostgreSQL de forma segura.

---

## 5. Alembic (Control de Versiones de BD)

### El Por qué (El problema)
Durante el ciclo de desarrollo de una aplicación, la estructura de la base de datos (el esquema) cambia constantemente. Agregas tablas, renombras columnas o cambias tipos de datos. Si haces estos cambios de forma manual en tu máquina local, las bases de datos de tus compañeros de equipo o la base de datos de producción dejarán de funcionar porque no tendrán la misma estructura.

### El Para qué (La solución)
**Alembic** es una herramienta de migraciones para bases de datos (un Git para tu base de datos). Rastreará los cambios en tus modelos de SQLAlchemy y generará archivos de script (migraciones) numerados. Al correr las migraciones en cualquier entorno, Alembic actualiza la base de datos automáticamente al estado correcto de forma segura y reproducible.

---

## 6. APIs, FastAPI y Arquitectura REST

### El Por qué (El problema)
Tu pipeline de datos está escrito en Python y corre en un servidor de base de datos. ¿Cómo interactúa un usuario externo, un portal web, un ERP o un sistema logístico con tu pipeline? Necesitamos un canal de comunicación estándar.

### El Para qué (La solución)
Una **API (Application Programming Interface)** es un conjunto de reglas y endpoints que permiten a diferentes aplicaciones comunicarse.
* **REST (Representational State Transfer)**: Es un estilo de arquitectura de red que utiliza los métodos HTTP estándar (`GET` para leer, `POST` para crear, `PUT` para actualizar y `DELETE` para borrar) para interactuar con recursos.
* **FastAPI**: Es un framework moderno, rápido (de alto rendimiento) y basado en tipos estándar de Python para construir APIs. Genera documentación interactiva automática (Swagger UI) para que cualquiera pueda probar los endpoints en segundos.

---

## 7. Criptografía Aplicada: Hash vs. Cifrado

### El Por qué (El problema)
Para cumplir con regulaciones de privacidad de datos (GDPR / HIPAA), no podemos almacenar información confidencial como identificadores fiscales (Tax IDs) o números de cuentas bancarias en texto plano en la base de datos. Si la base de datos se ve comprometida, esa información sería expuesta.

### El Para qué (La solución)
Implementamos dos estrategias criptográficas distintas basadas en el uso del dato:

#### A. Hash Irreversible (SHA256)
* **¿Qué es?**: Toma una cadena de texto (el identificador fiscal) y la convierte en una huella digital digital única y de tamaño fijo (64 caracteres).
* **Propiedad**: Es de **una sola vía**. No hay forma matemática de descifrar el hash para obtener el texto original.
* **Uso**: Lo usamos para comparar registros sin guardar el dato original. Si el hash del archivo de carga coincide con el hash en la base de datos, sabemos que es el mismo proveedor, pero nunca almacenamos el identificador fiscal real.

#### B. Cifrado Simétrico Reversible (AES-256)
* **¿Qué es?**: Convierte un texto (ej. cuenta bancaria) en un bloque binario ilegible usando una **Llave Secreta**.
* **Propiedad**: Es de **dos vías**. Se puede descifrar y recuperar el dato original de forma exacta, pero **únicamente** si se posee la misma llave secreta.
* **Uso**: Ciframos la cuenta bancaria antes de guardarla en PostgreSQL y solo la desciframos en memoria cuando la aplicación la necesite para generar una orden de transferencia autorizada.
