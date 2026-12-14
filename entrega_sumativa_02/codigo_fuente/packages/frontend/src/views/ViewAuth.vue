<template>
  <div class="h-full w-full flex items-center justify-center p-3 sm:p-4 overflow-y-auto font-sans">
    <div class="cockpit-card p-5 sm:p-6 shadow-2xl relative overflow-hidden space-y-4 max-w-md w-full border border-zinc-800/90">
      <div class="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-red-600 via-amber-500 to-red-600"></div>

      <div class="flex flex-wrap items-center justify-between gap-2">
        <span class="text-[10px] font-mono font-black uppercase px-2 py-0.5 rounded-full bg-red-950/80 text-red-300 border border-red-700/60">
          🛡️ Acceso Operador · JWT / Bcrypt
        </span>
        <span class="text-[10px] font-mono text-zinc-500">CONSOLA TÉCNICA</span>
      </div>

      <div class="space-y-1">
        <h2 class="text-lg font-black text-white font-mono uppercase tracking-tight">
          Stage Plan Pro <span class="text-red-500">Studio</span>
        </h2>
        <p class="text-xs text-zinc-400 leading-relaxed font-sans">
          Inicia sesión para acceder al dimensionamiento de recintos, cálculo de carga eléctrica SEC y memoria técnica de eventos.
        </p>
      </div>

      <!-- Alerta de Error de Autenticación -->
      <div v-if="loginError" class="p-2.5 bg-red-950/80 border border-red-500 rounded-lg flex items-start gap-2 text-red-200 text-xs font-mono">
        <span class="text-sm">⚠️</span>
        <div class="flex-1">
          <p class="font-bold">{{ loginError }}</p>
        </div>
        <button type="button" @click="loginError = ''" class="text-zinc-400 hover:text-white font-mono text-xs cursor-pointer">✕</button>
      </div>

      <!-- Formulario de Login -->
      <form @submit.prevent="handleLogin" class="space-y-3 pt-1">
        <div>
          <label class="cockpit-label">Correo Electrónico Corporativo</label>
          <div class="relative">
            <input
              v-model="operator.email"
              type="email"
              required
              placeholder="ejemplo@distorsioncl.cl"
              class="w-full cockpit-input pl-9 font-mono"
            />
            <span class="absolute left-3 top-2 text-zinc-400 text-xs pointer-events-none">✉️</span>
          </div>
        </div>

        <div>
          <label class="cockpit-label">Contraseña</label>
          <div class="relative">
            <input
              v-model="operator.password"
              :type="showPassword ? 'text' : 'password'"
              required
              placeholder="••••••••••••"
              class="w-full cockpit-input pl-9 pr-14 font-mono"
            />
            <span class="absolute left-3 top-2 text-zinc-400 text-xs pointer-events-none">🔒</span>
            <button
              type="button"
              @click="showPassword = !showPassword"
              class="absolute right-2.5 top-1.5 text-zinc-300 hover:text-white text-[10px] font-mono cursor-pointer"
              tabindex="-1"
            >
              {{ showPassword ? 'Ocultar' : 'Ver' }}
            </button>
          </div>
        </div>

        <div class="p-2.5 rounded-lg bg-[#10131d] border border-zinc-800/90 flex items-center justify-between text-[10px] font-mono">
          <div>
            <span class="text-zinc-400 block text-[9px] uppercase font-bold">Control de Acceso Basado en Roles (RBAC)</span>
            <span class="text-zinc-200 font-bold">Perfil determinado por token JWT del servidor</span>
          </div>
          <span class="px-2 py-0.5 rounded bg-blue-950/80 text-blue-300 border border-blue-700/60 font-bold text-[9px]">
            Anti-IDOR
          </span>
        </div>

        <div class="flex items-center justify-between text-xs text-zinc-300 pt-0.5 font-mono">
          <label class="flex items-center gap-1.5 cursor-pointer select-none text-[11px]">
            <input
              v-model="operator.rememberMe"
              type="checkbox"
              class="rounded bg-zinc-800 border-zinc-700 text-red-600 focus:ring-0"
            />
            <span>Mantener sesión activa (JWT 12h)</span>
          </label>
          <span class="text-zinc-400 text-[9px] uppercase">Bcrypt Cost 12</span>
        </div>

        <!-- Botón de Envío -->
        <button
          type="submit"
          :disabled="loginLoading"
          class="w-full mt-1.5 py-2 px-3 rounded-lg bg-red-600 hover:bg-red-500 disabled:bg-zinc-800 disabled:text-zinc-500 text-white font-black text-xs uppercase tracking-wider font-mono transition-all shadow-lg shadow-red-950/70 cursor-pointer active:scale-[0.99] flex items-center justify-center gap-1.5"
        >
          <span v-if="loginLoading" class="inline-block w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
          <span>{{ loginLoading ? 'Autenticando...' : 'Ingresar a Consola Técnica →' }}</span>
        </button>
      </form>

      <!-- Tarjeta de Política de Seguridad Activa -->
      <div class="mt-2.5 p-2.5 bg-[#10131d] border border-zinc-800/80 rounded-lg text-[10px] font-mono space-y-1 text-zinc-300">
        <div class="flex items-center justify-between">
          <span class="text-emerald-400 font-bold uppercase text-[9px]">🔒 Política de Seguridad OWASP ASVS Activa</span>
          <span class="text-zinc-400 text-[9px]">Rate Limit: 10 req/15m</span>
        </div>
        <p class="text-zinc-400 text-[9.5px] leading-relaxed">
          Bloqueo temporal automático <strong class="text-zinc-200">HTTP 423 Locked (15 min)</strong> tras 5 intentos fallidos consecutivos y aislamiento de recintos por <strong class="text-zinc-200">ownerId (HTTP 404)</strong>.
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useStagePlanState } from '../composables/useStagePlanState';

const {
  operator,
  loginLoading,
  loginError,
  showPassword,
  fillEvaluationCredentials,
  handleLogin,
} = useStagePlanState();
</script>
