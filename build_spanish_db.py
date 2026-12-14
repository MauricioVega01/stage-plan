import sqlite3
import os
import json
import hashlib

def create_and_seed_spanish_db(db_path):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = OFF;")

    old_tables = [
        "shared_links", "rider_calculations", "venues", "users",
        "enlaces_compartidos", "calculos_rider", "recintos", "usuarios"
    ]
    for tbl in old_tables:
        cur.execute(f"DROP TABLE IF EXISTS {tbl};")

    cur.execute("PRAGMA foreign_keys = ON;")

    # DDL en Español (sincronizado con schema.prisma + índices en FKs y restricciones de integridad)
    cur.execute("""
    CREATE TABLE usuarios (
        id TEXT PRIMARY KEY,
        correo TEXT UNIQUE NOT NULL,
        clave_hash TEXT NOT NULL,
        nombre TEXT NOT NULL,
        rol TEXT NOT NULL DEFAULT 'OPERADOR_FOH' CHECK (rol IN ('ADMINISTRADOR', 'OPERADOR_FOH', 'INVITADO_CHOFER')),
        intentos_fallidos INTEGER NOT NULL DEFAULT 0,
        bloqueado_hasta DATETIME,
        fecha_creacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        fecha_actualizacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cur.execute("""
    CREATE TABLE recintos (
        id TEXT PRIMARY KEY,
        usuario_id TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
        nombre TEXT NOT NULL,
        ancho_metros REAL NOT NULL CHECK (ancho_metros > 0),
        largo_metros REAL NOT NULL CHECK (largo_metros > 0),
        alto_metros REAL NOT NULL CHECK (alto_metros > 0),
        tipo_entorno TEXT NOT NULL,
        distancia_electrica_metros REAL NOT NULL CHECK (distancia_electrica_metros > 0),
        fecha_creacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        fecha_actualizacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """)
    cur.execute("CREATE INDEX idx_recintos_usuario_id ON recintos(usuario_id);")

    cur.execute("""
    CREATE TABLE calculos_rider (
        id TEXT PRIMARY KEY,
        usuario_id TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
        recinto_id TEXT NOT NULL REFERENCES recintos(id) ON DELETE CASCADE,
        version_motor TEXT NOT NULL,
        entrada_rider TEXT NOT NULL,
        parametros_usados TEXT NOT NULL,
        resultados_calculados TEXT NOT NULL,
        alertas_snapshot TEXT NOT NULL,
        fecha_creacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """)
    cur.execute("CREATE INDEX idx_calculos_usuario_id ON calculos_rider(usuario_id);")
    cur.execute("CREATE INDEX idx_calculos_recinto_id ON calculos_rider(recinto_id);")

    cur.execute("""
    CREATE TABLE enlaces_compartidos (
        id TEXT PRIMARY KEY,
        usuario_id TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
        calculo_rider_id TEXT NOT NULL REFERENCES calculos_rider(id) ON DELETE CASCADE,
        token TEXT UNIQUE NOT NULL,
        fecha_expiracion DATETIME NOT NULL,
        esta_revocado BOOLEAN NOT NULL DEFAULT 0,
        fecha_creacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """)
    cur.execute("CREATE INDEX idx_enlaces_usuario_id ON enlaces_compartidos(usuario_id);")
    cur.execute("CREATE INDEX idx_enlaces_calculo_id ON enlaces_compartidos(calculo_rider_id);")

    # Semillas con marcas temporales realistas diferenciadas por evento
    t_user = "2026-11-20T14:15:22.110Z"
    t_venue1 = "2026-11-22T18:30:10.450Z"
    t_venue2 = "2026-11-24T11:05:44.820Z"
    t_calc1 = "2026-11-25T19:42:18.305Z"
    t_calc2 = "2026-11-26T16:10:09.612Z"
    t_exp = "2026-12-03T19:42:18.305Z"

    user_id = "c4b7f910-8a2e-4d3a-9b12-01f4e8a9c101"
    cur.execute("""
    INSERT INTO usuarios (id, correo, clave_hash, nombre, rol, fecha_creacion, fecha_actualizacion)
    VALUES (?, ?, ?, ?, ?, ?, ?);
    """, (
        user_id,
        "mauricio.vega@distorsioncl.cl",
        "$2b$12$K8p3mW7qL2vX9nZ4rT6yU.eJ1hF5dC0bA8sV3gM9kP2wR7xY4zQ6e",
        "Mauricio Vega Castillo",
        "OPERADOR_FOH",
        t_user,
        t_user
    ))

    venue_curacavi = "7e12a401-3c9b-41d2-a845-90b2c3d4e501"
    venue_bellavista = "9a34c602-5e1d-48f3-b912-11c4d5e6f702"

    cur.execute("""
    INSERT INTO recintos (id, usuario_id, nombre, ancho_metros, largo_metros, alto_metros, tipo_entorno, distancia_electrica_metros, fecha_creacion, fecha_actualizacion)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (
        venue_curacavi,
        user_id,
        "Centro de Eventos Curacaví (Parcela Los Olivos)",
        14.0,
        25.0,
        4.5,
        "OUTDOOR_PARCELA",
        45.0,
        t_venue1,
        t_venue1
    ))

    cur.execute("""
    INSERT INTO recintos (id, usuario_id, nombre, ancho_metros, largo_metros, alto_metros, tipo_entorno, distancia_electrica_metros, fecha_creacion, fecha_actualizacion)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (
        venue_bellavista,
        user_id,
        "Club Subterráneo Bellavista",
        10.0,
        18.0,
        3.2,
        "INDOOR",
        15.0,
        t_venue2,
        t_venue2
    ))

    # Cálculo 1: Sistema 100% ACTIVO en Curacaví (2x500W + 2x800W = 2.600W exactos, 0 Speakon, temp 20°C rho=0.0175, L=45m, S=4.0mm2 -> dV=5.58V / 2.54%)
    calc_id_1 = "calc_curacavi_001"
    rider_input_1 = {
        "audio": {
            "systemType": "ACTIVE",
            "activeTops": [{"model": "RCF ART 715-A", "wattsRms": 500, "count": 2}],
            "activeSubs": [{"model": "RCF SUB 8003-AS", "wattsRms": 800, "count": 2}]
        },
        "supply": {
            "type": "GRID_220V",
            "breakerAmps": 16,
            "lineVoltage": 220
        },
        "dmx38": {
            "neighborDistanceMeters": 30,
            "scheduleShift": "NIGHTTIME_21_07",
            "legalLimitDba": 45
        }
    }
    params_used_1 = {
        "conductorMaterial": "COPPER",
        "tempOperatingC": 20,
        "copperResistivityOhmMm2M": 0.0175,
        "safetyMarginPct": 20,
        "maxVoltageDropPct": 3.0,
        "soundSpeedMs": 343.2
    }
    calculated_results_1 = {
        "totalWatts": 2600,
        "nominalAmps": 11.82,
        "designAmps": 14.18,
        "electricalSummary": {
            "recommendedSectionMm2": 4.0,
            "voltageDropVolts": 5.58,
            "voltageDropPct": 2.54,
            "secCompliant": 1,
            "normativeRule": "Pliego SEC RIC N° 03 (ΔV <= 3%)",
            "lineDivider": {
                "line1SubsWatts": 1600,
                "line1SubsAmps": 8.73,
                "line2TopsWatts": 1000,
                "line2TopsAmps": 5.45
            }
        },
        "acousticSummary": {
            "monoClusterCentral": True,
            "clusterGainDb": 6.0,
            "delayTowerHaasMs": 29.14,
            "splFront1m": 128.0,
            "splBack25m": 100.0,
            "sweetSpotDba": "96-102 dBA"
        },
        "cablingLogistics": {
            "xlrCablesRequired": 4,
            "speakonCablesRequired": 0,
            "powerExtensions40mm2": 2,
            "weightTotalKg": 18.5,
            "leyDelSacoCompliant": True
        }
    }
    alerts_1 = [
        {"level": "INFO", "code": "RIC03_OK", "message": "Caída de tensión 2,54% (5,58 V) dentro del límite máximo de 3% SEC con sección 4,0 mm² para 45 m a 20 °C."},
        {"level": "INFO", "code": "HAAS_DELAY_SET", "message": "Alineación acústica frontal y clúster central mono (+6 dB) verificada a c = 343,2 m/s."}
    ]

    cur.execute("""
    INSERT INTO calculos_rider (id, usuario_id, recinto_id, version_motor, entrada_rider, parametros_usados, resultados_calculados, alertas_snapshot, fecha_creacion)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (
        calc_id_1,
        user_id,
        venue_curacavi,
        "4.0.0",
        json.dumps(rider_input_1),
        json.dumps(params_used_1),
        json.dumps(calculated_results_1),
        json.dumps(alerts_1),
        t_calc1
    ))

    # Cálculo 2: Sistema PASIVO en Bellavista (2 Tops pasivos 400W 8Ω + 2 Subs pasivos 800W 8Ω = 2.400W RMS, 4 Speakon NL4, Zeq = 4.0Ω >= 3.2Ω)
    calc_id_2 = "calc_bellavista_002"
    rider_input_2 = {
        "audio": {
            "systemType": "PASSIVE",
            "passiveTops": [{"model": "JBL PRX415M Pasivo", "wattsRms": 400, "impedanceOhms": 8, "count": 2}],
            "passiveSubs": [{"model": "JBL PRX418S Pasivo", "wattsRms": 800, "impedanceOhms": 8, "count": 2}],
            "wiringMode": "PARALLEL_SPEAKON_LINK"
        },
        "supply": {
            "type": "GRID_220V",
            "breakerAmps": 20,
            "lineVoltage": 220
        }
    }
    calculated_results_2 = {
        "totalWatts": 2400,
        "nominalAmps": 10.91,
        "designAmps": 13.09,
        "electricalSummary": {
            "recommendedSectionMm2": 2.5,
            "voltageDropVolts": 2.75,
            "voltageDropPct": 1.25,
            "secCompliant": 1,
            "normativeRule": "Pliego SEC RIC N° 03 (ΔV <= 3%)"
        },
        "acousticSummary": {
            "monoClusterCentral": True,
            "clusterGainDb": 9.0,
            "delayTowerHaasMs": 0.0,
            "sweetSpotDba": "98-103 dBA"
        },
        "cablingLogistics": {
            "xlrCablesRequired": 2,
            "speakonCablesRequired": 4,
            "powerExtensions25mm2": 2,
            "weightTotalKg": 24.0,
            "leyDelSacoCompliant": True
        }
    }
    alerts_2 = [
        {"level": "INFO", "code": "RIC03_OK", "message": "Caída de tensión 1,25% (2,75 V) cumple SEC RIC N° 03 con 2,5 mm² para 15 m."},
        {"level": "INFO", "code": "IMPEDANCE_SAFE", "message": "Impedancia Speakon en paralelo 4,0 Ω >= 3,2 Ω (Etapa Crown XTi 4002 con headroom 1,6x)."}
    ]

    cur.execute("""
    INSERT INTO calculos_rider (id, usuario_id, recinto_id, version_motor, entrada_rider, parametros_usados, resultados_calculados, alertas_snapshot, fecha_creacion)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (
        calc_id_2,
        user_id,
        venue_bellavista,
        "4.0.0",
        json.dumps(rider_input_2),
        json.dumps(params_used_1),
        json.dumps(calculated_results_2),
        json.dumps(alerts_2),
        t_calc2
    ))

    # Enlace compartido con hash SHA-256 real
    token_hash = hashlib.sha256(b"stageplan-curacavi-2026-11-25-dispatch").hexdigest()
    cur.execute("""
    INSERT INTO enlaces_compartidos (id, usuario_id, calculo_rider_id, token, fecha_expiracion, esta_revocado, fecha_creacion)
    VALUES (?, ?, ?, ?, ?, ?, ?);
    """, (
        "d8e1f203-7a4b-4c5d-8e6f-22a3b4c5d603",
        user_id,
        calc_id_1,
        token_hash,
        t_exp,
        0,
        t_calc1
    ))

    conn.commit()
    conn.close()
    print(f"[OK] Base de datos en espanol creada exitosamente en: {db_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    paths = [
        os.path.join(base_dir, "dev.db"),
        os.path.join(base_dir, "packages", "backend", "prisma", "dev.db"),
        os.path.join(base_dir, "entrega_sumativa_02", "sql", "dev.db"),
    ]
    for p in paths:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        create_and_seed_spanish_db(p)
