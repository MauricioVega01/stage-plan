import os
import subprocess
from html import escape

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entrega_sumativa_02", "diagrams")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

os.makedirs(OUT_DIR, exist_ok=True)

COMMON_DEFS = """
<defs>
  <marker id="arr" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
    <polygon points="0 0, 8 3, 0 6" fill="#475569"/>
  </marker>
  <marker id="arr-navy" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
    <polygon points="0 0, 8 3, 0 6" fill="#1F497D"/>
  </marker>
  <marker id="arr-red" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
    <polygon points="0 0, 8 3, 0 6" fill="#c81e1e"/>
  </marker>
  <marker id="arr-green" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
    <polygon points="0 0, 8 3, 0 6" fill="#059669"/>
  </marker>
  <marker id="hollow-tri" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto">
    <polygon points="0 0, 10 4, 0 8" fill="#ffffff" stroke="#1F497D" stroke-width="1.2"/>
  </marker>
</defs>
"""

def box(x, y, w, h, title, lines=None, fill="#ffffff", stroke="#1F497D", badge=None, title_color="#1e293b", stroke_w=1.4, dashed=False):
    lines = lines or []
    dash = 'stroke-dasharray="5,4"' if dashed else ''
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w}" {dash}/>']
    cy = y + 22
    if badge:
        bw = max(56, len(badge) * 6.5 + 14)
        parts.append(f'<rect x="{x+10}" y="{y+8}" width="{bw}" height="15" rx="3" fill="{stroke}" fill-opacity="0.12" stroke="{stroke}" stroke-width="0.8"/>')
        parts.append(f'<text x="{x+10+bw/2}" y="{y+18.5}" fill="{stroke}" font-size="8.5" font-weight="700" font-family="Consolas, monospace" text-anchor="middle">{escape(badge)}</text>')
        cy = y + 38
    parts.append(f'<text x="{x+w/2}" y="{cy}" fill="{title_color}" font-size="12" font-weight="700" font-family="Segoe UI, system-ui, sans-serif" text-anchor="middle">{escape(title)}</text>')
    for idx, ln in enumerate(lines):
        ly = cy + 16 + idx * 14
        parts.append(f'<text x="{x+w/2}" y="{ly}" fill="#475569" font-size="9.5" font-family="Consolas, monospace" text-anchor="middle">{escape(ln)}</text>')
    return "\n".join(parts)

def zone(x, y, w, h, label, stroke="#94a3b8", fill="rgba(31,73,125,0.03)"):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.1" stroke-dasharray="6,4"/>\n'
        f'<text x="{x+14}" y="{y+18}" fill="#475569" font-size="9.5" font-weight="700" font-family="Consolas, monospace" letter-spacing="0.06em">{escape(label)}</text>'
    )

def arrow(x1, y1, x2, y2, label="", color="#475569", marker="arr", dashed=False, lx=None, ly=None):
    dash = 'stroke-dasharray="5,4"' if dashed else ''
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.5" {dash} marker-end="url(#{marker})"/>'
    if label:
        mx = lx if lx is not None else (x1 + x2) / 2
        my = ly if ly is not None else (y1 + y2) / 2 - 6
        lw = len(label) * 5.8 + 10
        s += f'\n<rect x="{mx-lw/2}" y="{my-9}" width="{lw}" height="13" rx="2" fill="#f8fafc"/>'
        s += f'\n<text x="{mx}" y="{my+1}" fill="{color}" font-size="8.5" font-weight="700" font-family="Consolas, monospace" text-anchor="middle">{escape(label)}</text>'
    return s

def path_arrow(d, label="", color="#475569", marker="arr", dashed=False, lx=0, ly=0):
    dash = 'stroke-dasharray="5,4"' if dashed else ''
    s = f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.5" {dash} marker-end="url(#{marker})"/>'
    if label:
        lw = len(label) * 5.8 + 10
        s += f'\n<rect x="{lx-lw/2}" y="{ly-9}" width="{lw}" height="13" rx="2" fill="#f8fafc"/>'
        s += f'\n<text x="{lx}" y="{ly+1}" fill="{color}" font-size="8.5" font-weight="700" font-family="Consolas, monospace" text-anchor="middle">{escape(label)}</text>'
    return s

def write_diagram(slug, eyebrow, title, svg_body, width=1160, height=660):
    svg = f'''<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">
{COMMON_DEFS}
<rect width="100%" height="100%" fill="#f8fafc"/>
{svg_body}
</svg>'''
    svg_path = os.path.join(OUT_DIR, f"{slug}.svg")
    html_path = os.path.join(OUT_DIR, f"{slug}.html")
    png_path = os.path.join(OUT_DIR, f"{slug}.png")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg)
    html = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>{escape(title)}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: #f8fafc; font-family: 'Segoe UI', system-ui, sans-serif; padding: 22px 26px; color: #1e293b; }}
  .eyebrow {{ font-family: Consolas, monospace; font-size: 11px; font-weight: 700; letter-spacing: 0.14em; color: #1F497D; text-transform: uppercase; margin-bottom: 4px; }}
  h1 {{ font-size: 20px; font-weight: 800; color: #0f172a; margin-bottom: 12px; border-bottom: 2px solid #e2e8f0; padding-bottom: 8px; }}
  svg {{ width: 100%; height: auto; display: block; border: 1px solid #cbd5e1; border-radius: 8px; background: #f8fafc; }}
</style>
</head>
<body>
  <div class="eyebrow">{escape(eyebrow)}</div>
  <h1>{escape(title)}</h1>
  {svg}
</body>
</html>'''
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--force-device-scale-factor=2",
        f"--window-size={width+60},{height+110}",
        f"--screenshot={png_path}",
        f"file:///{html_path.replace(os.sep, '/')}"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Chrome screenshot failed for {slug}: {res.stderr}")
    size_kb = os.path.getsize(png_path) / 1024
    print(f"OK {slug}: {size_kb:.1f} KB")


# 1. SCRUMBAN CRONOGRAMA & KANBAN (4 SPRINTS EXACTOS DE 14 DÍAS = 56 DÍAS · FLECHAS CPM Y WIP=1)
d1 = []
d1.append(zone(20, 16, 1120, 304, "CRONOGRAMA SCRUMBAN + PSP (4 SPRINTS EXACTOS DE 14 DÍAS = 56 DÍAS · RUTA CRÍTICA CPM EN ROJO SIN SOLAPAMIENTO)"))
sprints = [
    "S1: 01-14 Oct (14 días · 44h)",
    "S2: 15-28 Oct (14 días · 46h)",
    "S3: 29 Oct-11 Nov (14 días · 44h)",
    "S4: 12-25 Nov (14 días · 46h)",
]
for i, sp in enumerate(sprints):
    gx = 250 + i * 218
    d1.append(f'<rect x="{gx}" y="38" width="212" height="22" rx="4" fill="#1F497D"/>')
    d1.append(f'<text x="{gx+106}" y="53" fill="#ffffff" font-size="9.5" font-weight="700" font-family="Segoe UI, sans-serif" text-anchor="middle">{sp}</text>')

# Secuencia estricta sin solapamiento de desarrollador (WIP=1) + tareas paralelas con holgura (>0d)
gantt_rows = [
    ("S1 Crítica: T01->T02->T04 (Holgura 0d)", 250, 212, "#c81e1e", "T01(4d) -> T02(5d) -> T04(5d) [H=0d]"),
    ("S1 Paralela: T03 Benchmark (Should)", 315, 85, "#1F497D", "T03 (3d · H=2d)"),
    ("S2 Crítica: T05->T07->T08 (Holgura 0d)", 468, 212, "#c81e1e", "T05(4d) -> T07(6d) -> T08(4d) [H=0d]"),
    ("S2 Paralela: T06 Acústica/DMX (Must)", 530, 82, "#1F497D", "T06 (3d · H=3d)"),
    ("S3 Crítica: T09->T10->T12 (Holgura 0d)", 686, 212, "#c81e1e", "T09(5d) -> T10(5d) -> T12(4d) [H=0d]"),
    ("S3 Paralela: T11 SQL PG16 (Should)", 760, 75, "#1F497D", "T11 (2d · H=3d)"),
    ("S4 Crítica: T13->T15->T16..T20 (H=0d)", 904, 212, "#c81e1e", "T13->T15->T16->T17->T18->T19->T20"),
    ("S4 Paralela: T14 DJM (Should · H=3d)", 904, 78, "#d97706", "T14 (2d · H=3d)"),
]
for idx, (lbl, bx, bw, col, st) in enumerate(gantt_rows):
    ry = 66 + idx * 27
    d1.append(f'<text x="32" y="{ry+17}" fill="#1e293b" font-size="9.5" font-weight="700" font-family="Segoe UI, sans-serif">{escape(lbl)}</text>')
    d1.append(f'<rect x="{bx}" y="{ry+2}" width="{bw}" height="21" rx="4" fill="{col}" fill-opacity="0.92"/>')
    d1.append(f'<text x="{bx+bw/2}" y="{ry+16}" fill="#ffffff" font-size="8.5" font-weight="700" font-family="Consolas, monospace" text-anchor="middle">{escape(st)}</text>')

# Flechas explícitas de dependencia CPM entre Sprints
d1.append(path_arrow("M 462 77 L 468 77 L 468 120", "", "#c81e1e", "arr-red"))
d1.append(path_arrow("M 680 131 L 686 131 L 686 174", "", "#c81e1e", "arr-red"))
d1.append(path_arrow("M 898 185 L 904 185 L 904 228", "", "#c81e1e", "arr-red"))

d1.append(f'<text x="32" y="305" fill="#c81e1e" font-size="9.2" font-weight="700" font-family="Consolas, monospace">Ruta Crítica CPM (Holgura = 0d): T01 -> T02 -> T04 -> T05 -> T07 -> T08 -> T09 -> T10 -> T12 -> T13 -> T15 -> T16 -> T17 -> T18 -> T19 -> T20 (56 días)</text>')

d1.append(zone(20, 330, 1120, 312, "TABLERO KANBAN Y POLÍTICA WIP (MAURICIO VEGA 180H + CONTRAPARTE AMARO ARTIAGA 8H · SECCIÓN C1 · GRUPO G10)"))
cols = [
    ("BACKLOG (U3)", "Sin límite", "#64748b", ["Despliegue VPS Ubuntu 24.04 LTS", "Migración Etapa 2 (12 tablas PG16)"]),
    ("SELECTED FOR DEV", "WIP Max: 3", "#1F497D", ["Pruebas carga k6 en VPS (U3)", "Cookies HttpOnly + CSRF (U3)"]),
    ("IN PROGRESS", "WIP Max: 1", "#c81e1e", ["T20 Cierre Informe U2 (M. Vega)"]),
    ("TESTING / TDD", "WIP Max: 2", "#d97706", ["T18 Pruebas HTTP + 81/81 Vitest", "T19 Capturas 1440/768/412px OK"]),
    ("DONE (DoD 100%)", "Completado", "#059669", ["T13/T15 Cockpit + PDF Dual-Page", "T16 Validación UX (M.Vega+A.Artiaga)", "T17 Ajustes UI post-validación"]),
]
for i, (ctitle, wip, col, cards) in enumerate(cols):
    cx = 36 + i * 218
    d1.append(f'<rect x="{cx}" y="356" width="206" height="270" rx="7" fill="#ffffff" stroke="{col}" stroke-width="1.3"/>')
    d1.append(f'<rect x="{cx}" y="356" width="206" height="36" rx="7" fill="{col}"/>')
    d1.append(f'<text x="{cx+103}" y="372" fill="#ffffff" font-size="10" font-weight="700" font-family="Segoe UI, sans-serif" text-anchor="middle">{ctitle}</text>')
    d1.append(f'<text x="{cx+103}" y="386" fill="#f1f5f9" font-size="8.5" font-family="Consolas, monospace" text-anchor="middle">{wip}</text>')
    for j, card in enumerate(cards):
        ky = 404 + j * 64
        d1.append(f'<rect x="{cx+10}" y="{ky}" width="186" height="52" rx="5" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>')
        d1.append(f'<text x="{cx+103}" y="{ky+30}" fill="#1e293b" font-size="9.2" font-weight="600" font-family="Segoe UI, sans-serif" text-anchor="middle">{escape(card)}</text>')
write_diagram("diag-01-scrumban-cronograma-kanban", "SECCIÓN 1 · METODOLOGÍA Y PLANIFICACIÓN", "Cronograma Scrumban + PSP (4 Sprints de 14 Días) y Tablero Kanban con WIP = 1", "\n".join(d1))


# 2. ARQUITECTURA 4+1 VISTA FÍSICA / DESPLIEGUE (SIN NODO FÍSICO FALSO PARA SHARED + OPERACIÓN VPS U3)
d2 = []
d2.append(zone(20, 20, 260, 610, "NODO CLIENTE TERRENO (AUTÓNOMO)"))
d2.append(box(38, 65, 224, 125, "Smartphone / Laptop FOH", ["Chrome / Edge (1440/768/412px)", "Vue Router 4 (5 Vistas)", "Composable + localStorage"], "#ffffff", "#1F497D", "CLIENT NODE"))
d2.append(box(38, 230, 224, 130, "Motor Reactivo en Navegador", ["Bundle @stageplan/shared", "Cálculo < 1 ms sin red", "Blueprint 2D + Pioneer DJM"], "#ffffff", "#059669", "LOCAL ENGINE"))
d2.append(box(38, 400, 224, 120, "Salida Operacional Offline", ["PDF Dual-Page (jsPDF local)", "Exportación PNG 300 DPI", "Resumen WhatsApp 1-Clic"], "#ffffff", "#d97706", "OFFLINE PDF"))

d2.append(zone(310, 20, 830, 610, "NODO SERVIDOR: MVP LOCAL U2 (SQLite) Y VPS PRODUCCIÓN U3 (UBUNTU 24.04 LTS · 2 vCPU / 4 GB RAM)"))
d2.append(box(335, 110, 195, 120, "Reverse Proxy Nginx", ["TLS 1.3 + Let's Encrypt Certbot", "Firewall UFW (:443 único)", "En PoC U2: Vite :5173 local"], "#ffffff", "#c81e1e", "NGINX :443"))
d2.append(box(585, 60, 250, 140, "Servidor Estático SPA", ["Vue 3.5 + Vite 6.4 + Tailwind 3.4", "Incluye bundle @stageplan/shared", "Activos estáticos comprimidos Gzip"], "#ffffff", "#1F497D", "STATIC SPA"))
d2.append(box(585, 235, 250, 200, "Proceso Node.js v24 (:3000)", ["Express 4.21 + @stageplan/shared", "Gestor PM2 Cluster + systemd", "Helmet + CORS + RateLimit (10/15m)", "Bcrypt(12) + Bloqueo 423 (5 fallos)", "JWT (12h) + Anti-IDOR (HTTP 404)"], "#ffffff", "#c81e1e", "API REST :3000"))
d2.append(box(875, 185, 245, 125, "PoC Local U2: SQLite 3 (dev.db)", ["Prisma ORM 6.4 (Transacciones ACID)", "4 Tablas 3FN + Índices FK", "2 Cálculos semilla verificados"], "#ecfdf5", "#059669", "SQLITE POC U2"))
d2.append(box(875, 330, 245, 125, "Prod. U3: PostgreSQL 16 (:5432)", ["12 Tablas 3FN + JSONB (GIN)", "audit_logs + pgcrypto + Triggers", "Migración Prisma en 2 etapas"], "#eff6ff", "#1F497D", "TARGET PG16 U3", dashed=True))
d2.append(box(335, 475, 785, 125, "Infraestructura Operativa, Respaldos y CI/CD en VPS U3 (Ubuntu Server 24.04 LTS)", [
    "• Dimensionamiento: 2 vCPU / 4 GB RAM / 40 GB NVMe (Consumo medido: Node ~190 MB + PG16 ~380 MB + SO ~450 MB = ~1,02 GB < 30% RAM)",
    "• Respaldos y Continuidad: pg_dump automatizado diario (03:00 AM) + retención 14 días en Object Storage S3 (RPO = 24 h / RTO = 2 h)",
    "• Observabilidad y CI/CD: Logs rotados con pm2-logrotate + healthcheck /health; Pipeline GitHub Actions (tsc -> vitest 81 tests -> build)"
], "#eff6ff", "#1F497D", "OPS & RPO/RTO"))

d2.append(arrow(262, 125, 335, 150, "HTTPS :443", "#c81e1e", "arr-red", lx=298, ly=115))
d2.append(arrow(530, 140, 585, 130, "Sirve SPA", "#1F497D", "arr-navy"))
d2.append(path_arrow("M 530 185 L 558 185 L 558 320 L 585 320", "Proxy /api/*", "#c81e1e", "arr-red", lx=558, ly=248))
d2.append(arrow(835, 280, 875, 250, "Prisma U2", "#059669", "arr-green"))
d2.append(arrow(835, 360, 875, 385, "TCP :5432", "#1F497D", "arr-navy", dashed=True))
d2.append(arrow(150, 190, 150, 230, "Reactivo", "#059669", "arr-green"))
d2.append(arrow(150, 360, 150, 400, "Blob PDF", "#d97706", "arr"))
write_diagram("diag-02-arquitectura-4plus1-despliegue", "SECCIÓN 2 · ARQUITECTURA 4+1 (VISTA FÍSICA Y DESPLIEGUE)", "Vista Física de Despliegue: Cliente Autónomo, PoC SQLite U2 y VPS Ubuntu 24.04 U3", "\n".join(d2))


# 3. ESCENARIOS - CASO DE USO CERO (CU-00) CON <<EXTEND>> APUNTANDO AL CASO BASE CU-00
d3 = []
d3.append(zone(260, 25, 650, 610, "LÍMITE DEL SISTEMA: STAGE PLAN (CASO DE USO CERO: CU-00)"))
def actor(ax, ay, name, role):
    return (
        f'<circle cx="{ax}" cy="{ay}" r="14" fill="#ffffff" stroke="#1F497D" stroke-width="1.8"/>'
        f'<line x1="{ax}" y1="{ay+14}" x2="{ax}" y2="{ay+48}" stroke="#1F497D" stroke-width="1.8"/>'
        f'<line x1="{ax-18}" y1="{ay+26}" x2="{ax+18}" y2="{ay+26}" stroke="#1F497D" stroke-width="1.8"/>'
        f'<line x1="{ax}" y1="{ay+48}" x2="{ax-14}" y2="{ay+72}" stroke="#1F497D" stroke-width="1.8"/>'
        f'<line x1="{ax}" y1="{ay+48}" x2="{ax+14}" y2="{ay+72}" stroke="#1F497D" stroke-width="1.8"/>'
        f'<text x="{ax}" y="{ay+90}" fill="#0f172a" font-size="11" font-weight="700" font-family="Segoe UI, sans-serif" text-anchor="middle">{escape(name)}</text>'
        f'<text x="{ax}" y="{ay+104}" fill="#64748b" font-size="9" font-family="Consolas, monospace" text-anchor="middle">{escape(role)}</text>'
    )
def usecase(ux, uy, rx, ry, code, title, fill="#ffffff", stroke="#1F497D"):
    return (
        f'<ellipse cx="{ux}" cy="{uy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        f'<text x="{ux}" y="{uy-4}" fill="{stroke}" font-size="9" font-weight="700" font-family="Consolas, monospace" text-anchor="middle">{escape(code)}</text>'
        f'<text x="{ux}" y="{uy+10}" fill="#0f172a" font-size="10.5" font-weight="700" font-family="Segoe UI, sans-serif" text-anchor="middle">{escape(title)}</text>'
    )

d3.append(actor(110, 140, "Operador FOH / DJ", "OPERADOR_FOH"))
d3.append(actor(110, 420, "Chofer / Bodeguero", "INVITADO_CHOFER"))
d3.append(actor(1030, 260, "Administrador", "ADMINISTRADOR"))

d3.append(usecase(365, 320, 105, 42, "CU-00", "Planificación Logística", "#eff6ff", "#1F497D"))
ucs = [
    (765, 72, "CU-01", "Autenticación JWT & Anti-IDOR", "#ffffff", "#1F497D"),
    (765, 146, "CU-02", "Recinto & Ruido D.S. N° 38", "#ffffff", "#1F497D"),
    (765, 220, "CU-03", "Ruteo SEC RIC 10 + Postes Guía", "#fef2f2", "#c81e1e"),
    (765, 294, "CU-04", "Pasivos + Rack Powers + Speakon", "#ffffff", "#1F497D"),
    (765, 368, "CU-05", "Iluminación DMX x1 + Cables", "#ffffff", "#1F497D"),
    (765, 442, "CU-06", "Plano Blueprint + Pioneer DJM", "#ffffff", "#059669"),
    (765, 516, "CU-07", "Historial y Enlaces Compartidos", "#ffffff", "#1F497D"),
    (765, 590, "CU-08", "PDF Dual-Page, Arriendo y Carga", "#ffffff", "#d97706"),
]
for idx, (ux, uy, code, ttl, fl, st) in enumerate(ucs):
    d3.append(usecase(ux, uy, 130, 24, code, ttl, fl, st))
    sy = 320 + (idx - 3.5) * 6
    if code in ("CU-04", "CU-06", "CU-07"):
        # En UML 2.5 <<extend>> apunta DESDE el caso extensor HACIA el caso base CU-00
        d3.append(arrow(635, uy, 470, sy, "<<extend>>", "#059669", "arr-green", dashed=True, lx=552, ly=(sy + uy) / 2 - 4))
    else:
        # En UML 2.5 <<include>> apunta DESDE el caso base CU-00 HACIA el caso incluido
        d3.append(arrow(470, sy, 635, uy, "<<include>>", st, "arr", dashed=True, lx=552, ly=(sy + uy) / 2 - 4))

d3.append(arrow(140, 185, 260, 310, "Ejecuta", "#1F497D", "arr-navy"))
d3.append(arrow(140, 460, 635, 590, "Consulta PDF/Carga", "#d97706", "arr"))
d3.append(arrow(995, 280, 895, 75, "Audita Auth/423", "#1F497D", "arr-navy"))
d3.append(arrow(995, 310, 895, 516, "Audita y Revoca", "#c81e1e", "arr-red"))
write_diagram("diag-03-escenarios-caso-uso-cero", "SECCIÓN 2 · ARQUITECTURA 4+1 (VISTA DE ESCENARIOS)", "Diagrama UML de Casos de Uso: Caso de Uso Cero (CU-00), <<include>> y <<extend>>", "\n".join(d3))


# 4. VISTA LÓGICA - CLASES UML (CON ENLACECOMPARTIDO, MULTIPLICIDADES Y 343.2 m/s)
d4 = []
def uml_class(x, y, w, name, attrs, methods, stroke="#1F497D"):
    ah = len(attrs) * 13 + 10
    mh = len(methods) * 13 + 10
    h = 26 + ah + mh
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#ffffff" stroke="{stroke}" stroke-width="1.4"/>']
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="4" fill="{stroke}"/>')
    out.append(f'<text x="{x+w/2}" y="{y+16}" fill="#ffffff" font-size="10.5" font-weight="700" font-family="Segoe UI, sans-serif" text-anchor="middle">{escape(name)}</text>')
    for i, a in enumerate(attrs):
        out.append(f'<text x="{x+8}" y="{y+39+i*13}" fill="#334155" font-size="8.5" font-family="Consolas, monospace">{escape(a)}</text>')
    y2 = y + 26 + ah
    out.append(f'<line x1="{x}" y1="{y2}" x2="{x+w}" y2="{y2}" stroke="#cbd5e1" stroke-width="1"/>')
    for j, m in enumerate(methods):
        out.append(f'<text x="{x+8}" y="{y2+14+j*13}" fill="#1F497D" font-size="8.5" font-family="Consolas, monospace">{escape(m)}</text>')
    return "\n".join(out)

d4.append(uml_class(25, 25, 245, "Usuario (Entidad Prisma)", [
    "- id: UUID",
    "- correo: String",
    "- rol: OPERADOR_FOH|ADMIN|CHOFER",
    "- claveHash: String (bcrypt 12)",
    "- intentosFallidos: Int (0..5)"
], [
    "+ login(): JWT (12h)",
    "+ verificarBloqueo423(): Bool"
]))
d4.append(uml_class(25, 225, 245, "Recinto (Entidad Prisma)", [
    "- id: UUID",
    "- usuarioId: UUID (FK)",
    "- anchoMetros / largoMetros: Float",
    "- distElectricaMetros: Float",
    "- tipoEntorno: EnvEnum"
], [
    "+ getAreaM2(): Float",
    "+ evaluarRuidoDS38(): NoiseAudit"
]))
d4.append(uml_class(25, 430, 245, "SpeakerBatchInput (ValueObj)", [
    "- category: TOP | SUB",
    "- systemType: ACTIVE | PASSIVE",
    "- rmsWatts / peakWatts: Int",
    "- impedanceOhms: 4 | 8 | 16"
], [
    "+ isSpeakOnSafe(): Bool",
    "+ getTotalRmsWatts(): Int"
]))

d4.append(uml_class(345, 25, 310, "CalculationEngine (Shared Kernel)", [
    "- engineVersion: String = '4.0.0'",
    "- MAX_VOLTAGE_DROP_PCT: Float = 3.0"
], [
    "+ runFullAudit(venue, lots): Result",
    "+ calcPowerAmpSizing(batches): AmpRack",
    "+ validateWithZod(input): Boolean"
], "#c81e1e"))
d4.append(uml_class(345, 195, 310, "ElectricalSECValidator", [
    "- COPPER_RHO_20C: Float = 0.0175",
    "- SAFETY_MARGIN: Float = 1.20"
], [
    "+ calculateCableSizing(params): Cable",
    "+ splitLinesL1L2L3(loads): Circuits",
    "+ validateCircuitCapacity(): Alert"
]))
d4.append(uml_class(345, 370, 310, "StageAcousticEngine", [
    "- SOUND_SPEED_20C: Float = 343.2"
], [
    "+ calcClusterGainDb(subs): Float",
    "+ calcDelayHaasMs(distM): Float",
    "+ computeSplCoverage(): SplMap"
]))
d4.append(uml_class(345, 515, 310, "LightingDmxCalculator", [
    "- DMX_MAX_CHANNELS: Int = 512"
], [
    "+ calcSingleUnitsX1(fixtures): Int",
    "+ calcDmxCableMeters(cabina, z): Float"
], "#059669"))

d4.append(uml_class(735, 25, 395, "CalculoRider (Entidad Híbrida)", [
    "- id: UUID",
    "- usuarioId / recintoId: UUID (FK)",
    "- entradaRider / parametrosUsados: JSON",
    "- resultadosCalculados: JSON",
    "- alertasSnapshot: JSON"
], [
    "+ persistAtomically(): CalculoRider",
    "+ buildReportPayload(): ReportDTO"
]))
d4.append(uml_class(735, 210, 395, "EnlaceCompartido (Entidad Prisma)", [
    "- id: UUID",
    "- usuarioId / calculoRiderId: UUID (FK)",
    "- tokenHashSha256: String (UNIQUE)",
    "- fechaExpiracion: DateTime",
    "- estaRevocado: Boolean"
], [
    "+ verificarVigencia(): Boolean",
    "+ revocarEnlace(): Void"
], "#059669"))
d4.append(uml_class(735, 385, 395, "DjSetupAndGainSimulator", [
    "- ch1LowActive / ch2LowActive: Bool",
    "- masterPos: 12_OCLOCK|2_OCLOCK|MAX"
], [
    "+ calcMasterOutputDb(): Float",
    "+ getLedMeterSegments(): LedState[]"
], "#d97706"))
d4.append(uml_class(735, 515, 395, "LogisticsAndRentalService", [
    "- maxSackWeightKg: Int = 25",
    "- isRentalMode: Boolean"
], [
    "+ checkLeyDelSaco20949(kg): Alert",
    "+ calcRentalSummaryClp(): CostClp",
    "+ evaluateVehicleType(): VehicleEnum"
]))

d4.append(arrow(147, 175, 147, 225, "1 --> 0..* posee", "#1F497D", "arr-navy"))
d4.append(arrow(147, 375, 147, 430, "1 --> 1..* lotes", "#1F497D", "arr-navy"))
d4.append(arrow(270, 275, 345, 95, "evalua en", "#1F497D", "arr-navy"))
d4.append(path_arrow("M 270 250 L 305 250 L 305 15 L 930 15 L 930 25", "1 --> 0..* genera", "#059669", "arr-green", lx=600, ly=12))
d4.append(arrow(270, 495, 345, 260, "alimenta", "#1F497D", "arr-navy"))
d4.append(arrow(655, 95, 735, 95, "instancía", "#c81e1e", "arr-red"))
d4.append(arrow(932, 175, 932, 210, "1 --> 0..* comparte", "#059669", "arr-green"))
d4.append(arrow(495, 150, 495, 195, "usa SEC", "#c81e1e", "arr-red"))
d4.append(arrow(495, 335, 495, 370, "usa Haas", "#1F497D", "arr-navy"))
d4.append(arrow(495, 485, 495, 515, "usa DMX", "#059669", "arr-green"))
d4.append(arrow(655, 430, 735, 430, "simula", "#d97706", "arr"))
d4.append(arrow(655, 130, 735, 555, "logística", "#1F497D", "arr-navy"))
write_diagram("diag-04-vista-logica-clases", "SECCIÓN 2 · ARQUITECTURA 4+1 (VISTA LÓGICA)", "Diagrama UML de Clases del Dominio, Persistencia Híbrida y Multiplicidades", "\n".join(d4))


# 5. VISTA DE DESARROLLO - COMPONENTES MONOREPO CON ESTEREOTIPOS UML E INTERFACES
d5 = []
d5.append(zone(20, 20, 1120, 620, "MONOREPO STAGE PLAN (NPM WORKSPACES · TYPESCRIPT STRICT · ESTEREOTIPOS UML 2.5)"))
d5.append(zone(45, 60, 325, 550, "<<subsystem>> @stageplan/frontend (Vue 3.5)"))
d5.append(box(65, 105, 285, 95, "<<component>> Router & State", ["ViewAuth, ViewVenue, ViewAudioPower", "ViewAcousticCanvas, ViewReportSummary", "useStagePlanState.ts + localStorage"], "#ffffff", "#1F497D", "UI SHELL"))
d5.append(box(65, 215, 285, 95, "<<component>> LayoutSvg2D.vue", ["5 Capas Exclusivas + Vista Completa", "Postes Guía SEC RIC 10 + SPL", "Exportación PNG 300 DPI (UI Layer)"], "#ffffff", "#c81e1e", "CAD VIEW"))
d5.append(box(65, 325, 285, 95, "<<component>> PioneerMixerSimulator", ["Réplica Hardware DJM", "Vúmetros 17 LEDs + Low Kill", "Perilla Master 12:00/2:00"], "#ffffff", "#d97706", "SIMULATOR"))
d5.append(box(65, 435, 285, 90, "<<component>> pdfReport.ts", ["jsPDF + jspdf-autotable", "PDF Dual-Page (Memoria + CAD 2D)", "Ejecución 100% Offline en cliente"], "#ffffff", "#059669", "PDF CLIENT"))

d5.append(zone(415, 60, 320, 550, "<<subsystem>> @stageplan/shared (Kernel)"))
d5.append(box(435, 105, 280, 90, "<<interface>> IZodSchemas", ["schemas.ts (Contratos Zod)", "VenueSchema, RiderSchema, Auth"], "#eff6ff", "#1F497D", "CONTRACT"))
d5.append(box(435, 215, 280, 175, "<<component>> ICalcEngine (11 Módulos)", ["electrical.ts · cabling.ts", "acoustics.ts · hybrid-roster.ts", "lighting-dmx.ts · routing.ts", "dj-setup-audio.ts · inventory.ts", "power-distribution.ts", "stage-acoustic-engine.ts", "contingency-and-logistics.ts"], "#ffffff", "#1F497D", "PURE TS"))
d5.append(box(435, 415, 280, 110, "<<testSuite>> Vitest v3.2.7", ["11 archivos .spec.ts (81 tests)", "96,95% Lines | 100% Functions", "81,50% Branches (v8 coverage)"], "#ecfdf5", "#059669", "TDD SUITE"))

d5.append(zone(780, 60, 335, 550, "<<subsystem>> @stageplan/backend (Express)"))
d5.append(box(800, 105, 295, 110, "<<component>> SecurityMiddlewares", ["Helmet + CORS + RateLimit (10/15m)", "authMiddleware (JWT 12h) + errorHandler", "Anti-IDOR ownerId (HTTP 404)"], "#ffffff", "#c81e1e", "SECURITY"))
d5.append(box(800, 235, 295, 130, "<<interface>> IRestControllers", ["AuthController (Bloqueo 423 / 5x)", "VenueController (/api/venues/*)", "CalculationController (v4.0.0)"], "#ffffff", "#1F497D", "REST API"))
d5.append(box(800, 390, 295, 135, "<<component>> PrismaPersistence", ["prisma/schema.prisma (SQLite dev.db)", "4 Tablas 3FN + Índices FK", "Etapa 2 U3: PostgreSQL 16 (12 tablas)"], "#ffffff", "#1F497D", "ORM LAYER"))

d5.append(arrow(350, 150, 435, 150, "<<use>> IZod", "#1F497D", "arr-navy"))
d5.append(arrow(350, 260, 435, 260, "<<use>> ICalc", "#c81e1e", "arr-red"))
d5.append(arrow(800, 280, 715, 160, "<<use>> IZod", "#1F497D", "arr-navy"))
d5.append(arrow(800, 320, 715, 300, "<<use>> ICalc", "#1F497D", "arr-navy"))
d5.append(arrow(945, 215, 945, 235, "filtra JWT", "#c81e1e", "arr-red"))
d5.append(arrow(945, 365, 945, 390, "ACID", "#1F497D", "arr-navy"))
write_diagram("diag-05-vista-desarrollo-componentes", "SECCIÓN 2 · ARQUITECTURA 4+1 (VISTA DE DESARROLLO)", "Diagrama UML de Componentes, Interfaces Provistas/Requeridas y Subsistemas", "\n".join(d5))


# 6. VISTA DE PROCESOS - BPMN 2.0 (CON LOGIN, RAMA ERROR ZOD HTTP 400 Y BIFURCACIÓN PARALELA OFFLINE/ONLINE)
d6 = []
d6.append(zone(20, 18, 1120, 190, "CARRIL 1: HILO UI / OPERADOR FOH (SESIÓN AUTENTICADA JWT / LOCALSTORAGE)"))
d6.append(zone(20, 218, 1120, 215, "CARRIL 2: EVENT LOOP / MOTOR REACTIVO & VALIDACIÓN ZOD (@STAGEPLAN/SHARED)"))
d6.append(zone(20, 443, 1120, 198, "CARRIL 3: HILOS ASÍNCRONOS DE SALIDA (WORKER PDF OFFLINE EN PARALELO CON PRISMA ACID)"))

d6.append('<circle cx="58" cy="110" r="16" fill="#ecfdf5" stroke="#059669" stroke-width="2.2"/>')
d6.append('<text x="58" y="140" fill="#059669" font-size="8.5" font-weight="700" font-family="Consolas, monospace" text-anchor="middle">INICIO</text>')
d6.append(box(95, 72, 160, 76, "0. Login JWT / Local", ["Bcrypt(12) + Check 423", "Token 12h o Modo Terreno"], "#ffffff", "#1F497D"))
d6.append(box(280, 72, 175, 76, "1. Recinto + D.S. 38", ["Dimensiones + Vecino (m)", "Acometida 220V SEC"], "#ffffff", "#1F497D"))
d6.append(box(480, 72, 185, 76, "2. Equipos + DMX", ["Tops/Subs Activo o Pasivo", "Rack Powers + Arriendo"], "#ffffff", "#1F497D"))
d6.append(box(890, 72, 225, 76, "Error HTTP 400 / UI", ["Rechazo Zod: Rango inválido", "Bloquea paso y muestra campo"], "#fef2f2", "#c81e1e", "HTTP 400"))

def gateway(gx, gy, sym, label, stroke="#d97706", fill="#fffbeb"):
    pts = f"{gx},{gy-24} {gx+24},{gy} {gx},{gy+24} {gx-24},{gy}"
    return (
        f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
        f'<text x="{gx}" y="{gy+5}" fill="{stroke}" font-size="15" font-weight="900" text-anchor="middle">{sym}</text>'
        f'<text x="{gx}" y="{gy+38}" fill="#475569" font-size="8.2" font-weight="700" font-family="Consolas, monospace" text-anchor="middle">{escape(label)}</text>'
    )

d6.append(box(280, 275, 175, 80, "3. Validación Zod", ["VenueSchema & RiderSchema", "Saneamiento sincrónico"], "#eff6ff", "#1F497D"))
d6.append(gateway(525, 315, "X", "¿Zod Válido?"))
d6.append(box(605, 275, 190, 80, "4. Motor Reactivo (<1ms)", ["Caída ΔV, Impedancia Z,", "Delays Haas + Cluster +6dB"], "#ffffff", "#059669"))
d6.append(gateway(865, 315, "X", "¿SEC ΔV<=3% y Z>=3.2?"))
d6.append(box(940, 275, 180, 80, "Alerta Roja Crítica", ["RIESGO CORTE / SOBRECARGA", "Rebalancear L1/L2/L3"], "#fef2f2", "#c81e1e"))

# Compuerta paralela AND (+) para operación Offline vs Persistencia API
d6.append(gateway(605, 535, "+", "Fork Paralelo (+)", "#059669", "#ecfdf5"))
d6.append(box(250, 495, 275, 85, "5A. Persistencia Asíncrona API", ["Si hay red: POST /api/venues/:id/calculate", "Transacción ACID Prisma -> SQLite dev.db"], "#ffffff", "#1F497D", "ASYNC DB"))
d6.append(box(685, 495, 265, 85, "5B. Render Local PDF + CAD 2D", ["100% Autónomo en Cliente (sin red)", "PDF Dual-Page + PNG 300 DPI (Canvas)"], "#ecfdf5", "#059669", "OFFLINE WORKER"))
d6.append('<circle cx="1045" cy="537" r="18" fill="#fef2f2" stroke="#c81e1e" stroke-width="3.5"/>')
d6.append('<text x="1045" y="572" fill="#c81e1e" font-size="8.5" font-weight="700" font-family="Consolas, monospace" text-anchor="middle">FIN MONTAJE</text>')

d6.append(arrow(74, 110, 95, 110, "", "#059669", "arr-green"))
d6.append(arrow(255, 110, 280, 110, "JWT OK", "#1F497D", "arr-navy"))
d6.append(arrow(455, 110, 480, 110, "", "#1F497D", "arr-navy"))
d6.append(path_arrow("M 572 148 L 572 245 L 367 245 L 367 275", "Payload", "#1F497D", "arr-navy", lx=470, ly=238))
d6.append(arrow(455, 315, 501, 315, "", "#1F497D", "arr-navy"))
d6.append(path_arrow("M 525 291 L 525 185 L 1002 185 L 1002 148", "NO (HTTP 400)", "#c81e1e", "arr-red", lx=760, ly=178))
d6.append(arrow(549, 315, 605, 315, "SÍ", "#059669", "arr-green"))
d6.append(arrow(795, 315, 841, 315, "", "#059669", "arr-green"))
d6.append(arrow(889, 315, 940, 315, "NO", "#c81e1e", "arr-red"))
d6.append(path_arrow("M 1030 275 L 1030 210 L 620 210 L 620 148", "Reajusta Lotes/Calibre", "#c81e1e", "arr-red", dashed=True, lx=825, ly=203))
d6.append(path_arrow("M 865 339 L 865 415 L 605 415 L 605 511", "SÍ (Aprobado)", "#059669", "arr-green", lx=735, ly=408))
d6.append(arrow(581, 535, 525, 535, "Async", "#1F497D", "arr-navy"))
d6.append(arrow(629, 535, 685, 535, "Local", "#059669", "arr-green"))
d6.append(arrow(950, 537, 1027, 537, "Listo", "#059669", "arr-green"))
write_diagram("diag-06-vista-procesos-bpmn", "SECCIÓN 2 · ARQUITECTURA 4+1 (VISTA DE PROCESOS)", "Diagrama de Procesos y Concurrencia (BPMN 2.0): Validación Zod, SEC y Salida Paralela", "\n".join(d6))


# 7. MODELO DE DATOS DER (PoC SQLite 4 Tablas + Índices FK + Migración Prisma en 2 Etapas)
d7 = []
def der_table(x, y, w, name, cols, stroke="#1F497D"):
    h = 26 + len(cols) * 13.5 + 8
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="#ffffff" stroke="{stroke}" stroke-width="1.5"/>']
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="4" fill="{stroke}"/>')
    out.append(f'<text x="{x+w/2}" y="{y+16}" fill="#ffffff" font-size="10.2" font-weight="700" font-family="Consolas, monospace" text-anchor="middle">{escape(name)}</text>')
    for i, c in enumerate(cols):
        col = "#c81e1e" if "PK" in c else ("#059669" if "JSON" in c else ("#1F497D" if ("FK" in c or "IDX" in c) else "#334155"))
        out.append(f'<text x="{x+10}" y="{y+39+i*13.5}" fill="{col}" font-size="8.5" font-family="Consolas, monospace">{escape(c)}</text>')
    return "\n".join(out)

d7.append(zone(20, 20, 725, 620, "MODELO HÍBRIDO IMPLEMENTADO EN PoC (SQLITE 3 dev.db + PRISMA ORM · 4 TABLAS 3FN + ÍNDICES FK)"))
d7.append(der_table(40, 52, 290, "usuarios", [
    "PK id: TEXT (UUID)",
    "   correo: TEXT (UNIQUE)",
    "   clave_hash: TEXT (bcrypt 12)",
    "   nombre: TEXT",
    "   rol: TEXT ('OPERADOR_FOH' |",
    "        'ADMINISTRADOR' | 'INVITADO_CHOFER')",
    "   intentos_fallidos: INTEGER (0..5)",
    "   bloqueado_hasta: DATETIME?",
    "   fecha_creacion / actualizacion"
]))
d7.append(der_table(40, 275, 290, "recintos", [
    "PK id: TEXT (UUID)",
    "FK usuario_id -> usuarios.id (CASCADE)",
    "IDX idx_recintos_usuario_id",
    "   nombre: TEXT",
    "   ancho_metros / largo_metros: REAL",
    "   alto_metros: REAL",
    "   tipo_entorno: TEXT",
    "   distancia_electrica_metros: REAL",
    "   fecha_creacion / actualizacion"
]))
d7.append(der_table(385, 52, 335, "calculos_rider (NÚCLEO HÍBRIDO)", [
    "PK id: TEXT (UUID)",
    "FK usuario_id -> usuarios.id (CASCADE)",
    "FK recinto_id -> recintos.id (CASCADE)",
    "IDX idx_calculos_usuario_id / recinto_id",
    "   version_motor: TEXT ('4.0.0')",
    "   entrada_rider: JSON (Activos/Pasivos)",
    "   parametros_usados: JSON (RIC 03/10 20°C)",
    "   resultados_calculados: JSON (Watts/SPL)",
    "   alertas_snapshot: JSON (SEC/Impedancia)",
    "   fecha_creacion: DATETIME"
], "#059669"))
d7.append(der_table(385, 295, 335, "enlaces_compartidos", [
    "PK id: TEXT (UUID)",
    "FK usuario_id -> usuarios.id (CASCADE)",
    "FK calculo_rider_id -> calculos_rider.id",
    "IDX idx_enlaces_usuario_id / calculo_id",
    "   token: TEXT (SHA-256 UNIQUE)",
    "   fecha_expiracion: DATETIME",
    "   esta_revocado: INTEGER (0/1)",
    "   fecha_creacion: DATETIME"
]))

d7.append(box(40, 480, 680, 138, "Registros Semilla Coherentes en dev.db (2 Eventos Auditables con SQL + json_extract)", [
    "1) calc_curacavi_001 (ACTIVE): 2x500W + 2x800W = 2.600W | 45m @ 20°C (rho=0,0175) -> 4,0 mm² (ΔV=2,54% <= 3% OK) | 0 Speakon",
    "2) calc_bellavista_002 (PASSIVE): 2x400W + 2x800W = 2.400W | 4 cables Speakon NL4 (Zeq=4,0 Ω >= 3,2 Ω OK) | 15m -> 2,5 mm² (ΔV=1,25%)",
    "SELECT r.nombre, json_extract(c.resultados_calculados, '$.totalWatts') AS w FROM recintos r JOIN calculos_rider c ON r.id=c.recinto_id;"
], "#ffffff", "#1F497D", "SEED DATA VERIFICADO"))

d7.append(zone(770, 20, 370, 620, "PROYECCIÓN PRODUCCIÓN U3 (POSTGRESQL 16)", stroke="#1F497D", fill="rgba(31,73,125,0.05)"))
d7.append(box(790, 55, 330, 140, "Esquema Extendido U3 (12 Tablas)", [
    "Definido en sql/schema_stageplan_pg16.sql",
    "• roles ('OPERADOR_FOH','ADMINISTRADOR',...)",
    "• equipment_catalog (JSONB + GIN)",
    "• equipment_lots / lighting_fixtures",
    "• electrical_circuits / audio_routes"
], "#eff6ff", "#1F497D", "DDL PG16 SIN BUGS", dashed=True))
d7.append(box(790, 220, 330, 145, "Trazabilidad & Triggers PL/pgSQL", [
    "• audit_logs (IDOR_BLOCKED_404, LOCKED_423)",
    "• CHECK (voltage_drop_pct <= 100) + Trigger",
    "  que exige sec_compliant=false si ΔV > 3%",
    "• CHECK (impedance_ohms > 0) + Alerta <3,2Ω",
    "• Extensión pgcrypto AES-256 (clave en .env)"
], "#ffffff", "#c81e1e", "SEGURIDAD U3", dashed=True))
d7.append(box(790, 390, 330, 155, "Ruta Realista de Migración Prisma (2 Etapas)", [
    "Etapa 1 (4 tablas núcleo actuales):",
    "  Cambiar provider='postgresql' + migrate deploy",
    "  (mantiene 4 modelos actuales sin tocar API).",
    "Etapa 2 (Expansión a 12 tablas en U3):",
    "  Declarar los 8 modelos satélites en schema.prisma",
    "  y adaptar controladores REST a tablas hijas."
], "#ecfdf5", "#059669", "MIGRACIÓN 2 ETAPAS"))

d7.append(arrow(185, 220, 185, 275, "1:N CASCADE", "#1F497D", "arr-navy"))
d7.append(arrow(330, 115, 385, 115, "1:N CASCADE", "#059669", "arr-green"))
d7.append(arrow(330, 330, 385, 185, "1:N CASCADE", "#059669", "arr-green"))
d7.append(path_arrow("M 330 175 L 358 175 L 358 345 L 385 345", "1:N usuario_id", "#1F497D", "arr-navy", lx=358, ly=260))
d7.append(arrow(552, 238, 552, 295, "1:N CASCADE", "#1F497D", "arr-navy"))
d7.append(arrow(720, 150, 790, 125, "Etapa 1 -> 2", "#1F497D", "arr-navy", dashed=True))
write_diagram("diag-07-modelo-datos-der", "SECCIÓN 4 · MODELO DE DATOS HÍBRIDO", "Diagrama Entidad-Relación (SQLite 4 Tablas + Índices FK y Migración en 2 Etapas a PG16)", "\n".join(d7))


# 8. MAPA DE NAVEGACIÓN UX/UI (5 RUTAS VUE ROUTER · DESKTOP 1440px, TABLET 768px Y MÓVIL 412px)
d8 = []
d8.append(zone(20, 20, 1120, 620, "ARQUITECTURA DE INFORMACIÓN Y FLUJO FULLSCREEN STUDIO COCKPIT (VUE ROUTER · 1440px / 768px / 412px)"))
steps = [
    (45, 75, "VISTA 0: /auth", ["Login JWT + RBAC Servidor", "Sin credenciales expuestas", "Bloqueo 423 al 5° intento"], "#1F497D", "P01"),
    (265, 75, "VISTA 1: /recinto", ["8 Presets + Geometría", "Inputs D.S. 38 (Vecino/Zona)", "Límite 45 dBA Nocturno"], "#1F497D", "P02"),
    (485, 75, "VISTA 2: /equipos", ["Lotes Activo/Pasivo + DMX", "Selector Impedancia Speakon", "Alerta Roja SEC + Fórmula W"], "#c81e1e", "P03"),
    (705, 75, "VISTA 3: /plano-2d", ["Selector 5 Capas + Escenario", "Postes Guía RIC 10 + Delay", "Modal Pioneer DJM sin corte"], "#059669", "P04 / P05"),
    (925, 75, "VISTA 4: /reporte", ["Plano Vista Completa (ALL)", "Furgón / Pick-Up + Arriendo", "Botón único PDF Dual-Page"], "#d97706", "P06"),
]
for i, (sx, sy, sttl, slines, col, bdg) in enumerate(steps):
    d8.append(box(sx, sy, 195, 145, sttl, slines, "#ffffff", col, bdg))
    if i < len(steps) - 1:
        d8.append(arrow(sx+195, sy+72, sx+220, sy+72, "", col, "arr"))

d8.append(box(45, 270, 330, 155, "Navegación URL y Estado Reactivo", ["• 5 rutas sincronizadas con barra superior", "• En /auth oculta badge de sesión activa", "• Validación reactiva Zod en tiempo real", "• Persistencia local + API REST protegida"], "#eff6ff", "#1F497D", "UX SHELL"))
d8.append(box(410, 270, 345, 155, "Consistencia Visual y Física (Vistas 1..4)", ["• D.S. N° 38 parametrizable en /recinto (45/60 dBA)", "• Desglose explícito RMS -> Watts AC continuos", "• Retardo Haas unificado (+27,5 ms en 10,4 m)", "• Recomendación realista: Furgón / Pick-Up"], "#fef2f2", "#c81e1e", "COHERENCIA"))
d8.append(box(790, 270, 325, 155, "Adaptabilidad verificada en 3 Viewports", ["• Desktop 1440×900: Cockpit 3 columnas sin scroll", "• Tablet 768×1024: Grilla 2 cols + Plano CAD", "• Móvil 412×1150: Scroll vertical único fluido", "• Contraste WCAG AA (labels text-zinc-300)"], "#ecfdf5", "#059669", "3 VIEWPORTS"))
d8.append(box(45, 465, 1070, 135, "Protocolo de Validación con Usuarios Reales (DISTORSIONCL SPA · 4 Sesiones Fechadas · SUS = 87,5/100)", [
    "• Perfil 1: Amaro Artiaga (Operador FOH, 10 Oct / 24 Oct / 08 Nov / 19 Nov 2026) -> Presets 1-clic, Postes RIC 10, DJM 17 LEDs",
    "• Perfil 2: Cristián Morales (Chofer y Bodeguero, 24 Oct y 19 Nov 2026) -> Checklist sin truncar, Ley 20.949 (>25 kg) y Furgón Cerrado",
    "• Métrica antes/después: Tiempo de cubicación eléctrica y acústica bajó de 14 min (planilla manual) a 2 min 15 s en Stage Plan"
], "#ffffff", "#1F497D", "VALIDACIÓN EMPÍRICA"))

d8.append(arrow(582, 220, 582, 270, "Física/UI", "#c81e1e", "arr-red"))
d8.append(arrow(802, 220, 952, 270, "Viewports", "#059669", "arr-green"))
d8.append(arrow(142, 220, 210, 270, "Router", "#1F497D", "arr-navy"))
write_diagram("diag-08-mapa-navegacion-ux", "SECCIÓN 3 · DISEÑO UX/UI Y NAVEGACIÓN", "Mapa de Navegación Cockpit (5 Rutas), Coherencia Visual y Validación en 3 Viewports", "\n".join(d8))

print("ALL 8 DIAGRAMS GENERATED SUCCESSFULLY")
