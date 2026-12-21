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

/**
 * Fechas de partido.
 *
 * Una jornada solo tiene día (se guarda a medianoche UTC) y los partidos que se
 * generan desde ella heredan esa fecha. Mostrarla como fecha y hora daba una
 * hora inventada: «01:00» en invierno y «02:00» en verano. Una fecha a
 * medianoche UTC se trata como «día sin hora».
 */

const FECHA: Intl.DateTimeFormatOptions = { day: '2-digit', month: '2-digit', year: 'numeric' };

/** true si la fecha lleva una hora puesta a propósito (no es medianoche UTC). */
export function tieneHora(fechaIso: string): boolean {
    const fecha = new Date(fechaIso);
    if (Number.isNaN(fecha.getTime())) return false;
    return fecha.getUTCHours() !== 0 || fecha.getUTCMinutes() !== 0 || fecha.getUTCSeconds() !== 0;
}

/** «15/01/2027, 10:00», o solo «15/01/2027» si el partido no tiene hora. */
export function formatFechaPartido(fechaIso?: string | null): string {
    if (!fechaIso) return '';
    const fecha = new Date(fechaIso);
    if (Number.isNaN(fecha.getTime())) return '';
    if (!tieneHora(fechaIso)) {
        // El día se lee en UTC, que es como se guardó
        return fecha.toLocaleDateString('es-ES', { ...FECHA, timeZone: 'UTC' });
    }
    return fecha.toLocaleString('es-ES', { ...FECHA, hour: '2-digit', minute: '2-digit' });
}
