/*
 * Copyright (C) 2024-2026 Luis Vilela Acuña <contacto@edumind.es>
 * Author: Luis Vilela Acuña
 */


/**
 * ¿Puede arrancar la aplicación sin conexión en este dispositivo?
 *
 * Guardar los datos de una liga en IndexedDB no basta para trabajar sin red:
 * además el service worker tiene que estar activo y tener precacheada la
 * propia aplicación (index.html, JS y CSS). Si no, al recargar sin conexión
 * no se abre nada, por muchos datos que haya guardados.
 */

const ESPERA_SERVICE_WORKER_MS = 8000;

type CapacitorGlobal = { isNativePlatform?: () => boolean };

function esAppNativa(): boolean {
  const capacitor = (globalThis as { Capacitor?: CapacitorGlobal }).Capacitor;
  return Boolean(capacitor?.isNativePlatform?.());
}

export async function isAppShellReadyOffline(esperaMs = ESPERA_SERVICE_WORKER_MS): Promise<boolean> {
  // En la app nativa (Capacitor) los ficheros de la aplicación ya viven en el dispositivo
  if (esAppNativa()) return true;
  if (typeof navigator === 'undefined' || !('serviceWorker' in navigator)) return false;
  if (typeof caches === 'undefined') return false;

  try {
    // `ready` se resuelve cuando hay un service worker activo; la primera vez
    // eso ocurre al terminar de precachear todos los ficheros de la app.
    const registration = await Promise.race([
      navigator.serviceWorker.ready,
      new Promise<null>((resolve) => setTimeout(() => resolve(null), esperaMs)),
    ]);
    if (!registration?.active) return false;

    const nombres = (await caches.keys()).filter((nombre) => nombre.includes('precache'));
    for (const nombre of nombres) {
      const peticiones = await (await caches.open(nombre)).keys();
      if (peticiones.some((peticion) => new URL(peticion.url).pathname === '/index.html')) {
        return true;
      }
    }
    return false;
  } catch {
    return false;
  }
}
