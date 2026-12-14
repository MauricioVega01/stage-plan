<template>
  <div class="h-screen w-screen overflow-hidden flex flex-col bg-[#08080c] text-white selection:bg-red-600 selection:text-white font-sans select-none">
    <!-- BARRA SUPERIOR FIJA (STUDIO HEADER · 56px) -->
    <StudioHeader />

    <!-- ÁREA DE TRABAJO DINÁMICA (100% ALTURA DISPONIBLE · CERO SCROLL GLOBAL) -->
    <main class="flex-1 min-h-0 overflow-hidden relative">
      <router-view />
    </main>

    <!-- BARRA INFERIOR DE TELEMETRÍA Y NAVEGACIÓN (52px) -->
    <StudioFooter v-if="currentStep > 0" />

    <!-- Indicador tipo Spinner al presionar Enter en un campo -->
    <div
      v-if="isProcessingEnter"
      class="fixed top-16 right-4 z-50 flex items-center gap-2 bg-zinc-900/95 border border-zinc-700 text-zinc-200 px-3 py-1.5 rounded-full shadow-xl text-xs font-mono"
    >
      <span class="w-3.5 h-3.5 border-2 border-zinc-300 border-t-transparent rounded-full animate-spin"></span>
      <span>Procesando dato...</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { watch, ref, onMounted, onUnmounted } from 'vue';
import { useRoute } from 'vue-router';
import { useStagePlanState, type WizardStepId } from './composables/useStagePlanState';
import StudioHeader from './components/layout/StudioHeader.vue';
import StudioFooter from './components/layout/StudioFooter.vue';

const { currentStep } = useStagePlanState();
const route = useRoute();
const isProcessingEnter = ref(false);
let enterTimer: ReturnType<typeof setTimeout> | null = null;

const handleGlobalEnter = (e: KeyboardEvent) => {
  const tag = (e.target as HTMLElement)?.tagName;
  if (e.key === 'Enter' && (tag === 'INPUT' || tag === 'SELECT')) {
    isProcessingEnter.value = true;
    if (enterTimer) clearTimeout(enterTimer);
    enterTimer = setTimeout(() => {
      isProcessingEnter.value = false;
    }, 450);
  }
};

onMounted(() => window.addEventListener('keydown', handleGlobalEnter));
onUnmounted(() => {
  window.removeEventListener('keydown', handleGlobalEnter);
  if (enterTimer) clearTimeout(enterTimer);
});

// Sincronizar reactivamente el indicador activo con la URL actual
watch(
  () => route.meta?.stepId,
  (stepId) => {
    if (typeof stepId === 'number') {
      currentStep.value = stepId as WizardStepId;
    }
  },
  { immediate: true }
);
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.15s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
