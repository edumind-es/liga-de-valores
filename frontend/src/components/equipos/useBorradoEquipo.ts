/*
 * Copyright (C) 2024-2026 Luis Vilela Acuña <contacto@edumind.es>
 * Author: Luis Vilela Acuña
 *
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { useCallback, useState } from 'react';
import { toast } from 'sonner';
import { equiposApi, type EquipoResumenBorrado } from '@/api/equipos';
import { type BorrarEquipoDialogProps } from './BorrarEquipoDialog';

interface EquipoABorrar {
    id: number;
    nombre: string;
}

interface Opciones {
    /** Texto de la confirmación sencilla cuando el equipo no tiene partidos */
    mensajeSinPartidos: (equipo: EquipoABorrar) => string;
    /** Se llama cuando el equipo ya está borrado en el servidor */
    onBorrado: (equipoId: number) => void;
}

/**
 * Flujo de borrado de un equipo. Antes de borrar pregunta al servidor cuántos
 * partidos y cruces de fase final se irían con él: si no tiene ninguno, la
 * confirmación de siempre; si tiene, un diálogo que lo dice claro (BorrarEquipoDialog).
 */
export function useBorradoEquipo({ mensajeSinPartidos, onBorrado }: Opciones) {
    const [peticion, setPeticion] = useState<
        { id: number; nombre: string; resumen: EquipoResumenBorrado } | null
    >(null);
    const [borrando, setBorrando] = useState(false);

    const borrar = useCallback(
        async (equipoId: number) => {
            setBorrando(true);
            try {
                await equiposApi.delete(equipoId);
                toast.success('Equipo eliminado correctamente');
                setPeticion(null);
                onBorrado(equipoId);
            } catch {
                toast.error('Error al eliminar el equipo');
            } finally {
                setBorrando(false);
            }
        },
        [onBorrado],
    );

    const pedirBorrado = useCallback(
        async (equipo: EquipoABorrar) => {
            let resumen: EquipoResumenBorrado;
            try {
                resumen = await equiposApi.getResumenBorrado(equipo.id);
            } catch {
                // Sin saber cuántos partidos se perderían no se ofrece borrar
                toast.error('No se pudo comprobar los partidos del equipo. Inténtalo de nuevo.');
                return;
            }
            // Sin partidos ni cruces de fase final que perder: la confirmación de siempre
            if (resumen.partidos === 0 && resumen.cruces_fase_final === 0) {
                if (window.confirm(mensajeSinPartidos(equipo))) {
                    await borrar(equipo.id);
                }
                return;
            }
            setPeticion({ id: equipo.id, nombre: equipo.nombre, resumen });
        },
        [borrar, mensajeSinPartidos],
    );

    const dialogProps: BorrarEquipoDialogProps = {
        peticion,
        borrando,
        onCancelar: () => setPeticion(null),
        onConfirmar: () => {
            if (peticion) void borrar(peticion.id);
        },
    };

    return { pedirBorrado, dialogProps };
}
