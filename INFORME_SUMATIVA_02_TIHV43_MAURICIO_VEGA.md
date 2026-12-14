# STAGE PLAN - Informe Evaluación Sumativa 2 (TIHV43)
**Estudiante:** Mauricio Vega Castillo · **Sección:** C1 · **Grupo:** G10 · **Sede:** INACAP Maipú  
**Docente:** Manuel Rojas · **Contraparte:** DISTORSIONCL SPA (Amaro Artiaga y Cristián Morales)  
**Repositorio GitHub:** [https://github.com/MauricioVega01/stage-plan](https://github.com/MauricioVega01/stage-plan)

---

STAGE PLAN
Plataforma Web de Pre-Producción Logística, Ruteo Eléctrico SEC RIC N° 03/10, Acústica Espacial Haas, Dimensionamiento de Potencias Pasivas y Cotización Operativa


## RESUMEN EJECUTIVO

STAGE PLAN es una plataforma web responsiva de pre-producción electroacústica diseñada y validada junto a la empresa contraparte DISTORSIONCL SPA (operador técnico FOH Amaro Artiaga y encargado de logística Cristián Morales), desarrollada para la Unidad 2 de Proyecto Integrado (TIHV43, Sección C1, Grupo G10, INACAP Sede Maipú). El sistema reemplaza el cálculo manual e informal en montajes temporales de sonido, iluminación DMX512 y distribución eléctrica, aplicando de manera verificable los Pliegos Técnicos Normativos SEC RIC N° 03 y RIC N° 10, el Decreto Supremo N° 38 del Ministerio del Medio Ambiente (MMA) sobre emisión de ruidos hacia viviendas vecinas y la Ley N° 20.949 sobre límite de carga manual de 25 kg (Ley del Saco).

Este informe presenta el diseño técnico completo de la solución y adjunta el código fuente ejecutable del monorepo en la carpeta codigo_fuente/ junto con la base de datos SQLite 3 (sql/dev.db) y el esquema objetivo de producción para PostgreSQL 16 (sql/schema_stageplan_pg16.sql). El documento se estructura en seis ejes: (1) planificación mediante Scrumban + PSP en 4 Sprints exactos de 14 días (56 días calendario, 180 horas planificadas vs. 183 horas reales registradas en bitácora PSP, 20 tareas con cálculo de holguras CPM y tablero Kanban con límite WIP = 1); (2) arquitectura bajo el paradigma 4+1 (ISO/IEC/IEEE 42010:2022) con análisis comparativo de tecnologías y dimensionamiento operativo de servidor VPS Ubuntu 24.04 LTS (RPO/RTO, PM2, TLS 1.3 y CI/CD); (3) diseño UX/UI en formato Studio Cockpit verificado en tres resoluciones reales (escritorio 1440×900, tablet 768×1024 y móvil 412×1180) y validado en 4 sesiones fechadas con usuarios reales (puntaje SUS = 87,5/100); (4) persistencia híbrida 3FN + JSON en SQLite 3 con índices de claves foráneas, 2 cálculos semilla físicamente coherentes (activo y pasivo) y ruta de migración en 2 etapas hacia PostgreSQL 16; (5) estándares de programación segura alineados con OWASP ASVS v4.0 Nivel 2, CWE y matriz de riesgo Probabilidad × Impacto; y (6) plan de pruebas con 81 pruebas unitarias en Vitest (96,95% de cobertura de líneas v8), pruebas de integración y seguridad HTTP ejecutadas contra la API real (PI-01, PI-02, PS-01, PS-02, PR-02) y auditoría real de dependencias con npm audit.


## DESARROLLO


### 1. Metodología de Desarrollo y Planificación


#### 1.1 Selección y justificación de la metodología de desarrollo

El proyecto es desarrollado por un único integrante (Mauricio Vega Castillo, Sección C1, Grupo G10) en colaboración con la contraparte de terreno DISTORSIONCL SPA. Por esta razón se seleccionó la metodología ágil híbrida Scrumban integrada con métricas reales de PSP (Personal Software Process). Un enfoque tradicional en Cascada impediría incorporar los ajustes levantados en terreno tras cada sesión con el operador FOH, mientras que Scrum puro exige roles separados (Scrum Master, Product Owner y equipo multifuncional) que no aplican a un desarrollador individual. Scrumban aporta cadencia fija mediante 4 Sprints exactos de 14 días (56 días totales del 01 de octubre al 25 de noviembre de 2026) y control de flujo en un tablero Kanban con límite estricto WIP = 1 en la columna 'In Progress', evitando la multitarea. A su vez, PSP aporta disciplina cuantitativa individual mediante registro de horas planificadas versus reales por fase y bitácora de defectos inyectados y removidos en compilación TypeScript, pruebas unitarias TDD y validación de interfaz.


#### 1.2 Cronograma de trabajo, hitos y estimación de recursos

Tabla 1. Estimación de recursos humanos, técnicos e infraestructura del proyecto.

Para garantizar coherencia matemática en el Método de la Ruta Crítica (CPM) con un único desarrollador bajo política WIP = 1, las tareas críticas se planifican en secuencia estricta sin solapamiento temporal (Holgura = 0 días). Las tareas de prioridad Should o de apoyo documental (T03, T06, T11 y T14) se ejecutan en ventanas paralelas con holgura positiva (2 a 3 días) y nunca bloquean el inicio de una tarea obligatoria Must Have.

Tabla 2. Cronograma CPM de 20 tareas (T01-T20) en 4 Sprints exactos de 14 días, con duración, predecesoras, holgura y ruta crítica.

Ruta Crítica CPM Verificada (Holgura = 0 días en todos sus nodos): T01 -> T02 -> T04 -> T05 -> T07 -> T08 -> T09 -> T10 -> T12 -> T13 -> T15 -> T16 -> T17 -> T18 -> T19 -> T20 (Duración exacta: 56 días calendario en 4 Sprints de 14 días). Se verifica que T07 (fin 24 Oct, holgura 0 d) gobierna el inicio de T08 (25 Oct), mientras T06 (fin 21 Oct) posee 3 días de holgura; asimismo, T15 (Must) depende únicamente de T13 (Must), sin ser bloqueada por T14 (Should).

Tabla 3. Registro cuantitativo PSP (Personal Software Process): Esfuerzo planificado vs. real y bitácora de defectos por fase.

Figura 1. Cronograma Scrumban + PSP (4 Sprints exactos de 14 días con flechas de dependencia CPM) y tablero Kanban con WIP = 1.


#### 1.3 Herramientas de gestión y seguimiento

El seguimiento de tareas se gestiona en Jira Software y el control de versiones en el repositorio público de GitHub https://github.com/MauricioVega01/stage-plan (rama main), utilizando Conventional Commits (feat, fix, test, docs). Además, para garantizar auditoría local completa sin depender de acceso externo, el paquete de entrega incluye el código fuente íntegro del monorepo en la carpeta codigo_fuente/ y la guía paso a paso README_VERIFICACION.md.


#### 1.4 Product Backlog priorizado (Historias de usuario y criterios de aceptación)

Tabla 4. Product Backlog priorizado por valor de seguridad y negocio (MoSCoW).


#### 1.5 Planificación del Sprint (Objetivo, duración y desglose de tareas)

Tabla 5. Planificación de los 4 Sprints exactos de 14 días (56 días totales) bajo Scrumban + PSP.


#### 1.6 Tablero Kanban (Estados y flujo de trabajo)

El tablero Kanban gestiona el flujo en cinco estados: [ Backlog (U3) ] -> [ Selected for Dev (WIP Max: 3) ] -> [ In Progress (WIP Max: 1) ] -> [ Testing / TDD (WIP Max: 2) ] -> [ Done (DoD 100%) ]. En estricto cumplimiento de la política WIP = 1 para un desarrollador individual, la columna 'In Progress' contiene exclusivamente una tarjeta activa a la vez (T20 al cierre del Sprint 4), mientras que la tarea T16 registra explícitamente la co-responsabilidad de validación con Amaro Artiaga (8 horas). El criterio Definition of Done (DoD) exige: (1) compilación limpia en TypeScript (tsc y vue-tsc con 0 errores); (2) 81/81 pruebas unitarias aprobadas en Vitest; (3) pruebas de integración HTTP 201/200/404/423 verificadas; y (4) inspección visual sin solapamientos en escritorio, tablet y móvil.


### 2. Arquitectura de la Solución - Paradigma 4+1 (ISO/IEC/IEEE 42010:2022)


#### 2.1 Requerimientos tecnológicos y de infraestructura del negocio

La selección de herramientas se fundamentó en un análisis comparativo frente a alternativas de la industria, priorizando la reutilización del motor matemático TypeScript entre cliente y servidor, el bajo consumo de memoria en VPS y la capacidad de operar en parcelas sin señal móvil.

Tabla 6. Análisis comparativo de tecnologías seleccionadas frente a alternativas y proyección productiva a Unidad 3.

Dimensionamiento y operación del VPS para Unidad 3: Para una concurrencia esperada de hasta 25 operadores simultáneos en pre-producción de eventos de fin de semana, el consumo medido de memoria es de ~450 MB para Ubuntu Server 24.04 LTS + Nginx, ~190 MB para 2 workers Node.js bajo PM2 y ~380 MB para PostgreSQL 16 (shared_buffers = 256 MB), totalizando ~1,02 GB de RAM (25,5% de los 4 GB disponibles, dejando ~3 GB de margen y caché de disco). La operación productiva contempla: (1) Certificados TLS 1.3 gestionados automáticamente con Certbot (Let's Encrypt) y renovación por timer systemd; (2) Firewall UFW con política deny incoming por defecto, habilitando únicamente TCP :443 (HTTPS) y SSH con clave pública; (3) Respaldos automatizados diarios mediante cron a las 03:00 AM ejecutando pg_dump comprimido con envío a Object Storage S3 externo y retención de 14 días, garantizando un RPO (Recovery Point Objective) de 24 horas y un RTO (Recovery Time Objective) de 2 horas; y (4) Pipeline CI/CD en GitHub Actions que ejecuta tsc, las 81 pruebas unitarias de Vitest, npm audit y vite build en cada push a main antes de autorizar el despliegue.


#### 2.2 Vista de Escenarios: Caso de Uso Cero (Sistema general)

El Caso de Uso Cero (CU-00: Planificación Logística Integral) articula a los tres actores del sistema con códigos de rol unificados: Operador FOH / DJ (OPERADOR_FOH), Chofer / Bodeguero (INVITADO_CHOFER) y Administrador (ADMINISTRADOR). Siguiendo estrictamente la notación UML 2.5, las relaciones <<include>> parten desde el caso base CU-00 hacia los subcasos obligatorios (CU-01 Autenticación JWT y Anti-IDOR, CU-02 Recinto y D.S. N° 38, CU-03 Ruteo SEC RIC 10 y Postes Guía, CU-05 Iluminación DMX y Cables, CU-08 PDF Dual-Page, Arriendo y Carga), mientras que las relaciones <<extend>> apuntan desde los casos opcionales/condicionales (CU-04 Lotes Pasivos + Rack de Potencias + Speakon, CU-06 Plano Blueprint + Simulador Pioneer DJM, CU-07 Historial y Enlaces Compartidos) hacia el caso base CU-00. El actor Administrador se asocia tanto a CU-01 (auditoría de bloqueos HTTP 423) como a CU-07 (auditoría de historial y revocación de enlaces compartidos).

Figura 2. Vista de Escenarios (4+1): Diagrama UML 2.5 del Caso de Uso Cero (CU-00) con dirección formal de <<include>> y <<extend>>.

Tabla 7. Especificación formal de escenario para el Caso de Uso Crítico CU-03 (Ruteo Eléctrico SEC RIC N° 03/10 y Postes Guía).


#### 2.3 Vista Lógica: Diagrama de Clases

La Vista Lógica (Figura 3) modela las entidades persistentes del dominio y sus multiplicidades UML explícitas: Usuario (1) posee Recinto (0..*), Recinto (1) genera CalculoRider (0..*), y CalculoRider (1) se comparte mediante EnlaceCompartido (0..* con atributo tokenHashSha256). Las entidades de dominio se mantienen desacopladas de los servicios matemáticos puros de @stageplan/shared (CalculationEngine, ElectricalSECValidator con COPPER_RHO_20C = 0,0175, StageAcousticEngine con velocidad del sonido unificada en SOUND_SPEED_20C = 343,2 m/s a 20 °C, LightingDmxCalculator, DjSetupAndGainSimulator y LogisticsAndRentalService), dejando la exportación gráfica PNG 300 DPI exclusivamente en la capa de interfaz (LayoutSvg2D.vue).

Figura 3. Vista Lógica (4+1): Diagrama de Clases UML con entidad EnlaceCompartido, multiplicidades y separación dominio/UI.


#### 2.4 Vista de Desarrollo: Diagrama de Componentes

La Vista de Desarrollo (Figura 4) aplica estereotipos UML 2.5 (<<subsystem>>, <<component>>, <<interface>>, <<testSuite>>) sobre los tres paquetes del monorepo npm workspaces: @stageplan/frontend consume las interfaces provistas IZodSchemas e ICalcEngine de @stageplan/shared; y @stageplan/backend expone IRestControllers respaldado por SecurityMiddlewares y PrismaPersistence.

Figura 4. Vista de Desarrollo (4+1): Diagrama UML de Componentes, Subsistemas e Interfaces del Monorepo.


#### 2.5 Vista de Procesos: Diagramas de Procesos de Negocio (BPMN)

Siguiendo el modelo de Kruchten, la Vista de Procesos (Figura 5) representa tanto el flujo de validación como la concurrencia y asincronía entre el hilo de interfaz (UI Thread / Event Loop), el motor de cálculo y los procesos de salida. El flujo inicia con la autenticación JWT (o sesión local offline), pasa por la compuerta exclusiva XOR de validación Zod (que desvía entradas inválidas hacia la rama de error HTTP 400 Bad Request), ejecuta el motor reactivo en menos de 1 ms, evalúa la compuerta normativa SEC (ΔV <= 3% y Zeq >= 3,2 Ω) y, una vez aprobado, abre una compuerta paralela AND (+) con dos ramas independientes: la Rama 5B genera localmente en el navegador el plano CAD 2D y el PDF Dual-Page sin requerir conexión a Internet, mientras que la Rama 5A ejecuta en paralelo la transacción asíncrona ACID hacia SQLite/Prisma cuando existe conectividad con la API.

Figura 5. Vista de Procesos (4+1): Diagrama BPMN 2.0 con autenticación, rama de error HTTP 400 y bifurcación paralela Offline/API.


#### 2.6 Vista Física y de Despliegue

La Vista Física (Figura 6) modela exclusivamente nodos de ejecución reales y artefactos desplegados: la librería @stageplan/shared no se representa como un nodo físico externo, sino empaquetada dentro del bundle estático del navegador y dentro del proceso Node.js v24 (:3000). El diagrama contrasta el entorno PoC local de Unidad 2 (SQLite 3 dev.db) con el nodo VPS Ubuntu Server 24.04 LTS de Unidad 3 (Nginx :443 TLS 1.3 + Certbot, firewall UFW, PM2 + systemd, PostgreSQL 16 :5432, respaldos pg_dump con RPO 24 h / RTO 2 h y pipeline GitHub Actions).

Figura 6. Vista Física y de Despliegue (4+1): Nodos cliente/servidor, empaquetado de shared y operación en VPS Ubuntu 24.04 LTS.


### 3. Diseño de Experiencia e Interfaz de Usuario (UX/UI)


#### 3.1 Definición de perfiles de usuario (User Personas)

Tabla 8. Perfiles de usuario (User Personas) vinculados a los roles del sistema en DISTORSIONCL SPA.


#### 3.2 Lista priorizada de funcionalidades clave

Funcionalidades priorizadas bajo MoSCoW: (1) Must Have: Login JWT con bloqueo HTTP 423 y filtro Anti-IDOR; configuración geométrica del recinto con parámetros explícitos del D.S. N° 38 MMA (distancia a vivienda vecina y límite legal 45 dBA nocturno / 60 dBA diurno); constructor híbrido de lotes activos y pasivos con selector de cableado Speakon (canales independientes 8 Ω vs. link paralelo 4 Ω), dimensionamiento de rack de potencias, desglose explícito de conversión de Watts RMS a demanda eléctrica continua AC 220V y resumen de iluminación DMX512; plano vectorial 2D con selector de 5 capas, escenario, retardos Haas coherentes (+27,5 ms) y Postes Guía SEC RIC 10; y reporte final con recomendación realista de transporte (Furgón Cerrado / Camioneta Pick-Up), cotizador CLP y botón único de descarga PDF Dual-Page offline. (2) Should Have: Simulador interactivo Pioneer DJM (17 LEDs verticales y Low Kill) y simulador Plan B de contingencia. (3) Could Have: Copia de ficha técnica para WhatsApp en 1 clic y enlaces compartidos con hash SHA-256. (4) Won't Have: Procesamiento de audio DSP en vivo.


#### 3.3 Arquitectura de la información y jerarquía de contenidos

La interfaz aplica el patrón Studio Cockpit: en escritorio (1440×900 px) organiza el trabajo en una grilla de 3 columnas sin barras de desplazamiento anidadas; en tablet (768×1024 px) reorganiza los paneles en 2 columnas con previsualización completa del plano CAD; y en smartphone de terreno (412×1180 px) despliega un flujo vertical único y continuo (overflow-y-auto) donde el plano 2D, el checklist de carga completo (con ajuste de línea break-words, sin textos truncados) y el total de arriendo ($425.000 CLP) son 100% visibles. En la ruta /auth la cabecera oculta los indicadores de sesión activa y el formulario no expone selectores de rol editables ni contraseñas en texto plano. Las alertas críticas de sobrecarga ('RIESGO CORTE / SOBRECARGA SEC') se destacan en color rojo de alta visibilidad (#DC2626 / bg-red-950) conforme al semáforo normativo.


#### 3.4 Mapa del sitio / Diagrama de navegación

Figura 7. Mapa de navegación Cockpit (5 rutas Vue Router), coherencia física entre vistas y adaptabilidad en 3 viewports.


#### 3.5 Prototipado de la solución (Mockups y prototipo funcional)

El prototipo funcional interactivo se entrega completo y ejecutable en la carpeta codigo_fuente/ del paquete (iniciar con npm run dev). Las Figuras 8 a 12 exhiben las capturas reales tomadas directamente desde el motor de renderizado Chromium sobre la aplicación compilada en escritorio (1440×900), tablet (768×1024) y móvil (412×1180):

Figura 8. Mosaico funcional verificado (P01-P06): Login limpio sin sesión previa, Recinto con D.S. 38 (45 dBA), Equipos con Speakon/DMX y alerta roja SEC, Simulador DJM completo, Plano 2D con 5 capas y Postes Guía RIC 10, y Reporte con Furgón/Pick-Up.

Figura 9. Captura real Vista 3 (/plano-2d, 1440×900): Plano 2D con barra selectora de 5 capas, Tablero 220V SEC, Cabina DJ, Cluster Central de Subs, Postes Guía 1 y 2 (RIC 10) y Zona Delay 1 unificada en +27,5 ms.

Figura 10. Captura real Vista 3 (/plano-2d?modal=djm, 1440×900): Modal Pioneer DJM íntegro sin recortes inferiores, mostrando vúmetros de 17 LEDs, Low Kill y botones de prueba.

Figura 11. Captura real en viewport Tablet (768×1024 px) de Vista 4 (/reporte), verificando disposición adaptativa de 2 columnas, checklist íntegro y plano CAD 2D.

Figura 12. Captura real en viewport Móvil de Vista 4 (/reporte), sin contenedores de scroll anidados, con Total Estimado ($425.000), Plano CAD 2D y checklist completo.

Tabla 9. Protocolo y registro verificable de retroalimentación con usuarios reales de DISTORSIONCL SPA (4 sesiones fechadas).


### 4. Modelo y Administración de Base de Datos


#### 4.1 Selección y justificación del modelo de datos (Estructurado y No Estructurado)

El sistema utiliza un modelo de datos híbrido que combina la Tercera Forma Normal (3FN) para las entidades de identidad, control de acceso y propiedad (usuarios, recintos, calculos_rider y enlaces_compartidos) con columnas semi-estructuradas JSON (en SQLite 3 para la PoC portable de Unidad 2) y JSONB indexado con GIN (en PostgreSQL 16 para el despliegue productivo de Unidad 3). Esta decisión evita la rigidez de crear decenas de tablas puente cuando un rider varía entre sistemas activos, pasivos e iluminación DMX, conservando al mismo tiempo integridad referencial ACID con claves foráneas ON DELETE CASCADE e índices explícitos de búsqueda.

Justificación de normalización 3FN y columna usuario_id en tablas hijas: En las tablas calculos_rider y enlaces_compartidos se incluye la clave foránea usuario_id además de recinto_id / calculo_rider_id. Esta decisión de diseño responde al patrón de seguridad Anti-IDOR de consulta en O(1), permitiendo verificar la propiedad del registro directamente en el índice idx_calculos_usuario_id sin requerir un JOIN adicional en cada petición HTTP. La consistencia transitiva (que calculos_rider.usuario_id coincida siempre con recintos.usuario_id) se garantiza transaccionalmente en CalculationController.calculateAndSave, donde el recinto se recupera primero filtrando por { id: venueId, ownerId: req.user.id } antes de insertar el cálculo con ese mismo ownerId.

Ruta realista de migración Prisma ORM hacia PostgreSQL 16 en 2 etapas: Es importante precisar con rigor técnico que el archivo sql/dev.db (4 tablas núcleo en español) y el script sql/schema_stageplan_pg16.sql (12 tablas extendidas para Unidad 3) representan dos fases evolutivas del proyecto. Por ello, la transición hacia PostgreSQL 16 se planifica en dos etapas claramente diferenciadas: (Etapa 1 - Migración directa del núcleo actual) cambiar provider = 'postgresql' y DATABASE_URL en schema.prisma manteniendo las 4 tablas actuales mapeadas con @@map, lo cual permite levantar la API actual sobre PostgreSQL sin modificar los controladores existentes; y (Etapa 2 - Expansión productiva en Unidad 3) ejecutar el DDL extendido schema_stageplan_pg16.sql de 12 tablas (incorporando roles, equipment_catalog, equipment_lots, electrical_circuits, lighting_fixtures, audio_routes, audit_logs y user_feedback), declarar los 8 modelos satélites adicionales en schema.prisma y refactorizar los controladores REST para persistir el desglose relacional junto al snapshot JSONB.


#### 4.2 Diseño estructural del modelo (DER 3FN y documentos JSON)

Figura 13. Diagrama Entidad-Relación (DER): 4 tablas 3FN con índices FK y 2 semillas coherentes en dev.db, y ruta de migración en 2 etapas a PostgreSQL 16.

Tabla 10. Diccionario de datos de las 4 tablas 3FN e índices implementados en SQLite 3 (dev.db) y Prisma ORM.

Coherencia física de los registros semilla en dev.db: La base de datos entregada incluye dos cálculos verificables que cubren ambas topologías de audio sin contradicciones físicas: (1) calc_curacavi_001 (sistema 100% ACTIVE en Parcela Curacaví: 2 Tops activos de 500 W + 2 Subs activos de 800 W = 2.600 W exactos, 0 cables Speakon, temperatura operativa del conductor de 20 °C con rho = 0,0175 Ohm*mm2/m, distancia de 45 m y sección recomendada de 4,0 mm2 con caída ΔV = 5,58 V equivalente a 2,54% <= 3,0% SEC); y (2) calc_bellavista_002 (sistema 100% PASSIVE en Club Bellavista: 2 Tops pasivos de 400 W + 2 Subs pasivos de 800 W = 2.400 W, 4 cables Speakon NL4 con impedancia equivalente Zeq = 4,0 Ohm >= 3,2 Ohm segura, distancia de 15 m y sección de 2,5 mm2 con ΔV = 1,25%).

Documento JSON verificable en calculos_rider.resultados_calculados para calc_curacavi_001 (sistema 100% ACTIVO, 2.600 W a 20 °C):


#### 4.3 Estrategias de integración, consultas integradas y sincronización de datos

Asimismo, el script sql/schema_stageplan_pg16.sql fue validado sintácticamente para PostgreSQL 16: utiliza los mismos códigos de rol ('OPERADOR_FOH', 'ADMINISTRADOR', 'INVITADO_CHOFER'), permite registrar circuitos con caída de tensión > 3% o impedancia < 3,2 Ω marcándolos con sec_compliant = false o is_protect_alert = true, y corrige el trigger PL/pgSQL fn_validate_sec_and_impedance() usando marcadores % válidos en RAISE EXCEPTION.

Consulta SQL + json_extract verificada sobre el archivo físico dev.db:


### 5. Estándares de Programación Segura


#### 5.1 Matriz de roles, perfiles de usuario, privilegios y responsabilidades

El modelo de control de acceso unifica los tres identificadores de rol en la base de datos SQLite (dev.db), en el esquema Prisma (schema.prisma) y en el DDL de PostgreSQL 16 (schema_stageplan_pg16.sql): OPERADOR_FOH, ADMINISTRADOR e INVITADO_CHOFER. La Tabla 11 detalla los privilegios de cada rol bajo el principio de mínimo privilegio (OWASP ASVS v4.0 Sección V4).

Tabla 11. Matriz RBAC con identificadores de rol unificados (OPERADOR_FOH, ADMINISTRADOR, INVITADO_CHOFER) y control Anti-IDOR.


#### 5.2 Lineamientos y estándares de codificación segura

Los controles de seguridad del código fuente se diseñaron aplicando el estándar OWASP Application Security Verification Standard (ASVS v4.0.3 Nivel 2) y la taxonomía CWE (Common Weakness Enumeration):

a. Validación positiva en frontera (OWASP ASVS V5 / CWE-20 / CWE-89)

Todo payload entrante se valida con esquemas estrictos de Zod (RegisterSchema, LoginSchema, VenueSchema y RiderSchema) antes de invocar controladores o Prisma ORM. Las consultas a SQLite y PostgreSQL son 100% parametrizadas por el motor de Prisma, neutralizando inyecciones SQL (CWE-89), mientras que Vue 3 escapa automáticamente toda interpolación en plantillas sin usar directivas v-html, previniendo Cross-Site Scripting (CWE-79).

b. Autenticación robusta y defensa ante fuerza bruta (OWASP ASVS V2 / CWE-307 / CWE-522)

Las contraseñas se almacenan únicamente como hashes bcrypt con factor de costo 12 (CWE-522). El endpoint /api/auth/login combina dos barreras complementarias contra ataques de fuerza bruta (CWE-307): un limitador por IP (loginLimiter: máx. 10 solicitudes cada 15 min, HTTP 429) y un contador por cuenta (intentos_fallidos en la tabla usuarios) que al quinto intento fallido consecutivo bloquea la cuenta por 15 minutos devolviendo HTTP 423 Locked. Esta doble capa mitiga también el riesgo de denegación de servicio sobre cuentas legítimas (Account Lockout DoS), pues un atacante externo es frenado por el rate-limit de IP antes de poder bloquear masivamente cuentas del sistema.

c. Autorización Anti-IDOR y gestión de sesiones (OWASP ASVS V3 y V4 / CWE-639)

En VenueController y CalculationController cada consulta Prisma incluye obligatoriamente la cláusula where: { id, ownerId: req.user.id }. Cuando un usuario autenticado intenta acceder o calcular sobre el UUID de otro operador, el servidor retorna HTTP 404 Not Found en lugar de HTTP 403 Forbidden, impidiendo la enumeración de identificadores (CWE-639). Respecto a la persistencia de sesión en el navegador, en la PoC local de Unidad 2 se utiliza localStorage para permitir funcionamiento desconectado en terreno; reconociendo que localStorage sería vulnerable a exfiltración o manipulación si existiera un vector XSS, el backend jamás confía en totales ni calibres enviados por el cliente (recalcula todo con @stageplan/shared en CalculationController), aplica Content Security Policy (CSP) mediante Helmet y proyecta para Unidad 3 el traslado del JWT a cookies HttpOnly, Secure y SameSite=Strict acompañadas de token CSRF.

d. Manejo seguro de errores y gestión de secretos (OWASP ASVS V7 y V8 / CWE-209 / CWE-798)

El middleware errorHandler.ts captura cualquier excepción de Zod, Prisma (P2002, P2003, P2025) o fallo inesperado y devuelve un objeto JSON genérico ({ error: 'Ha ocurrido un error interno en el servidor.', code: 'INTERNAL_SERVER_ERROR' }) sin incluir jamás la propiedad err.stack ni rutas de archivos internos en la respuesta HTTP (CWE-209). Los secretos (JWT_SECRET y la clave de cifrado para pgcrypto en Unidad 3) se inyectan exclusivamente por variables de entorno (CWE-798), abortando el arranque con process.exit(1) si JWT_SECRET no está definido en producción. Asimismo, en la tabla enlaces_compartidos el campo token almacena únicamente el hash SHA-256 del enlace (y no el token en claro), evitando exposición de enlaces activos ante una lectura no autorizada de respaldos.

Tabla 12. Matriz de Riesgos de Seguridad (Probabilidad × Impacto), mapeo OWASP Top 10 (2021) / CWE y controles verificados.


### 6. Plan de Pruebas y Aseguramiento de la Calidad


#### 6.1 Estrategia general de pruebas y buenas prácticas

El aseguramiento de calidad abarca cuatro niveles ejecutados y verificados en esta entrega: (1) Pruebas unitarias automatizadas bajo TDD con Vitest v3.2.7 e instrumentación de cobertura real con @vitest/coverage-v8 sobre los 12 archivos de @stageplan/shared; (2) Pruebas reales de integración y seguridad HTTP extremo a extremo (E2E) ejecutadas contra el servidor Express/Prisma conectado a sql/dev.db; (3) Auditoría real de vulnerabilidades de dependencias con npm audit; y (4) Pruebas funcionales y de usabilidad en 3 viewports (1440 px, 768 px y 412 px) junto a los usuarios de DISTORSIONCL SPA.

Tabla 13. Herramientas ejecutadas en el plan de pruebas y métricas reales obtenidas.


#### 6.2 Alcance de tipos de pruebas (Unitarias, Funcionales, Integración y Usabilidad)

Tabla 14. Matriz de 20 casos de prueba ejecutados y verificados (Unitarias, Funcionales, Integración HTTP, Seguridad, Rendimiento y Usabilidad).


#### 6.3 Diseño detallado de prueba crítica (Seguridad y Rendimiento)

A continuación se presenta la salida real de cobertura de código obtenida con Vitest + @vitest/coverage-v8 (96,95% de líneas cubiertas, 100% de funciones y 81,50% de ramas lógicas en @stageplan/shared), seguida por el registro de ejecución de las pruebas HTTP de integración, seguridad Anti-IDOR, bloqueo HTTP 423 y latencia PR-02:

Evidencia 1: Ejecución real de las 81 pruebas unitarias y reporte de cobertura v8 (npx vitest run --coverage):

Evidencia 2: Resultados reales medidos en pruebas de integración, seguridad (Anti-IDOR / HTTP 423) y latencia HTTP (e2e_results.json):


#### 6.4 Mitigación de riesgos y alineación con el estándar OWASP Top 10

Se ejecutó la auditoría real de composición de software (SCA) mediante el comando npm audit --json sobre los 507 paquetes instalados en el monorepo (212 dependencias de producción y 281 de desarrollo). El análisis confirma 0 vulnerabilidades en el núcleo de cálculo @stageplan/shared y en Zod, registrando 15 avisos en dependencias transitivas de herramientas de desarrollo/empaquetado (0 bajas, 8 moderadas, 3 altas y 4 críticas asociadas a esbuild/vite/prisma CLI en entorno local). Como medida de mitigación para el paso a producción en Unidad 3 (OWASP A06), la imagen de despliegue en el VPS instala exclusivamente artefactos compilados de producción (npm ci --omit=dev) y programa la actualización de las herramientas de construcción en el pipeline de GitHub Actions.


## CONCLUSIONES

1. Rigor normativo y físico en la pre-producción técnica: STAGE PLAN traduce los Pliegos Técnicos SEC RIC N° 03 y RIC N° 10, el Decreto Supremo N° 38 del MMA (límites reales de 45 dBA nocturno y 60 dBA diurno) y la Ley N° 20.949 (25 kg) en un flujo de cálculo verificable que elimina las contradicciones entre potencia RMS, demanda eléctrica continua AC 220V, impedancia pasiva Speakon y retardos acústicos Haas.

2. Planificación Scrumban + PSP consistente con un único desarrollador: La organización del trabajo en 4 Sprints exactos de 14 días (56 días totales) con una ruta crítica CPM sin solapamientos (Holgura = 0 días en las 16 tareas críticas), límite WIP = 1 en el tablero Kanban y registro real de esfuerzo (180 h planificadas vs. 183 h reales) y remoción temprana de 14 defectos demostró ser adecuada para mantener trazabilidad y control de calidad.

3. Arquitectura 4+1 y persistencia híbrida auditable: La separación entre las cinco vistas de Kruchten, la base de datos SQLite 3 (dev.db) con índices de claves foráneas y dos eventos semilla coherentes (activo de 2.600 W a 20 °C y pasivo de 2.400 W con 4 cables Speakon) y el esquema PostgreSQL 16 depurado permiten auditar localmente la prueba de concepto hoy y ejecutar una migración ordenada en dos etapas durante la Unidad 3.

4. Calidad y seguridad demostradas empíricamente: Con 81 pruebas unitarias aprobadas (96,95% de cobertura de líneas v8), pruebas HTTP reales de integración y seguridad (HTTP 201, Anti-IDOR HTTP 404, bloqueo HTTP 423 al quinto intento y latencia p95 de 25,07 ms), validación en tres viewports (1440 px, 768 px y 412 px) y un puntaje SUS de 87,5/100 junto a DISTORSIONCL SPA, el diseño queda completamente verificado para su fase final de despliegue.


## REFERENCIAS BIBLIOGRÁFICAS

• Beck, K. (2003). Test-Driven Development: By Example. Addison-Wesley Professional.

• Biblioteca del Congreso Nacional de Chile (BCN). (1999). Ley N° 19.628: Sobre protección de la vida privada (y modificación Ley N° 21.719).

• Biblioteca del Congreso Nacional de Chile (BCN). (2016). Ley N° 20.949: Modifica el Código del Trabajo para reducir el peso de las cargas de manipulación manual (Ley del Saco).

• Davis, D., & Patronis, E. (2012). Sound System Engineering (4th ed.). Focal Press.

• Humphrey, W. S. (2005). PSP: A Self-Improvement Process for Software Engineers. Addison-Wesley Professional.

• International Organization for Standardization. (2022). Systems and software engineering: Architecture description (ISO/IEC/IEEE Standard No. 42010:2022).

• Kruchten, P. (1995). Architectural Blueprints: The '4+1' View Model of Software Architecture. IEEE Software, 12(6), 42-50.

• Ministerio del Medio Ambiente (Chile). (2011). Decreto Supremo N° 38: Norma de emisión de ruidos generados por fuentes que indica.

• OWASP Foundation. (2021). OWASP Application Security Verification Standard (ASVS) v4.0.3 & OWASP Top 10:2021. https://owasp.org/

• Superintendencia de Electricidad y Combustibles (SEC). (2020). Pliegos Técnicos Normativos RIC N° 03 (Alimentadores) y RIC N° 10 (Instalaciones de Uso General). Resolución Exenta N° 33.877.

• W3C. (2018). Web Content Accessibility Guidelines (WCAG) 2.1 Level AA. https://www.w3.org/TR/WCAG21/


## ANEXOS


### Anexo A. Actividades Formativas de la Unidad 2 (Brainstorming y Matriz de Priorización)

Tabla 15. Parte 1 (Guía ABPRO U2): Brainstorming categorizado de mejoras técnicas levantadas para DISTORSIONCL SPA.

Tabla 16. Parte 2 (Guía ABPRO U2): Matriz de priorización ponderada (Impacto 40%, Viabilidad 30%, Urgencia Normativa 30%).


### Anexo B. Estructura del Monorepo y Modelos Prisma Implementados

Contenido verificable del paquete de entrega y estructura real del monorepo:
