# Guía Rápida de Verificación Local - STAGE PLAN (Evaluación Sumativa 2)

**Estudiante:** Mauricio Vega Castillo  
**Asignatura:** Proyecto Integrado (`TIHV43`) · **Sección:** `C1` · **Grupo:** `G10` · **Sede:** INACAP Maipú  
**Docente:** Manuel Rojas  
**Empresa Contraparte:** DISTORSIONCL SPA (Operador FOH: Amaro Artiaga · Logística: Cristián Morales)  
**Repositorio GitHub:** https://github.com/MauricioVega01/stage-plan

---

## 1. Contenido del Paquete Entregable

1. **`Proyecto_Integrado_U2_Mauricio_Vega_G10_FINAL.docx`**: Informe oficial de la Evaluación Sumativa 2 sobre plantilla institucional INACAP 2026.
2. **`codigo_fuente/`**: Código fuente completo y verificable del monorepo TypeScript (`@stageplan/shared`, `@stageplan/backend`, `@stageplan/frontend`).
3. **`sql/dev.db`**: Base de datos física SQLite 3 con 4 tablas normalizadas en 3FN en español (`usuarios`, `recintos`, `calculos_rider`, `enlaces_compartidos`), índices explícitos en todas las claves foráneas y **2 cálculos semilla físicamente coherentes**:
   - `calc_curacavi_001`: Sistema 100% **ACTIVO** (`2×500 W + 2×800 W = 2.600 W` exactos, `0` cables Speakon, temperatura de conductor `20 °C` con $\rho = 0,0175\ \Omega\cdot\text{mm}^2/\text{m}$, `45 m`, sección `4,0 mm²`, caída $\Delta V = 5,58\text{ V} / 2,54\% \le 3\%$).
   - `calc_bellavista_002`: Sistema 100% **PASIVO** (`2×400 W + 2×800 W = 2.400 W`, `4` cables Speakon NL4 con impedancia equivalente $Z_{eq} = 4,0\ \Omega \ge 3,2\ \Omega$, `15 m`, sección `2,5 mm²`, caída $\Delta V = 1,25\%$).
4. **`sql/schema_stageplan_pg16.sql`**: Script DDL objetivo para PostgreSQL 16 (Unidad 3) con 12 tablas, códigos de rol unificados (`OPERADOR_FOH`, `ADMINISTRADOR`, `INVITADO_CHOFER`) y trigger PL/pgSQL `fn_validate_sec_and_impedance()` depurado.
5. **`diagrams/`**: Los 8 diagramas de arquitectura 4+1, cronograma CPM/Kanban, DER y navegación en formatos `.png`, `.svg` y `.html`.
6. **`prototipo/capturas/`**: Capturas reales del prototipo funcional en escritorio (`1440×900`), tablet (`768×1024`), móvil (`412×1180`) y mosaico consolidado (`prototipo-mosaico-stageplan.png`).

---

## 2. Cómo Ejecutar las Pruebas Unitarias, Cobertura v8 y el Prototipo Interactivos

Dentro de la carpeta `codigo_fuente/` (o en la raíz del repositorio):

```bash
# 1. Instalar dependencias de los 3 workspaces (si no están instaladas)
npm install

# 2. Ejecutar las 11 suites y 81 pruebas unitarias TDD en Vitest con reporte de cobertura v8 (96,95% líneas)
npx --workspace=@stageplan/shared vitest run --coverage.enabled=true --coverage.reporter=text

# 3. Levantar el prototipo interactivo Frontend Vue 3 + Backend Express/Prisma simultáneamente
npm run dev
```

- **Frontend interactivo (5 rutas Vue Router):** `http://localhost:5173/auth`, `/recinto`, `/equipos`, `/plano-2d`, `/reporte`
- **API REST Backend Express + Prisma:** `http://localhost:3000/health`
