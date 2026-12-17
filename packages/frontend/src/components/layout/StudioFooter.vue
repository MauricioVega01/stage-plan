<template>
  <footer class="min-h-[54px] flex-none border-t border-zinc-800/80 bg-[#090b11]/95 backdrop-blur-md px-2.5 sm:px-4 py-1.5 pb-[calc(0.375rem+env(safe-area-inset-bottom))] flex items-center justify-between gap-2 select-none z-30 font-sans">
    <!-- HUD de Telemetría en Vivo (Izquierda) -->
    <div class="flex items-center gap-1.5 sm:gap-3 min-w-0 flex-1 overflow-x-auto text-[11px] font-mono py-0.5">
      <!-- Potencia Demandada -->
      <div class="flex items-center gap-1 px-2 py-1 rounded bg-[#10131d] border border-zinc-800 text-zinc-300 shrink-0">
        <span class="text-amber-400 text-xs">⚡</span>
        <span class="font-bold text-white">{{ powerFeasibility.totalSystemDemandWatts || 0 }}W</span>
        <span class="text-[9px] text-zinc-500 hidden sm:inline uppercase">Demanda</span>
      </div>

      <!-- Fuente / Amperios -->
      <div class="hidden xs:flex sm:flex items-center gap-1 px-2 py-1 rounded bg-[#10131d] border border-zinc-800 text-zinc-300 shrink-0">
        <span class="text-blue-400 text-xs">🔌</span>
        <span class="font-bold text-white">
          {{ powerSource.type === 'GRID_220V' ? `Red ${powerSource.circuitBreakerAmps}A` : 'Generador' }}
        </span>
      </div>

      <!-- Presión Sonora SPL -->
      <div class="hidden md:flex items-center gap-1.5 px-2 py-1 rounded bg-[#10131d] border border-zinc-800 text-zinc-300 shrink-0">
        <span class="text-emerald-400 text-xs">🎯</span>
        <span class="font-bold text-white">{{ Math.round(stageAcousticResult.frontSystem.spl1mContinuous || 0) }} dBA</span>
        <span class="text-[9px] text-zinc-500 uppercase">SPL 1m</span>
      </div>

      <!-- Carga Logística Total -->
      <div class="hidden lg:flex items-center gap-1.5 px-2 py-1 rounded bg-[#10131d] border border-zinc-800 text-zinc-300 shrink-0">
        <span class="text-purple-400 text-xs">📦</span>
        <span class="font-bold text-white">{{ Math.round(loadLogistics.grandTotalWeightKg || 0) }} kg</span>
        <span class="text-[9px] text-zinc-500 uppercase">Carga</span>
      </div>

      <!-- Alerta Rápida -->
      <span
        v-if="powerAlertLevel === 'CRITICAL'"
        class="hidden sm:inline-block text-[9px] px-1.5 py-0.5 rounded bg-red-950/80 text-red-300 border border-red-700 font-bold animate-pulse shrink-0"
      >
        ⚠️ SOBRECARGA
      </span>
    </div>

    <!-- Acciones de Navegación del Wizard (Derecha - SIEMPRE VISIBLE EN MÓVIL) -->
    <div class="flex items-center gap-1.5 sm:gap-2 flex-none shrink-0">
      <button
        v-if="currentStep > 1"
        type="button"
        @click="prevStep"
        class="min-h-[38px] px-3 py-1.5 rounded-md bg-[#131622] hover:bg-[#1a1f30] text-zinc-200 hover:text-white text-xs font-mono font-bold transition flex items-center gap-1 border border-zinc-700 cursor-pointer whitespace-nowrap"
      >
        <span>←</span>
        <span class="hidden sm:inline">Anterior</span>
      </button>

      <button
        v-if="currentStep < 4"
        type="button"
        @click="nextStep"
        class="min-h-[38px] px-3.5 py-1.5 rounded-md bg-red-600 hover:bg-red-500 text-white text-xs font-mono font-black uppercase tracking-wider transition shadow-md shadow-red-950/80 flex items-center gap-1 cursor-pointer whitespace-nowrap"
      >
        <span class="sm:hidden">{{ currentStep === 2 ? 'Ver 2D' : currentStep === 3 ? 'Reporte' : 'Siguiente' }}</span>
        <span class="hidden sm:inline">{{ currentStep === 2 ? '⚡ Confirmar y Ver 2D' : currentStep === 3 ? '📋 Ver Reporte Final' : 'Siguiente' }}</span>
        <span>→</span>
      </button>

      <button
        v-else-if="currentStep === 4"
        type="button"
        @click="() => downloadPdf()"
        :disabled="!isValidated"
        class="min-h-[38px] px-3.5 py-1.5 rounded-md bg-emerald-600 hover:bg-emerald-500 disabled:bg-zinc-800 disabled:text-zinc-600 text-white text-xs font-mono font-black uppercase tracking-wider transition shadow-md shadow-emerald-950/80 flex items-center gap-1 cursor-pointer whitespace-nowrap"
      >
        <span class="sm:hidden">📄 PDF</span>
        <span class="hidden sm:inline">📄 Descargar Memoria PDF</span>
      </button>
    </div>
  </footer>
</template>

<script setup lang="ts">
import { useStagePlanState } from '../../composables/useStagePlanState';

const {
  currentStep,
  nextStep,
  prevStep,
  powerFeasibility,
  powerSource,
  stageAcousticResult,
  loadLogistics,
  powerAlertLevel,
  isValidated,
  downloadPdf,
} = useStagePlanState();
</script>
