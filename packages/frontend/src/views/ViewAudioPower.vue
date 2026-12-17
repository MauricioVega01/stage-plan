<template>
  <div class="min-h-full lg:h-full w-full p-2.5 sm:p-3 lg:p-4 grid grid-cols-1 lg:grid-cols-12 gap-3 lg:gap-4 lg:overflow-hidden font-sans pb-6 lg:pb-4">
    <!-- PANEL IZQUIERDO: RACK MODULAR DE AUDIO (Cajas Tops & Sub-Bajos) -->
    <div class="lg:col-span-7 lg:h-full flex flex-col space-y-2.5 lg:overflow-y-auto pr-0.5">
      <!-- Sección Tops (Rack 19" Azul Audio) -->
      <div class="cockpit-card p-3 shadow-xl space-y-2 relative overflow-hidden">
        <div class="absolute top-0 left-0 w-1 h-full bg-blue-500"></div>
        <div class="flex items-center justify-between border-b border-zinc-800/80 pb-1.5">
          <div class="flex items-center gap-1.5">
            <span class="text-xs"></span>
            <h3 class="text-[11px] font-black tracking-wider text-white uppercase font-mono">
              Cajas Acústicas Medios/Agudos (Tops)
            </h3>
          </div>
          <div class="flex items-center gap-1.5">
            <button
              v-if="topBatches.length > 1"
              type="button"
              @click="removeTopBatch(topBatches.length - 1)"
              class="px-2 py-0.5 rounded bg-red-600/20 hover:bg-red-600/30 border border-red-500/40 text-red-300 font-mono text-[10px] font-bold transition flex items-center gap-1 cursor-pointer"
            >
              <span>−</span> Quitar Lote
            </button>
            <button
              type="button"
              @click="addTopBatch"
              class="px-2 py-0.5 rounded bg-blue-600/20 hover:bg-blue-600/30 border border-blue-500/40 text-blue-300 font-mono text-[10px] font-bold transition flex items-center gap-1 cursor-pointer"
            >
              <span>+</span> Agregar Lote
            </button>
          </div>
        </div>

        <!-- Lista de Lotes de Tops -->
        <div class="space-y-1.5">
          <div
            v-for="(batch, idx) in topBatches"
            :key="batch.id"
            class="bg-[#10131d] border border-zinc-800/90 rounded-lg p-2 grid grid-cols-12 gap-2 items-center font-mono text-xs"
          >
            <!-- Cantidad & Tipo Activa/Pasiva -->
            <div class="col-span-12 sm:col-span-4 flex items-center gap-1.5">
              <div class="flex items-center border border-zinc-700/80 rounded-md overflow-hidden bg-zinc-900 h-7">
                <button
                  type="button"
                  @click="batch.quantity = Math.max(1, (batch.quantity || 1) - 1); onBatchRmsChange(batch)"
                  class="px-2 bg-zinc-800 hover:bg-zinc-700 text-zinc-300 font-bold h-full text-xs"
                >
                  -
                </button>
                <span class="px-2 font-bold text-white min-w-[24px] text-center text-xs">
                  {{ batch.quantity }}
                </span>
                <button
                  type="button"
                  @click="batch.quantity = (batch.quantity || 1) + 1; onBatchRmsChange(batch)"
                  class="px-2 bg-zinc-800 hover:bg-zinc-700 text-zinc-300 font-bold h-full text-xs"
                >
                  +
                </button>
              </div>
              <select
                v-model="batch.systemType"
                @change="resetValidation"
                class="bg-zinc-900 border border-zinc-700/80 rounded-md px-1.5 h-7 text-white font-bold text-[10px] cursor-pointer"
              >
                <option value="ACTIVE">Activa</option>
                <option value="PASSIVE">Pasiva</option>
              </select>
            </div>

            <!-- Modelo / Cono + Preset Rápido -->
            <div class="col-span-6 sm:col-span-4 space-y-1">
              <select
                @change="(e) =>applySpeakerPreset(batch, (e.target as HTMLSelectElement).value, 'top', e.target as HTMLSelectElement)"
                class="w-full bg-zinc-950 border border-blue-900/50 rounded px-1.5 h-5 text-[9px] text-blue-300 font-bold cursor-pointer focus:outline-none focus:border-blue-500"
              >
                <option value="">Plantilla rápida Top…</option>
                <option value="top12_500">Top 12" · 500W RMS / 1000W Peak</option>
                <option value="top15_800">Top 15" · 800W RMS / 1600W Peak</option>
                <option value="line_array_1000">Line Array · 1000W RMS / 2000W Peak</option>
              </select>
              <input
                v-model="batch.modelLabel"
                type="text"
                placeholder="Modelo / Cono"
                class="w-full bg-zinc-900/90 border border-zinc-700/80 rounded-md px-2 h-7 text-white placeholder:text-zinc-600 text-xs focus:outline-none focus:border-blue-500"
              />
            </div>

            <!-- Watts RMS y Peak -->
            <div class="col-span-5 sm:col-span-3 flex items-center gap-1.5">
              <div class="flex-1">
                <span class="text-[8px] text-zinc-500 uppercase block font-bold">RMS (W)</span>
                <input
                  v-model.number="batch.rmsWatts"
                  @input="onBatchRmsChange(batch)"
                  type="number"
                  step="50"
                  class="w-full bg-zinc-900/90 border border-zinc-700/80 rounded-md px-1.5 h-6 text-white font-bold text-[11px] focus:outline-none focus:border-blue-500"
                />
              </div>
              <div class="flex-1">
                <span class="text-[8px] text-zinc-500 uppercase block font-bold">Peak (W)</span>
                <input
                  v-model.number="batch.peakWatts"
                  @input="resetValidation"
                  type="number"
                  step="50"
                  class="w-full bg-zinc-900/90 border border-zinc-700/80 rounded-md px-1.5 h-6 text-amber-400 font-bold text-[11px] focus:outline-none focus:border-amber-500"
                />
              </div>
            </div>

            <!-- Eliminar Lote -->
            <div class="col-span-1 text-right">
              <button
                v-if="topBatches.length >1"
                type="button"
                @click="removeTopBatch(idx)"
                class="text-zinc-500 hover:text-red-400 font-bold px-1 text-xs cursor-pointer"
                title="Eliminar lote"
              >
                ✕
              </button>
            </div>
          </div>
        </div>

        <!-- Telemetría Tops -->
        <div class="flex items-center justify-between text-[10px] font-mono text-zinc-400 pt-1 border-t border-zinc-800/60">
          <span>Total Tops: <strong class="text-white">{{ totalTopsCount }}</strong>cajas</span>
          <span>Potencia: <strong class="text-blue-400">{{ totalTopsRmsWatts }}W RMS</strong> / {{ totalTopsPeakWatts }}W Peak</span>
        </div>
      </div>

      <!-- Sección Subwoofers (Rack 19" Ámbar Graves) -->
      <div class="cockpit-card p-3 shadow-xl space-y-2 relative overflow-hidden">
        <div class="absolute top-0 left-0 w-1 h-full bg-amber-500"></div>
        <div class="flex items-center justify-between border-b border-zinc-800/80 pb-1.5">
          <div class="flex items-center gap-1.5">
            <span class="text-xs"></span>
            <h3 class="text-[11px] font-black tracking-wider text-white uppercase font-mono">
              Subwoofers / Graves (Subs)
            </h3>
          </div>
          <div class="flex items-center gap-1.5">
            <button
              v-if="subBatches.length > 0"
              type="button"
              @click="removeSubBatch(subBatches.length - 1)"
              class="px-2 py-0.5 rounded bg-red-600/20 hover:bg-red-600/30 border border-red-500/40 text-red-300 font-mono text-[10px] font-bold transition flex items-center gap-1 cursor-pointer"
            >
              <span>−</span> Quitar Lote
            </button>
            <button
              type="button"
              @click="addSubBatch"
              class="px-2 py-0.5 rounded bg-amber-600/20 hover:bg-amber-600/30 border border-amber-500/40 text-amber-300 font-mono text-[10px] font-bold transition flex items-center gap-1 cursor-pointer"
            >
              <span>+</span> Agregar Lote
            </button>
          </div>
        </div>

        <!-- Lista de Lotes de Subs -->
        <div class="space-y-1.5">
          <div
            v-for="(batch, idx) in subBatches"
            :key="batch.id"
            class="bg-[#10131d] border border-zinc-800/90 rounded-lg p-2 grid grid-cols-12 gap-2 items-center font-mono text-xs"
          >
            <!-- Cantidad & Tipo -->
            <div class="col-span-12 sm:col-span-3 flex items-center gap-1.5">
              <div class="flex items-center border border-zinc-700/80 rounded-md overflow-hidden bg-zinc-900 h-7">
                <button
                  type="button"
                  @click="batch.quantity = Math.max(1, (batch.quantity || 1) - 1); onBatchRmsChange(batch)"
                  class="px-2 bg-zinc-800 hover:bg-zinc-700 text-zinc-300 font-bold h-full text-xs"
                >
                  -
                </button>
                <span class="px-2 font-bold text-white min-w-[24px] text-center text-xs">
                  {{ batch.quantity }}
                </span>
                <button
                  type="button"
                  @click="batch.quantity = (batch.quantity || 1) + 1; onBatchRmsChange(batch)"
                  class="px-2 bg-zinc-800 hover:bg-zinc-700 text-zinc-300 font-bold h-full text-xs"
                >
                  +
                </button>
              </div>
              <select
                v-model="batch.systemType"
                @change="resetValidation"
                class="bg-zinc-900 border border-zinc-700/80 rounded-md px-1.5 h-7 text-white font-bold text-[10px] cursor-pointer"
              >
                <option value="ACTIVE">Activo</option>
                <option value="PASSIVE">Pasivo</option>
              </select>
            </div>

            <!-- Modelo / Cono + Preset Rápido -->
            <div class="col-span-7 sm:col-span-5 space-y-1">
              <select
                @change="(e) =>applySpeakerPreset(batch, (e.target as HTMLSelectElement).value, 'sub', e.target as HTMLSelectElement)"
                class="w-full bg-zinc-950 border border-amber-900/50 rounded px-1.5 h-5 text-[9px] text-amber-300 font-bold cursor-pointer focus:outline-none focus:border-amber-500"
              >
                <option value="">Plantilla rápida Sub…</option>
                <option value="sub15_600">Sub 15" · 600W RMS / 1200W Peak</option>
                <option value="sub18_800">Sub 18" · 800W RMS / 1600W Peak</option>
                <option value="sub18_1000">Sub 18" Pro · 1000W RMS / 2000W Peak</option>
                <option value="sub2x18_1600">Doble 18" · 1600W RMS / 3200W Peak</option>
              </select>
              <input
                v-model="batch.modelLabel"
                type="text"
                placeholder="Subwoofer / Cono"
                class="w-full bg-zinc-900/90 border border-zinc-700/80 rounded-md px-2 h-7 text-white placeholder:text-zinc-600 text-xs focus:outline-none focus:border-amber-500"
              />
            </div>

            <!-- Watts RMS y Peak -->
            <div class="col-span-5 sm:col-span-3 flex items-center gap-1.5">
              <div class="flex-1">
                <span class="text-[8px] text-zinc-500 uppercase block font-bold">RMS (W)</span>
                <input
                  v-model.number="batch.rmsWatts"
                  @input="onBatchRmsChange(batch)"
                  type="number"
                  step="50"
                  class="w-full bg-zinc-900/90 border border-zinc-700/80 rounded-md px-1.5 h-6 text-white font-bold text-[11px] focus:outline-none focus:border-amber-500"
                />
              </div>
              <div class="flex-1">
                <span class="text-[8px] text-zinc-500 uppercase block font-bold">Peak (W)</span>
                <input
                  v-model.number="batch.peakWatts"
                  @input="resetValidation"
                  type="number"
                  step="50"
                  class="w-full bg-zinc-900/90 border border-zinc-700/80 rounded-md px-1.5 h-6 text-amber-400 font-bold text-[11px] focus:outline-none focus:border-amber-500"
                />
              </div>
            </div>

            <!-- Eliminar Lote -->
            <div class="col-span-1 text-right">
              <button
                type="button"
                @click="removeSubBatch(idx)"
                class="text-zinc-500 hover:text-red-400 font-bold px-1 text-xs cursor-pointer"
                title="Eliminar lote"
              >
                ✕
              </button>
            </div>
          </div>
        </div>

        <!-- Telemetría Subs -->
        <div class="flex items-center justify-between text-[10px] font-mono text-zinc-400 pt-1 border-t border-zinc-800/60">
          <span>Total Subs: <strong class="text-white">{{ totalSubsCount }}</strong>bajos</span>
          <span>Potencia: <strong class="text-amber-400">{{ totalSubsRmsWatts }}W RMS</strong> / {{ totalSubsPeakWatts }}W Peak</span>
        </div>
      </div>

      <!-- Card Rack de Potencias Sugerido (si hay cajas pasivas) -->
      <div
        v-if="powerAmpSizing.hasPassiveUnits"
        class="cockpit-card p-2.5 sm:p-3 shadow-xl space-y-1.5 relative overflow-hidden border border-indigo-700/60 bg-gradient-to-r from-indigo-950/40 to-purple-950/30"
      >
        <div class="absolute top-0 left-0 w-1 h-full bg-indigo-500"></div>
        <div class="flex items-center justify-between border-b border-indigo-800/60 pb-1">
          <div class="flex items-center gap-1.5">
            <span class="text-xs"></span>
            <h3 class="text-[11px] font-black tracking-wider text-indigo-300 uppercase font-mono">
              Rack de Potencias Sugerido (Cajas Pasivas)
            </h3>
          </div>
          <span class="text-[9px] font-bold px-1.5 py-0.5 rounded bg-indigo-900/60 text-indigo-200 border border-indigo-600/60 font-mono">
            {{ powerAmpSizing.totalAmplifiersCount }}x Amp 19"
          </span>
        </div>

        <div class="grid grid-cols-2 gap-2 text-[10px] font-mono">
          <div>
            <span class="text-zinc-500 text-[8px] uppercase block">Carga Eléctrica Rack:</span>
            <span class="font-bold text-white">+{{ powerAmpSizing.totalAdditionalAcPowerWatts }} W (AC 220V)</span>
          </div>
          <div>
            <span class="text-zinc-500 text-[8px] uppercase block">Criterio Headroom:</span>
            <span class="font-bold text-indigo-300">1.6x RMS (Peaks limpios)</span>
          </div>
        </div>

        <div class="text-[9px] font-mono text-zinc-300 bg-black/40 p-1.5 rounded border border-indigo-900/40">
          <span class="text-indigo-400 font-bold">Modelos recomendados: </span>
          <span>{{ powerAmpSizing.suggestedRackModels.join(' · ') }}</span>
        </div>
      </div>

      <!-- Configuración de Impedancia Speakon (Solo cuando hay cajas pasivas) -->
      <div class="cockpit-card p-2.5 sm:p-3 shadow-xl grid grid-cols-1 gap-2.5 font-mono text-[10px] border border-zinc-800/90">
        <div v-if="hasPassiveSpeakers" class="bg-[#10131d] p-2 rounded-lg border border-zinc-800">
          <span class="text-zinc-400 font-bold uppercase text-[8.5px] flex items-center mb-1">
             Modo Cableado Speakon & Impedancia
            <InfoBadge
              title="Cableado Speakon & Impedancia"
              simpleExplanation="Define si las cajas pasivas van en canales separados (8 Ω) o en paralelo (4 Ω) para evitar sobrecargar el amplificador."
              goldenRule="Nunca bajes de 3,2 Ω reales en paralelo."
            />
          </span>
          <select
            v-model="passiveWiringMode"
            class="w-full cockpit-input h-7 text-[10px] font-bold cursor-pointer"
          >
            <option value="INDEPENDENT_CHANNELS">Canales Independientes (8 Ω seguro)</option>
            <option value="PARALLEL_SPEAKON_LINK">Paralelo Speakon NL4 (4 Ω · Alerta &lt; 3,2 Ω)</option>
          </select>
        </div>
        <div v-else class="bg-emerald-950/20 p-2 rounded-lg border border-emerald-800/40 flex items-center justify-between gap-2">
          <span class="text-emerald-300 font-bold text-[9.5px]">
            ✓ Sistema 100% Activo: Señal de línea XLR/TRS (Impedancia Speakon no aplica)
          </span>
        </div>
      </div>
    </div>

    <!-- PANEL DERECHO: ENERGÍA, FUENTE Y TACÓMETRO DE CARGA (HUD) -->
    <div class="lg:col-span-5 h-full bg-[#08090e] border border-zinc-800/90 rounded-xl p-3.5 flex flex-col justify-between shadow-2xl relative overflow-hidden font-mono text-xs">
      <div>
        <div class="flex items-center justify-between pb-2 border-b border-zinc-800/80 mb-3">
          <div class="flex items-center gap-1.5">
            <span class="w-2 h-2 rounded-full bg-amber-400"></span>
            <h3 class="font-bold text-white uppercase tracking-wider text-[11px] flex items-center">
              Alimentación & Protección SEC
              <InfoBadge
                title="Alimentación & Protección SEC (RIC N° 03)"
                simpleExplanation="Calcula la caída de tensión según la distancia del cable y separa las líneas L1 (Sub Bajos) y L2 (Cajas Top/Cabina) para proteger los equipos."
                goldenRule="La caída de tensión no debe superar el 3%."
              />
            </h3>
          </div>
          <span class="text-zinc-500 text-[9px] uppercase">Cálculo RIC 03 / RIC 10</span>
        </div>

        <!-- Tipo de Fuente -->
        <div class="space-y-2.5 mb-3">
          <div>
            <label class="cockpit-label">Tipo de Suministro Eléctrico</label>
            <select
              v-model="powerSource.type"
              @change="resetValidation"
              class="w-full cockpit-input cursor-pointer font-bold"
            >
              <option value="GRID_220V">Red Eléctrica 220V Fija (Enchufe Domiciliario / Comercial)</option>
              <option value="GENERATOR_WATTS">Generador a Gasolina (Potencia en Watts)</option>
              <option value="GENERATOR_KVA">Generador Diésel / Industrial (Potencia en kVA)</option>
            </select>
          </div>

          <!-- Parámetros de la Fuente (Grid) -->
          <div v-if="powerSource.type === 'GRID_220V'" class="grid grid-cols-2 gap-2.5">
            <div>
              <label class="cockpit-label">Disyuntor (Breaker)</label>
              <select
                v-model="powerSource.circuitBreakerAmps"
                @change="resetValidation"
                class="w-full cockpit-input font-bold cursor-pointer"
              >
                <option value="10">10A (Casa Estándar)</option>
                <option value="16">16A (Embutido Reforzado)</option>
                <option value="20">20A (Comercial)</option>
                <option value="25">25A (Industrial Ligero)</option>
                <option value="32">32A (Empalme CEE)</option>
              </select>
            </div>
            <div>
              <label class="cockpit-label">Régimen Volumen</label>
              <select
                v-model="powerSource.driveRegime"
                @change="resetValidation"
                class="w-full cockpit-input font-bold cursor-pointer"
              >
                <option value="MAX_TECHNO_1_3">Techno / Drop Máximo</option>
                <option value="STANDARD_CLUB_1_5">Club Estándar</option>
                <option value="MODERATE_1_8">Moderado / Cóctel</option>
              </select>
            </div>
          </div>

          <!-- Parámetros Generador Watts -->
          <div v-else-if="powerSource.type === 'GENERATOR_WATTS'" class="space-y-1.5">
            <div class="grid grid-cols-2 gap-2.5">
              <div>
                <label class="cockpit-label">Capacidad Surge (W)</label>
                <input
                  v-model.number="powerSource.generatorSurgeWatts"
                  @input="resetValidation"
                  type="number"
                  placeholder="Ej. 3500"
                  class="w-full cockpit-input font-bold text-amber-300"
                />
              </div>
              <div>
                <label class="cockpit-label">Régimen Volumen</label>
                <select
                  v-model="powerSource.driveRegime"
                  @change="resetValidation"
                  class="w-full cockpit-input font-bold cursor-pointer"
                >
                  <option value="MAX_TECHNO_1_3">Techno / Drop Máximo</option>
                  <option value="STANDARD_CLUB_1_5">Club Estándar</option>
                </select>
              </div>
            </div>
            <div class="text-[8.5px] font-mono text-zinc-400 bg-[#0b0d14] border border-zinc-800/80 rounded px-2 py-1 flex flex-wrap justify-between gap-1">
              <span>Nominal estimada: <strong class="text-zinc-200">{{ powerSource.generatorSurgeWatts ? `~${Math.round(powerSource.generatorSurgeWatts * 0.8)} W` : '—' }}</strong></span>
              <span>Segura audio (75%): <strong class="text-amber-300">{{ powerSource.generatorSurgeWatts ? `~${Math.round(powerSource.generatorSurgeWatts * 0.8 * 0.75)} W` : '—' }}</strong></span>
            </div>
          </div>

          <!-- Parámetros Generador kVA -->
          <div v-else class="grid grid-cols-2 gap-2.5">
            <div>
              <label class="cockpit-label">Potencia Aparente (kVA)</label>
              <input
                v-model.number="powerSource.apparentPowerKva"
                @input="resetValidation"
                type="number"
                placeholder="15"
                class="w-full cockpit-input font-bold text-amber-300"
              />
            </div>
            <div>
              <label class="cockpit-label">Factor Potencia (FP)</label>
              <input
                v-model.number="powerSource.powerFactor"
                @input="resetValidation"
                type="number"
                step="0.05"
                placeholder="0.8"
                class="w-full cockpit-input font-bold"
              />
            </div>
          </div>
        </div>

        <!-- Tacómetro de Carga y Barra de Estado (HUD Iluminado) -->
        <div
          v-if="powerSource.type === 'GENERATOR_WATTS' && !powerSource.generatorSurgeWatts"
          class="bg-[#10131d] border border-zinc-800/80 rounded-lg p-4 text-center space-y-1.5"
        >
          <span class="text-zinc-400 font-bold uppercase text-[10px] block">Carga Eléctrica Estimada</span>
          <p class="text-zinc-500 text-[10px]">
            Ingresa la <strong class="text-zinc-300">Capacidad Surge (W)</strong> del generador para calcular la carga segura, corriente 220V y protección SEC.
          </p>
        </div>
        <div v-else class="bg-[#10131d] border border-zinc-800/80 rounded-lg p-3 space-y-2.5">
          <div class="flex items-center justify-between text-xs">
            <span class="text-zinc-300 font-bold uppercase text-[10px]">Carga Eléctrica Estimada:</span>
            <span
              class="px-2 py-0.5 rounded font-black text-[9px] uppercase tracking-wider"
              :class="isOverloadOrCritical ? 'bg-red-950 text-red-300 border border-red-600 animate-pulse' : isWarningOrHighLoad ? 'bg-amber-950 text-amber-300 border border-amber-500' : 'bg-emerald-950 text-emerald-300 border border-emerald-700'"
            >
              {{ statusLabelEs }}
            </span>
          </div>

          <!-- Barra de Carga Porcentual con Gradiente LED -->
          <div>
            <div class="w-full h-2.5 bg-zinc-900 rounded-full overflow-hidden flex border border-zinc-800">
              <div
                class="h-full transition-all duration-300"
                :class="isOverloadOrCritical ? 'bg-red-500' : isWarningOrHighLoad ? 'bg-amber-400' : 'bg-emerald-500'"
                :style="{ width: `${Math.min(100, loadPercentage)}%` }"
              ></div>
            </div>
            <div class="flex justify-between text-[9px] text-zinc-400 mt-1 font-mono">
              <span>0%</span>
              <span :class="isOverloadOrCritical ? 'text-red-300 font-bold' : isWarningOrHighLoad ? 'text-amber-300 font-bold' : 'text-zinc-200 font-bold'">
                Demanda Continua: {{ loadPercentage }}% de capacidad segura ({{ isOverloadOrCritical ? 'Sobrecarga' : isWarningOrHighLoad ? 'Al límite' : 'Estable' }})
              </span>
              <span>100%</span>
            </div>
          </div>

          <!-- Métricas de Demanda y Picos -->
          <div class="grid grid-cols-2 gap-2 pt-1 border-t border-zinc-800/80 text-[10px]">
            <div>
              <span class="text-zinc-400 block text-[8px] uppercase">Demanda Continua AC:</span>
              <strong class="text-white text-xs">{{ powerFeasibility.totalSystemDemandWatts }} W</strong>
            </div>
            <div>
              <span class="text-zinc-400 block text-[8px] uppercase">Picos Transitorios (Drop):</span>
              <strong :class="isOverloadOrCritical ? 'text-red-400 text-xs' : 'text-amber-400 text-xs'">{{ powerFeasibility.transientPeakWatts }} W</strong>
            </div>
          </div>
          <div class="text-[8.5px] text-zinc-400 border-t border-zinc-800/60 pt-1 leading-tight">
            Suma RMS Cajas: <strong class="text-zinc-200">{{ totalTopsRmsWatts + totalSubsRmsWatts }} W</strong> · Factor cresta musical + eficiencia Clase D + Rack Pasivo ({{ powerAmpSizing.totalAdditionalAcPowerWatts }} W) = <strong class="text-zinc-200">{{ powerFeasibility.totalSystemDemandWatts }} W AC</strong>.
          </div>

          <!-- Fila Compacta de Parámetros SEC a 220V (RIC 03 / RIC 10) -->
          <div class="grid grid-cols-3 gap-1.5 pt-1.5 border-t border-zinc-800/80 text-[9px] font-mono">
            <div class="bg-[#0b0d14] border border-zinc-800/80 rounded px-1.5 py-1">
              <span class="text-zinc-500 block text-[7.5px] uppercase">Corriente 220V</span>
              <strong class="text-cyan-300">{{ ((powerFeasibility.totalSystemDemandWatts || 0) / 220).toFixed(1) }} A</strong>
              <span class="text-zinc-500"> / {{ ((powerFeasibility.transientPeakWatts || 0) / 220).toFixed(1) }} A pico</span>
            </div>
            <div class="bg-[#0b0d14] border border-zinc-800/80 rounded px-1.5 py-1">
              <span class="text-zinc-500 block text-[7.5px] uppercase">Protección SEC</span>
              <strong class="text-amber-300">{{ ((powerFeasibility.totalSystemDemandWatts || 0) / 220) >12 ? '20A' : '16A' }} Curva C</strong>
              <span class="text-zinc-500"> + Dif. 30mA</span>
            </div>
            <div class="bg-[#0b0d14] border border-zinc-800/80 rounded px-1.5 py-1">
              <span class="text-zinc-500 block text-[7.5px] uppercase">Alargador Mín.</span>
              <strong class="text-emerald-300">{{ ((powerFeasibility.totalSystemDemandWatts || 0) / 220) >14 ? '3×4.0 mm²' : '3×2.5 mm²' }}</strong>
            </div>
          </div>
        </div>
      </div>

      <!-- Resumen Diagnóstico SEC -->
      <div
        v-if="!(powerSource.type === 'GENERATOR_WATTS' && !powerSource.generatorSurgeWatts)"
        class="p-2.5 rounded-lg bg-[#10131d] border border-zinc-800/80 space-y-1 text-[10px] mt-2"
      >
        <div class="flex items-center gap-1.5 text-zinc-300 font-bold">
          <span></span>
          <span>Diagnóstico Eléctrico SEC:</span>
        </div>
        <p class="text-zinc-400 leading-snug">
          {{ powerFeasibility.technicalDiagnosis || 'Cargando análisis eléctrico...' }}
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import InfoBadge from '../components/InfoBadge.vue';
import { useStagePlanState } from '../composables/useStagePlanState';

const {
  topBatches,
  subBatches,
  totalTopsCount,
  totalTopsRmsWatts,
  totalTopsPeakWatts,
  totalSubsCount,
  totalSubsRmsWatts,
  totalSubsPeakWatts,
  addTopBatch,
  removeTopBatch,
  addSubBatch,
  removeSubBatch,
  onBatchRmsChange,
  powerSource,
  powerFeasibility,
  powerAlertLevel,
  powerAmpSizing,
  passiveWiringMode,
  resetValidation,
} = useStagePlanState();

const SPEAKER_PRESETS: Record<string, { label: string; cone: number; rms: number; peak: number }> = {
  top12_500: { label: 'Caja Activa 12" (500W)', cone: 12, rms: 500, peak: 1000 },
  top15_800: { label: 'Caja Activa 15" Pro (800W)', cone: 15, rms: 800, peak: 1600 },
  line_array_1000: { label: 'Line Array Activo (1000W)', cone: 12, rms: 1000, peak: 2000 },
  sub15_600: { label: 'Sub Activo 15" (600W)', cone: 15, rms: 600, peak: 1200 },
  sub18_800: { label: 'Sub Activo 18" Estándar (800W)', cone: 18, rms: 800, peak: 1600 },
  sub18_1000: { label: 'Sub Activo 18" Pro (1000W)', cone: 18, rms: 1000, peak: 2000 },
  sub2x18_1600: { label: 'Sub Doble 18" Touring (1600W)', cone: 18, rms: 1600, peak: 3200 },
};

function applySpeakerPreset(batch: any, key: string, _kind: 'top' | 'sub', selectEl?: HTMLSelectElement) {
  const preset = SPEAKER_PRESETS[key];
  if (!preset) return;
  batch.modelLabel = preset.label;
  batch.coneSizeInches = preset.cone;
  batch.rmsWatts = preset.rms;
  batch.peakWatts = preset.peak;
  onBatchRmsChange(batch);
  if (selectEl) selectEl.value = '';
}

const hasPassiveSpeakers = computed(() =>
  [...topBatches.value, ...subBatches.value].some((b) =>b.systemType === 'PASSIVE')
);

const isOverloadOrCritical = computed(() => {
  const st = String(powerFeasibility.value.status || '');
  return st.includes('CRITICAL') || st.includes('TRIP') || powerAlertLevel.value === 'CRITICAL' || loadPercentage.value >95;
});

const isWarningOrHighLoad = computed(() => {
  if (isOverloadOrCritical.value) return false;
  const st = String(powerFeasibility.value.status || '');
  return st.includes('WARNING') || loadPercentage.value >80;
});

const statusLabelEs = computed(() => {
  const st = String(powerFeasibility.value.status || '');
  if (st.includes('CRITICAL') || st.includes('TRIP')) return 'RIESGO CORTE / SOBRECARGA SEC';
  if (st.includes('WARNING') || loadPercentage.value >80) return 'PRECAUCIÓN: CARGA EXIGIDA';
  return '✓ OPERACIÓN SEGURA SEC';
});

const loadPercentage = computed(() => {
  const demand = powerFeasibility.value.totalSystemDemandWatts || 0;
  const safeCap = (powerFeasibility.value as any).continuousCapacityWatts;
  if (typeof safeCap === 'number' && safeCap >0) {
    return Math.round((demand / safeCap) * 100);
  }
  let capacity = 2816; // 16A * 220V * 0.8
  if (powerSource.type === 'GRID_220V') {
    capacity = Number(powerSource.circuitBreakerAmps || 16) * 220 * 0.8;
  } else if (powerSource.type === 'GENERATOR_WATTS') {
    capacity = (powerSource.generatorSurgeWatts || 3500) * 0.8 * 0.75;
  } else {
    capacity = Math.round((powerSource.apparentPowerKva || 5) * 1000 * (powerSource.powerFactor || 0.8) * 0.8);
  }
  return Math.round((demand / Math.max(1, capacity)) * 100);
});
</script>
