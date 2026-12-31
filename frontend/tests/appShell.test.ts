/*
 * Copyright (C) 2024-2026 Luis Vilela Acuña <contacto@edumind.es>
 * Author: Luis Vilela Acuña
 */

import { afterEach, describe, expect, it, vi } from 'vitest';
import { isAppShellReadyOffline } from '@/lib/offline/appShell';

// Simula el service worker y la Cache Storage del navegador
function simularNavegador(opciones: { swActivo: boolean; urlsPrecache: string[] }) {
    vi.stubGlobal('navigator', {
        serviceWorker: {
            ready: opciones.swActivo
                ? Promise.resolve({ active: {} })
                : new Promise(() => undefined), // nunca llega a estar listo
        },
    });
    vi.stubGlobal('caches', {
        keys: async () => ['workbox-precache-v2-http://localhost/', 'images-cache'],
        open: async (nombre: string) => ({
            keys: async () =>
                nombre.includes('precache') ? opciones.urlsPrecache.map((url) => ({ url })) : [],
        }),
    });
}

describe('isAppShellReadyOffline', () => {
    afterEach(() => {
        vi.unstubAllGlobals();
    });

    it('dice que sí cuando el service worker está activo y tiene index.html precacheado', async () => {
        simularNavegador({
            swActivo: true,
            urlsPrecache: [
                'http://localhost/index.html?__WB_REVISION__=abc',
                'http://localhost/assets/index-12345678.js',
            ],
        });
        await expect(isAppShellReadyOffline(50)).resolves.toBe(true);
    });

    it('dice que no cuando el precache solo tiene iconos (el fallo de la 3.0.2)', async () => {
        simularNavegador({
            swActivo: true,
            urlsPrecache: ['http://localhost/icons/icon-192x192.png?__WB_REVISION__=abc'],
        });
        await expect(isAppShellReadyOffline(50)).resolves.toBe(false);
    });

    it('dice que no cuando el service worker no llega a activarse', async () => {
        simularNavegador({ swActivo: false, urlsPrecache: ['http://localhost/index.html'] });
        await expect(isAppShellReadyOffline(50)).resolves.toBe(false);
    });
});
