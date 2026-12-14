import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const PORT = 3000;
const HOST_URL = `http://127.0.0.1:${PORT}`;
const BASE_URL = `${HOST_URL}/api`;

interface TestResult {
  id: string;
  category: 'FUNCIONAL' | 'SEGURIDAD_OWASP' | 'BORDE' | 'ESTRES';
  name: string;
  expected: string;
  actual: string;
  passed: boolean;
  durationMs: number;
}

const results: TestResult[] = [];

function record(
  id: string,
  category: TestResult['category'],
  name: string,
  expected: string,
  actual: string,
  passed: boolean,
  durationMs: number
) {
  results.push({ id, category, name, expected, actual, passed, durationMs });
  const icon = passed ? 'PASS' : 'FAIL';
  console.log(`[${icon}] ${id} (${category}) - ${name} | ${actual} (${durationMs.toFixed(1)} ms)`);
}

async function waitForHealth(retries = 25): Promise<boolean> {
  for (let i = 0; i < retries; i++) {
    try {
      const res = await fetch(`${HOST_URL}/health`);
      if (res.ok) return true;
    } catch {
      // wait
    }
    await new Promise((r) => setTimeout(r, 300));
  }
  return false;
}

async function main() {
  try {
    const ready = await waitForHealth();
    if (!ready) {
      throw new Error('Backend server did not become healthy in time');
    }

    const ts = Date.now();
    const userAEmail = `qa_a_${ts}@distorsioncl.cl`;
    const userBEmail = `qa_b_${ts}@distorsioncl.cl`;
    const password = 'StagePlan#2026!Secure';

    // 1. Healthcheck
    let t0 = performance.now();
    const healthRes = await fetch(`${HOST_URL}/health`);
    record('PI-01', 'FUNCIONAL', 'Healthcheck API', 'HTTP 200', `HTTP ${healthRes.status}`, healthRes.status === 200, performance.now() - t0);

    // 2. Register User A
    t0 = performance.now();
    const regA = await fetch(`${BASE_URL}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: userAEmail, password, name: 'Operador QA A' }),
    });
    const regAData = (await regA.json()) as any;
    record(
      'PI-02',
      'FUNCIONAL',
      'Registro de usuario sin exponer passwordHash',
      'HTTP 201 sin passwordHash',
      `HTTP ${regA.status}`,
      regA.status === 201 && !regAData.user?.passwordHash,
      performance.now() - t0
    );

    // 3. Login User A
    t0 = performance.now();
    const loginA = await fetch(`${BASE_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: userAEmail, password }),
    });
    const loginAData = (await loginA.json()) as any;
    const tokenA = loginAData.token as string;
    record('PI-03', 'FUNCIONAL', 'Login y emision de JWT', 'HTTP 200 + token', `HTTP ${loginA.status}`, loginA.status === 200 && Boolean(tokenA), performance.now() - t0);

    // 4. Auth /me without token (OWASP A01/A07)
    t0 = performance.now();
    const meNoAuth = await fetch(`${BASE_URL}/auth/me`);
    record('PS-01', 'SEGURIDAD_OWASP', 'Acceso /auth/me sin token JWT', 'HTTP 401', `HTTP ${meNoAuth.status}`, meNoAuth.status === 401, performance.now() - t0);

    // 5. Create Venue
    t0 = performance.now();
    const venueRes = await fetch(`${BASE_URL}/venues`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${tokenA}` },
      body: JSON.stringify({
        name: 'Centro Eventos QA U3',
        environmentType: 'INDOOR',
        widthMeters: 14,
        depthMeters: 18,
        heightMeters: 5.5,
        electricalDistanceMeters: 30,
      }),
    });
    const venueData = (await venueRes.json()) as any;
    const venueId = venueData.id as string;
    record('PI-04', 'FUNCIONAL', 'Creacion de recinto en BD', 'HTTP 201 + id', `HTTP ${venueRes.status}`, venueRes.status === 201 && Boolean(venueId), performance.now() - t0);

    // 6. Valid Rider Calculation
    const validPayload = {
      engineeringParams: {
        nominalVoltage: 220,
        circuitBreakerCapacity: '32',
        copperResistivity: 0.0175,
      },
      rider: {
        audio: {
          systemType: 'ACTIVE',
          activeTops: { rmsWattsPerBox: 500, quantity: 2 },
          activeSubs: { rmsWattsPerBox: 800, quantity: 2 },
        },
        powerSource: { type: 'GRID_220V' },
        lighting: [],
        djBoothNominalWatts: 300,
        hasHighInrushEquipment: false,
      },
    };

    t0 = performance.now();
    const calcRes = await fetch(`${BASE_URL}/venues/${venueId}/calculate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${tokenA}` },
      body: JSON.stringify(validPayload),
    });
    if (calcRes.status !== 201) {
      console.log('PI-05 error body:', await calcRes.text());
    }
    record('PI-05', 'FUNCIONAL', 'Calculo acustico/electrico y persistencia Prisma', 'HTTP 201', `HTTP ${calcRes.status}`, calcRes.status === 201, performance.now() - t0);

    // 7. Edge / Zod Validation (negative width & invalid breaker)
    t0 = performance.now();
    const badVenue = await fetch(`${BASE_URL}/venues`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${tokenA}` },
      body: JSON.stringify({ name: 'X', venueType: 'INDOOR', widthMeters: -10, depthMeters: 0 }),
    });
    record('PB-01', 'BORDE', 'Validacion Zod con dimensiones negativas/cero', 'HTTP 400', `HTTP ${badVenue.status}`, badVenue.status === 400, performance.now() - t0);

    // 8. Anti-IDOR (User B accessing User A's venue)
    await fetch(`${BASE_URL}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: userBEmail, password, name: 'Operador QA B' }),
    });
    const loginB = await fetch(`${BASE_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: userBEmail, password }),
    });
    const tokenB = ((await loginB.json()) as any).token as string;

    t0 = performance.now();
    const idorRes = await fetch(`${BASE_URL}/venues/${venueId}`, {
      headers: { Authorization: `Bearer ${tokenB}` },
    });
    record('PS-02', 'SEGURIDAD_OWASP', 'Proteccion Anti-IDOR entre usuarios', 'HTTP 404', `HTTP ${idorRes.status}`, idorRes.status === 404, performance.now() - t0);

    // 9. Rate Limit / Brute Force on Login (OWASP A07)
    t0 = performance.now();
    const bruteStatuses: number[] = [];
    for (let i = 0; i < 11; i++) {
      const r = await fetch(`${BASE_URL}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: userBEmail, password: 'WrongPassword123!' }),
      });
      bruteStatuses.push(r.status);
    }
    const has423Or429 = bruteStatuses.includes(423) || bruteStatuses.includes(429);
    record('PS-03', 'SEGURIDAD_OWASP', 'Bloqueo fuerza bruta y Rate Limit (11 intentos)', 'HTTP 423/429', `Statuses: [${bruteStatuses.join(',')}]`, has423Or429, performance.now() - t0);

    // 10. Stress / Concurrency Test: 40 concurrent /calculate requests
    const CONCURRENCY = 40;
    t0 = performance.now();
    const latencies: number[] = [];
    const stressPromises = Array.from({ length: CONCURRENCY }, async () => {
      const reqStart = performance.now();
      const r = await fetch(`${BASE_URL}/venues/${venueId}/calculate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${tokenA}` },
        body: JSON.stringify(validPayload),
      });
      latencies.push(performance.now() - reqStart);
      return r.status;
    });
    const stressStatuses = await Promise.all(stressPromises);
    const totalStressMs = performance.now() - t0;
    latencies.sort((a, b) => a - b);
    const avgMs = latencies.reduce((a, b) => a + b, 0) / latencies.length;
    const p95Ms = latencies[Math.floor(latencies.length * 0.95)];
    const all201 = stressStatuses.every((s) => s === 201);
    record(
      'PE-01',
      'ESTRES',
      `Prueba de estres (${CONCURRENCY} peticiones concurrentes /calculate)`,
      '40/40 HTTP 201',
      `${stressStatuses.filter((s) => s === 201).length}/${CONCURRENCY} OK | avg=${avgMs.toFixed(1)}ms, p95=${p95Ms.toFixed(1)}ms, total=${totalStressMs.toFixed(1)}ms`,
      all201,
      totalStressMs
    );

    const summary = {
      timestamp: new Date().toISOString(),
      totalTests: results.length,
      passed: results.filter((r) => r.passed).length,
      failed: results.filter((r) => !r.passed).length,
      stressMetrics: {
        concurrency: CONCURRENCY,
        avgMs: Number(avgMs.toFixed(2)),
        p95Ms: Number(p95Ms.toFixed(2)),
        minMs: Number(latencies[0].toFixed(2)),
        maxMs: Number(latencies[latencies.length - 1].toFixed(2)),
        totalMs: Number(totalStressMs.toFixed(2)),
      },
      results,
    };

    fs.writeFileSync('u3_qa_results.json', JSON.stringify(summary, null, 2), 'utf-8');
    console.log('\nSaved u3_qa_results.json');
    if (summary.failed > 0) {
      process.exitCode = 1;
    }
  } finally {
    // daemon managed externally
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
