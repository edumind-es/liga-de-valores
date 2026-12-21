/*
 * Copyright (C) 2024-2026 Luis Vilela Acuña <contacto@edumind.es>
 * Author: Luis Vilela Acuña
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU Affero General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU Affero General Public License for more details.
 *
 * You should have received a copy of the GNU Affero General Public License
 * along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */

const RAW_API_URL = (import.meta.env.VITE_API_URL || '/api/v1').replace(/\/$/, '');

export const getApiBaseUrl = (): string => {
    if (RAW_API_URL.endsWith('/api/v1')) {
        return RAW_API_URL;
    }
    return `${RAW_API_URL}/api/v1`;
};

export const buildApiUrl = (path: string = ''): string => {
    const baseUrl = getApiBaseUrl();
    if (!path) {
        return baseUrl;
    }
    const normalizedPath = path.startsWith('/') ? path : `/${path}`;
    return `${baseUrl}${normalizedPath}`;
};

export const getSiteBaseUrl = (): string => {
    return getApiBaseUrl().replace(/\/api\/v1\/?$/, '');
};

export const getImageUrl = (path: string | undefined | null): string => {
    if (!path) return '';
    if (path.startsWith('http')) return path;

    const baseUrl = getSiteBaseUrl();
    const cleanPath = path.startsWith('/') ? path : `/${path}`;

    return `${baseUrl}${cleanPath}`;
};

/**
 * URL del logo de un equipo.
 * Prefiere `logo_url` (ruta completa que guarda el backend). Si solo hay
 * `logo_filename`, puede venir con carpeta («team_logos/x.webp») o sin ella
 * («x.webp», caso de los logos aprobados desde una solicitud).
 */
export const getTeamLogoUrl = (
    equipo: { logo_url?: string | null; logo_filename?: string | null } | null | undefined
): string => {
    if (!equipo) return '';
    if (equipo.logo_url) return getImageUrl(equipo.logo_url);
    if (!equipo.logo_filename) return '';
    const fichero = equipo.logo_filename.replace(/^\/+/, '');
    const ruta = fichero.includes('/') ? fichero : `team_logos/${fichero}`;
    return getImageUrl(`/static/uploads/${ruta}`);
};
