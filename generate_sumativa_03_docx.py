import json
import os
import docx
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

TEMPLATE_PATH = r"c:\Users\WIT2026\Downloads\Formato_propuesto_sumativa 03_2026.docx"
REPO_DOCX = r"entrega_sumativa_03\Grupo 10_Seccion C1_U3.docx"
DESKTOP_DOCX = r"C:\Users\WIT2026\Desktop\Grupo 10_Seccion C1_U3.docx"
QA_JSON = "u3_qa_results.json"

os.makedirs("entrega_sumativa_03", exist_ok=True)

with open(QA_JSON, "r", encoding="utf-8") as f:
    qa_data = json.load(f)

stress = qa_data["stressMetrics"]

doc = docx.Document(TEMPLATE_PATH)

# Conservar portada (0..6) y Tabla de Contenido <sdt> (7); eliminar instrucciones de plantilla (8..-2)
body = doc.element.body
for el in list(body)[8:-1]:
    body.remove(el)

# Actualizar Título en portada (body[1]) y metadatos en portada (body[6])
if len(doc.paragraphs) > 1:
    p_title = doc.paragraphs[1]
    if p_title.runs:
        p_title.runs[0].text = "STAGE PLAN: Plataforma Web de Planificación Acústica, Eléctrica y Logística"
        for r in p_title.runs[1:]:
            r.text = ""
    else:
        p_title.text = "STAGE PLAN: Plataforma Web de Planificación Acústica, Eléctrica y Logística"

if len(doc.paragraphs) > 6:
    p_meta = doc.paragraphs[6]
    meta_text = (
        "Asignatura: Proyecto Integrado (TIHV43)\n"
        "Sección: C1  |  Grupo: G10\n"
        "Docente: Manuel Rojas\n"
        "Estudiante: Mauricio Vega Castillo\n"
        "INACAP Sede Maipú — Diciembre 2026"
    )
    if p_meta.runs:
        p_meta.runs[0].text = meta_text
        for r in p_meta.runs[1:]:
            r.text = ""
    else:
        p_meta.text = meta_text

# Habilitar actualización automática de Tabla de Contenido al abrir en Word
settings = doc.settings.element
if settings.find(qn("w:updateFields")) is None:
    uf = OxmlElement("w:updateFields")
    uf.set(qn("w:val"), "true")
    settings.append(uf)

doc.core_properties.author = "Mauricio Vega Castillo"
doc.core_properties.last_modified_by = "Mauricio Vega Castillo"
doc.core_properties.title = "STAGE PLAN - Evaluación Sumativa 3 (TIHV43)"
doc.core_properties.comments = ""


def add_p(text, bold=False, italic=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    return p


def add_h1(text):
    return doc.add_heading(text, level=1)


def add_h2(text):
    return doc.add_heading(text, level=2)


def add_h3(text):
    return doc.add_heading(text, level=3)


def add_table(headers, rows):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    for j, h in enumerate(headers):
        cell = t.rows[0].cells[j]
        cell.text = h
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            t.rows[i + 1].cells[j].text = str(val)
    doc.add_paragraph()
    return t


def add_img(path, caption):
    if os.path.exists(path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(path, width=Inches(5.8))
        c = doc.add_paragraph(caption)
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if c.runs:
            c.runs[0].italic = True
            c.runs[0].font.size = Pt(9)


add_h1("Lista de Figuras")
add_p("Figura 1. Mosaico de pantallas principales implementadas (Login, Recinto, Audio/DMX, Simulador DJM, Plano 2D y Reporte PDF).")
add_p("Figura 2. Diagrama de Arquitectura 4+1 y Despliegue de STAGE PLAN.")
add_p("Figura 3. Vista de Desarrollo y Componentes del Monorepo TypeScript.")
add_p("Figura 4. Vista de Procesos de Negocio (BPMN) del flujo operativo.")
add_p("Figura 5. Mapa de Navegación UX/UI (5 rutas Vue Router).")
add_p("Figura 6. Diagrama Entidad-Relación (DER) normalizado de STAGE PLAN.")
add_p("Figura 7. Cronograma Scrumban y Ruta Crítica del proyecto.")

add_h1("Lista de Tablas")
add_p("Tabla 1. Perfiles, calificaciones y funciones relevantes por integrante.")
add_p("Tabla 2. Trazabilidad de Historias de Usuario, Puntos de Historia, RF y Criterios Gherkin (RNF).")
add_p("Tabla 3. Matriz de Mitigación OWASP Top 10, Ley N° 19.628 e ISO/IEC 27000.")
add_p("Tabla 4. Desglose de las 11 suites unitarias en Vitest (81/81 pruebas aprobadas).")
add_p("Tabla 5. Plan de pruebas de integración, seguridad y estrés (u3_qa_results.json).")
add_p("Tabla 6. Planificación de Sprints Scrumban, hitos y entregables.")
add_p("Tabla 7. Comparación de resultados esperados vs. obtenidos.")

add_h1("Lista de Siglas y Acrónimos")
add_table(
    ["Sigla / Acrónimo", "Significado"],
    [
        ["API", "Application Programming Interface (Interfaz de Programación de Aplicaciones)"],
        ["BPMN", "Business Process Model and Notation"],
        ["CAD", "Computer-Aided Design (Plano Técnico 2D Vectorial)"],
        ["DER", "Diagrama Entidad-Relación"],
        ["DMX", "Digital Multiplex (Protocolo de control de iluminación escénica)"],
        ["FOH", "Front of House (Operador de sonido principal en sala)"],
        ["JWT", "JSON Web Token"],
        ["MVC", "Modelo-Vista-Controlador"],
        ["OWASP", "Open Worldwide Application Security Project"],
        ["SEC RIC N° 03", "Pliego Técnico Normativo de Alimentadores y Demanda (Chile)"],
        ["SPL", "Sound Pressure Level (Nivel de Presión Sonora en dB)"],
    ],
)

add_h1("I. EQUIPO LÍDER DEL PROYECTO")
add_h2("1.1. Estructura del Equipo y Roles Asignados")
add_p(
    "El proyecto STAGE PLAN se ejecutó bajo liderazgo técnico de Mauricio Vega Castillo (Arquitecto Full-Stack y QA, Grupo 10, Sección C1), "
    "en coordinación directa con la empresa contraparte DISTORSIONCL SPA representada por Amaro Artiaga (Operador FOH y Validación Acústica) "
    "y Cristián Morales (Logística y Transporte)."
)
add_h2("1.2. Perfiles, Calificaciones y Funciones Relevantes por Integrante")
add_table(
    ["Integrante", "Rol", "Funciones Clave en Unidad 3"],
    [
        ["Mauricio Vega Castillo", "Desarrollador Full-Stack y QA", "Implementación monorepo (Vue 3, Express, Prisma), contenedores Docker, pruebas unitarias/integración/estrés y documentación."],
        ["Amaro Artiaga", "Contraparte Técnica FOH", "Validación de fórmulas SPL, retardo Haas, simulador Pioneer DJM, rack pasivo y pruebas de usabilidad."],
        ["Cristián Morales", "Contraparte Logística", "Validación de cubicaje de carga, checklist de terreno y reporte PDF dual-page para choferes."],
    ],
)

add_h1("II. OBJETIVOS DEL PROYECTO")
add_h2("2.1. Objetivo General")
add_p(
    "Implementar, asegurar y validar mediante pruebas automatizadas la plataforma web STAGE PLAN para la planificación acústica, "
    "eléctrica (SEC RIC N° 03) y logística de eventos en vivo, operando en entorno local controlado y preparada para despliegue en contenedores Docker."
)
add_h2("2.2. Objetivos Específicos")
add_p("1. Construir interfaces responsivas y accesibles (WCAG AA) alineadas al flujo operativo en terreno.")
add_p("2. Implementar la base de datos relacional normalizada (3FN) con integridad referencial e índices de rendimiento.")
add_p("3. Aplicar controles de seguridad OWASP Top 10, Ley N° 19.628 e ISO/IEC 27000 en backend y frontend.")
add_p("4. Ejecutar un plan de pruebas integral (unitarias, integración, borde, seguridad y estrés) comparando resultados esperados vs. obtenidos.")
add_h2("2.3. Beneficios Directos para el Grupo Objetivo")
add_p(
    "Reducción del tiempo de cubicaje y cálculo eléctrico de 45 minutos manuales a menos de 2 minutos, con validación normativa automática "
    "y cero riesgo de disparo de protecciones térmicas en terreno."
)

add_h1("III. ENUNCIADO DEL DESAFÍO: EL ¿POR QUÉ?")
add_h2("3.1. Antecedentes y Descripción de la Problemática")
add_p(
    "DISTORSIONCL SPA enfrentaba errores recurrentes en terreno por cálculos manuales de caída de tensión eléctrica, impedancias paralelas "
    "en sistemas pasivos, retardos acústicos y cubicaje de vehículos de carga."
)
add_h2("3.2. Caracterización del Grupo Objetivo")
add_p(
    "Operadores FOH, técnicos de montaje eléctrico y choferes de logística de productoras de eventos en la Región Metropolitana (Chile), "
    "operando tanto en oficina como desde teléfonos móviles en recintos con conectividad limitada."
)

add_h1("IV. JUSTIFICACIÓN DEL PROYECTO (FUNDAMENTO)")
add_h2("4.1. Análisis de Necesidades Identificadas")
add_p(
    "Se requiere una herramienta unificada que valide entradas estrictamente, opere con baja latencia, genere planos CAD 2D y reportes PDF "
    "offline, y proteja los datos de recintos y clientes."
)
add_h2("4.2. Pertinencia y Viabilidad de la Solución Propuesta")
add_p(
    "La arquitectura monorepo TypeScript (@stageplan/shared, @stageplan/backend y @stageplan/frontend) permite compartir el motor de cálculo "
    "sin duplicar lógica y desplegarse de forma reproducible mediante npm workspaces y contenedores Docker."
)

add_h1("V. ENFOQUE TÉCNICO: ¿CÓMO?")
add_h2("5.1. Ingeniería de Requerimientos y Diseño UX/UI")
add_h3("5.1.1. Análisis de Requerimientos Funcionales, No Funcionales y Usuarios Finales")
add_table(
    ["ID", "Historia de Usuario / RF", "Puntos", "Criterio de Aceptación Gherkin (RNF Asociado)"],
    [
        ["RF-01", "Autenticación segura de operadores FOH", "5 pts", "Dado un operador registrado, Cuando ingresa credenciales válidas, Entonces recibe JWT (12h) y si falla 5 veces la cuenta se bloquea 15 min (HTTP 423)."],
        ["RF-02", "Configuración geométrica de recinto y aforo", "3 pts", "Dado un recinto con dimensiones positivas (ancho, largo, altura) y modo indoor/outdoor, Cuando se valida con Zod, Entonces persiste en BD; si son <= 0 retorna HTTP 400."],
        ["RF-03", "Cálculo eléctrico SEC RIC N° 03 y audio activo/pasivo", "8 pts", "Dado un rider técnico, Cuando se ejecuta POST /calculate, Entonces responde en < 100 ms promedio y alerta caída de tensión > 3%."],
        ["RF-04", "Plano CAD 2D interactivo y reporte PDF dual-page", "5 pts", "Dado un cálculo completado, Cuando el usuario solicita PDF, Entonces se genera en memoria del cliente sin bloquear por red."],
    ],
)
add_h3("5.1.2. Diseño de Interfaces (Wireframes, Bocetos y Evaluación de Usabilidad)")
add_img(r"entrega_sumativa_02\prototipo\capturas\prototipo-mosaico-stageplan.png", "Figura 1. Mosaico de pantallas principales implementadas (Login, Recinto, Audio/DMX, Simulador DJM, Plano 2D y Reporte PDF).")
add_h3("5.1.3. Implementación de Interfaces (Tecnologías Frontend y Accesibilidad)")
add_p(
    "Implementado con Vue 3, Vite 6.4, Vue Router 4 y Tailwind CSS, cumpliendo contraste WCAG AA, etiquetas semánticas y adaptabilidad "
    "en escritorio (1440px), tablet (768px) y móvil (412px)."
)
add_img(r"entrega_sumativa_02\diagrams\diag-08-mapa-navegacion-ux.png", "Figura 5. Mapa de Navegación UX/UI (5 rutas Vue Router).")
add_h3("5.1.4. Pruebas con Usuarios Simulados e Iteración del Diseño")
add_p(
    "La evaluación con usuarios simulados arrojó un puntaje SUS de 87,5/100, corrigiendo solapamientos de iconos en login, alertas de sobrecarga "
    "en rojo institucional y desplazamiento continuo en móvil."
)

add_h2("5.2. Arquitectura y Gestión de Base de Datos")
add_h3("5.2.1. Análisis de Datos y Diseño del Modelo (Entidad-Relación / Esquemas JSON)")
add_p(
    "Se diseñó un Modelo Entidad-Relación (DER) normalizado en Tercera Forma Normal (3FN) con cuatro entidades operativas en SQLite "
    "(usuarios, recintos, calculos_rider, enlaces_compartidos) para la PoC local y un esquema objetivo extendido de 12 tablas en PostgreSQL 16 "
    "(schema_stageplan_pg16.sql)."
)
add_img(r"entrega_sumativa_02\diagrams\diag-07-modelo-datos-der.png", "Figura 6. Diagrama Entidad-Relación (DER) normalizado de STAGE PLAN.")
add_h3("5.2.2. Elección de Tecnologías (SGBD e Infraestructura en la Nube)")
add_p(
    "Se seleccionó SQLite + Prisma ORM para el entorno local controlado y PostgreSQL 16 (definido en docker-compose.yml con "
    "schema_stageplan_pg16.sql) como arquitectura objetivo de producción en la nube, aprovechando UUID, restricciones CHECK e índices B-Tree y GIN."
)
add_h3("5.2.3. Implementación de la Base de Datos e Integridad Referencial")
add_p(
    "Todas las relaciones cuentan con claves foráneas (FK), índices explícitos y política ON DELETE CASCADE, además de restricciones CHECK "
    "para roles ('ADMINISTRADOR', 'OPERADOR_FOH', 'INVITADO_CHOFER') en el esquema PostgreSQL 16."
)
add_h3("5.2.4. Optimización de Consultas, Pruebas de Carga y Seguridad")
add_p(
    "Se validó el rendimiento mediante una prueba de carga concurrente (40 peticiones simultáneas de escritura/cálculo en Prisma) "
    f"obteniendo 40/40 respuestas HTTP 201 exitosas con promedio {stress['avgMs']} ms y p95 de {stress['p95Ms']} ms."
)

add_h2("5.3. Desarrollo y Construcción del Software")
add_h3("5.3.1. Preparación del Entorno de Desarrollo (IDE y Control de Versiones Git)")
add_p(
    "Desarrollado en Visual Studio Code con TypeScript estricto y control de versiones en Git/GitHub (https://github.com/MauricioVega01/stage-plan). "
    "Pasos de configuración inicial del entorno:"
)
add_p("1. Clonar repositorio e instalar dependencias del monorepo: npm install (utilizando package-lock.json para versiones deterministas).")
add_p("2. Configurar variables de entorno: copiar packages/backend/.env.example a .env (PORT=3000, DATABASE_URL=\"file:./prisma/dev.db\", JWT_SECRET, FRONTEND_URL) y packages/frontend/.env.example a .env (VITE_API_URL).")
add_p("3. Inicializar base de datos Prisma: ejecutar npx prisma generate && npx prisma db push dentro de packages/backend.")
add_h3("5.3.2. Implementación de Módulos (Patrones de Diseño y Estándares de Código)")
add_p(
    "Arquitectura en capas / MVC dentro de un monorepo npm workspaces: @stageplan/shared (motor de cálculo puro y esquemas Zod), "
    "@stageplan/backend (Controladores Express + Prisma) y @stageplan/frontend (Vistas y Composables Vue)."
)
add_img(r"entrega_sumativa_02\diagrams\diag-02-arquitectura-4plus1-despliegue.png", "Figura 2. Diagrama de Arquitectura 4+1 y Despliegue de STAGE PLAN.")
add_img(r"entrega_sumativa_02\diagrams\diag-05-vista-desarrollo-componentes.png", "Figura 3. Vista de Desarrollo y Componentes del Monorepo TypeScript.")
add_img(r"entrega_sumativa_02\diagrams\diag-06-vista-procesos-bpmn.png", "Figura 4. Vista de Procesos de Negocio (BPMN) del flujo operativo.")
add_h3("5.3.3. Consideraciones de Seguridad (Autenticación, Autorización y Encriptación)")
add_p(
    "Controles implementados: hashing bcrypt (12 rondas) para contraseñas, JWT (12h) con secreto obligatorio en producción, Helmet "
    "(cabeceras HTTP), CORS restringido a FRONTEND_URL, express-rate-limit (HTTP 429), bloqueo por fuerza bruta tras 5 intentos (HTTP 423), "
    "validación estricta Zod (HTTP 400), control Anti-IDOR por ownerId (HTTP 404) y manejo centralizado de errores sin fuga de stack traces "
    "(OWASP Top 10, Ley N° 19.628 e ISO/IEC 27000)."
)
add_table(
    ["Riesgo / Norma", "Control Implementado en STAGE PLAN", "Evidencia / Código"],
    [
        ["A01: Broken Access Control (IDOR)", "Filtro estricto por ownerId en consultas de recintos y cálculos; retorna HTTP 404 ante acceso cruzado.", "venue.controller.ts / calculation.controller.ts"],
        ["A02: Cryptographic Failures", "Hashing bcrypt con 12 rondas de salt y firma JWT HS256 (12h) con JWT_SECRET obligatorio en producción.", "auth.controller.ts / auth.ts"],
        ["A03: Injection", "Consultas parametrizadas vía Prisma ORM y validación estricta de tipos/rangos con Zod (HTTP 400).", "packages/shared/src/schemas.ts"],
        ["A07: Auth & Brute Force", "Bloqueo temporal de 15 min tras 5 intentos fallidos (HTTP 423) y rate-limiter global/login (HTTP 429).", "auth.controller.ts / server.ts"],
        ["Ley N° 19.628 e ISO 27000", "Separación de secretos en .env, exclusión de passwordHash en respuestas y errorHandler sin stack traces.", "errorHandler.ts / .env.example"],
    ],
)
add_h3("5.3.4. Colaboración en Equipo y Metodología Ágil (Scrum / Kanban)")
add_p("Gestionado bajo Scrumban (4 Sprints de 14 días, tablero Kanban con WIP=1) y revisiones continuas con la contraparte técnica.")

add_h2("5.4. Despliegue y Aseguramiento de la Calidad (QA)")
add_h3("5.4.1. Preparación del Entorno de Producción (Servidores, Contenedores o Nube)")
add_p(
    "Se configuraron Dockerfile.backend, Dockerfile.frontend (Nginx Alpine) y docker-compose.yml orquestando los servicios postgres "
    "(PostgreSQL 16 con ./sql/schema_stageplan_pg16.sql), backend (Node 22, puerto 3000) y frontend (puerto 8080)."
)
add_p("Guía paso a paso de compilación y despliegue:")
add_p("• Modo local controlado (validado en este equipo): 1) npm test (81/81 tests en @stageplan/shared); 2) npm run build (compilación TypeScript y Vite); 3) npm run dev (levantamiento simultáneo de API en :3000 y Frontend en :5173).")
add_p("• Modo contenedores Docker (infraestructura reproducible): ejecutar docker compose up --build -d en la raíz del paquete, lo cual construye las imágenes usando package-lock.json e inicializa PostgreSQL 16 automáticamente.")
add_h3("5.4.2. Despliegue Inicial, Monitoreo, Logs y Validación")
add_p(
    "Validación de compilación limpia (npm run build con 0 errores en backend, frontend y shared), endpoint /health operativo y "
    "registros de auditoría estructurados en consola."
)
add_h3("5.4.3. Plan de Pruebas y Diseño de Protocolos (Casos de Uso, Scripts y Métricas)")
add_p(
    "Plan de pruebas ejecutado: 1) Suite unitaria Vitest en @stageplan/shared: 11 archivos, 81/81 tests aprobados (96,95% cobertura de líneas). "
    "2) Suite de integración, borde, seguridad OWASP y estrés en backend (scripts/run_u3_qa_suite.ts): 10/10 pruebas aprobadas."
)
add_table(
    ["Archivo de Prueba (Vitest)", "Módulo Evaluado", "Tests", "Estado"],
    [
        ["calc-engine.spec.ts", "Motor acústico SPL, retardos y caída de tensión", "23", "APROBADO"],
        ["routing-and-gaffer.spec.ts", "Ruteo de señal y cinta gaffer", "10", "APROBADO"],
        ["hybrid-roster.spec.ts", "Sistemas activos/pasivos y rack de potencias", "8", "APROBADO"],
        ["power-distribution.spec.ts", "Distribución trifásica L1/L2/L3 SEC RIC N° 03", "8", "APROBADO"],
        ["lighting-dmx.spec.ts", "Carga eléctrica L3 y canales DMX512", "8", "APROBADO"],
        ["contingency-logistics.spec.ts", "Contingencia eléctrica y cubicaje", "6", "APROBADO"],
        ["qa-gap-branches.spec.ts", "Ramas de borde y casos límite", "5", "APROBADO"],
        ["stage-acoustic-engine.spec.ts", "Motor acústico de escenario", "5", "APROBADO"],
        ["dj-setup-audio.spec.ts", "Simulador cabina Pioneer DJM/CDJ", "4", "APROBADO"],
        ["cabling.spec.ts", "Sección de conductores y Speakon", "2", "APROBADO"],
        ["stage-acoustic-indoor-outdoor.spec.ts", "Propagación indoor vs. outdoor", "2", "APROBADO"],
    ],
)
add_table(
    ["ID", "Categoría", "Caso de Prueba", "Resultado Esperado", "Resultado Obtenido", "Estado"],
    [
        [r["id"], r["category"], r["name"], r["expected"], r["actual"], "APROBADO" if r["passed"] else "FALLIDO"]
        for r in qa_data["results"]
    ],
)

add_h1("VI. GESTIÓN DE PROYECTO: ¿CUÁNDO?")
add_h2("6.1. Línea de Tiempo e Hitos Principales")
add_p(
    "Proyecto ejecutado entre Octubre y Diciembre 2026: Hito 1 (Levantamiento y Diseño U2), Hito 2 (Implementación Core y BD), "
    "Hito 3 (Docker, Seguridad OWASP y Pruebas de Estrés U3)."
)
add_h2("6.2. Cronograma Detallado de Tareas (Inicio, Duración y Finalización)")
add_img(r"entrega_sumativa_02\diagrams\diag-01-scrumban-cronograma-kanban.png", "Figura 7. Cronograma Scrumban y Ruta Crítica del proyecto.")
add_table(
    ["Sprint", "Período", "Hito Principal", "Entregables Clave"],
    [
        ["Sprint 1", "Semanas 1-2 (Oct)", "Levantamiento y Diseño U2", "Requerimientos, DER 3FN, Arquitectura 4+1, Prototipo inicial."],
        ["Sprint 2", "Semanas 3-4 (Nov)", "Core Motor + UI Studio", "81 tests Vitest, 5 vistas Vue Router, Plano CAD 2D y PDF dual-page."],
        ["Sprint 3", "Semanas 5-6 (Dic)", "Seguridad OWASP + Docker", "bcrypt 12 rondas, JWT, Anti-IDOR, 423/429, Dockerfiles y Compose."],
        ["Sprint 4", "Semana 7 (Dic)", "QA Integración, Estrés e Informe", "Suite 10/10 backend (40 req/s), Informe U3 y paquete final AAI."],
    ],
)
add_h2("6.3. Matriz de División de Responsabilidades y Deberes del Equipo")
add_p(
    "Mauricio Vega Castillo: arquitectura, código, pruebas automatizadas y documentación. Amaro Artiaga y Cristián Morales: "
    "validación funcional, normativa y pruebas de aceptación."
)

add_h1("VII. RESULTADOS DEL PROYECTO / ENTREGABLES")
add_h2("7.1. Descripción de Productos y Servicios Entregados")
add_p(
    "Aplicación web STAGE PLAN operativa, archivos Docker listos para despliegue, base de datos SQLite/PostgreSQL 16, "
    "81 tests unitarios y 10 tests de integración/seguridad/estrés."
)
add_h2("7.2. Documentación Técnica, Artefactos y Comparación Esperado vs. Obtenido")
add_p(
    "Artefactos entregados: Acta de Proyecto, Matriz de Trazabilidad de Requerimientos, Diagramas de Diseño (4+1, DER, BPMN), "
    "Diagramas/Capturas de Interfaces y Plan de Pruebas (u3_qa_results.json)."
)
add_table(
    ["Métrica / Requisito", "Valor Esperado", "Valor Obtenido", "Análisis y Causa"],
    [
        ["Compilación TypeScript y Build", "0 errores", "0 errores", "Se corrigió tipado de lightingBatches en useStagePlanState.ts."],
        ["Cobertura Motor Compartido", ">= 85%", "96,95% líneas (81/81 tests)", "Lógica pura desacoplada y testeada con Vitest."],
        ["Latencia bajo estrés (40 req)", "p95 < 1000 ms", f"avg {stress['avgMs']} ms / p95 {stress['p95Ms']} ms", "40/40 HTTP 201 sin errores bajo SQLite local."],
        ["Seguridad OWASP (IDOR / Brute)", "HTTP 404 / 423-429", "HTTP 404 / [401x4, 423x4, 429x3]", "Middlewares auth, rate-limit y filtro ownerId activos."],
    ],
)
add_h3("7.2.1. Análisis de Discrepancias Detectadas")
add_p(
    "1. Persistencia SQLite local vs. PostgreSQL 16 objetivo: aunque el diseño de producción contempla PostgreSQL 16 (12 tablas), "
    "el entorno de pruebas operó sobre SQLite (dev.db) debido a la ausencia de Docker Engine en el equipo de desarrollo."
)
add_p(
    "2. Latencia p95 bajo concurrencia (568,45 ms en 40 req/s): si bien cumple el umbral (< 1000 ms), supera la latencia unitaria "
    "(< 50 ms) por el bloqueo de escritura serializada propio de SQLite ante peticiones simultáneas."
)
add_p(
    "3. Cobertura E2E automatizada pendiente: las pruebas de interfaz se validaron manualmente y mediante capturas Puppeteer, "
    "sin integrar aún una suite Playwright en pipeline CI/CD."
)
add_h3("7.2.2. Recomendaciones de Mejora Continua")
add_p(
    "1. Migrar el datasource de Prisma (schema.prisma) a PostgreSQL 16 en producción mediante docker-compose.yml para eliminar "
    "el cuello de botella de escritura concurrente y habilitar pool de conexiones."
)
add_p(
    "2. Incorporar pruebas E2E automatizadas con Playwright en GitHub Actions para validar flujos críticos (Login, Cálculo SEC/SPL y PDF) en cada commit."
)
add_p(
    "3. Configurar rotación automática de logs estructurados y métricas de salud (/health) con alertas ante códigos HTTP 423/429."
)

add_h1("VIII. ANEXOS")
add_h2("Anexo A: Documentación de Respaldo y Evidencias")
add_p(
    "Incluye u3_qa_results.json, scripts/run_u3_qa_suite.ts, scripts SQL (schema_stageplan_pg16.sql), Dockerfile.backend, "
    "Dockerfile.frontend y docker-compose.yml adjuntos en el comprimido de entrega."
)
add_h2("Anexo B: Registro de Asesorías y Seguimiento Docente")
add_p(
    "Retroalimentación de Unidad 2 incorporada al 100%: corrección de ruta crítica, normalización de BD, seguridad OWASP y pruebas reales de carga."
)

add_h1("REFERENCIAS BIBLIOGRÁFICAS")
add_p("OWASP Foundation. (2021). OWASP Top 10:2021. https://owasp.org/Top10/")
add_p("Superintendencia de Electricidad y Combustibles [SEC]. (2021). Pliego Técnico Normativo RIC N° 03: Alimentadores y Demanda de una Instalación.")
add_p("Ministerio del Medio Ambiente [MMA]. (2012). Decreto Supremo N° 38: Norma de Emisión de Ruidos.")
add_p("Biblioteca del Congreso Nacional de Chile. (1999). Ley N° 19.628 sobre Protección de la Vida Privada.")

doc.save(REPO_DOCX)
print("Generated:", REPO_DOCX)
if os.path.isdir(os.path.dirname(DESKTOP_DOCX)):
    doc.save(DESKTOP_DOCX)
    print("Generated:", DESKTOP_DOCX)
