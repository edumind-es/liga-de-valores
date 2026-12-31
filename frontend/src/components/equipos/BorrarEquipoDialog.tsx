/*
 * Copyright (C) 2024-2026 Luis Vilela Acuña <contacto@edumind.es>
 * Author: Luis Vilela Acuña
 *
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

import { useRef } from 'react';
import { AlertTriangle, Loader2 } from 'lucide-react';
import { type EquipoResumenBorrado } from '@/api/equipos';
import { Button } from '@/components/ui/button';
import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogFooter,
    DialogHeader,
    DialogTitle,
} from '@/components/ui/dialog';

export interface BorrarEquipoDialogProps {
    /** Equipo que se quiere borrar y lo que se perdería; null = diálogo cerrado */
    peticion: { nombre: string; resumen: EquipoResumenBorrado } | null;
    borrando: boolean;
    onCancelar: () => void;
    onConfirmar: () => void;
}

const nPartidos = (n: number) => (n === 1 ? '1 partido' : `${n} partidos`);
const nCruces = (n: number) => (n === 1 ? '1 cruce' : `${n} cruces`);

/**
 * Confirmación de borrado de un equipo que tiene partidos o cruces de fase
 * final: dice cuántos se pierden con él y obliga a pulsar un botón de peligro
 * con el texto de la acción. (Sin nada que perder se usa la confirmación
 * sencilla de siempre, ver useBorradoEquipo.)
 */
export function BorrarEquipoDialog({ peticion, borrando, onCancelar, onConfirmar }: BorrarEquipoDialogProps) {
    const cancelarRef = useRef<HTMLButtonElement>(null);
    const resumen = peticion?.resumen;
    const partidos = resumen?.partidos ?? 0;
    const jugados = resumen?.partidos_finalizados ?? 0;
    const otroRol = resumen?.partidos_con_otro_rol ?? 0;
    const cruces = resumen?.cruces_fase_final ?? 0;
    // Lo que nombra el botón: los partidos y, si los hay, los cruces
    const sePierde = [partidos > 0 ? nPartidos(partidos) : '', cruces > 0 ? nCruces(cruces) : '']
        .filter(Boolean)
        .join(' y ');

    return (
        <Dialog
            open={peticion !== null}
            onOpenChange={(abierto) => {
                if (!abierto && !borrando) onCancelar();
            }}
        >
            <DialogContent
                data-testid="borrar-equipo-dialog"
                // El foco empieza en «Cancelar»: un Intro por inercia no borra nada
                onOpenAutoFocus={(event) => {
                    event.preventDefault();
                    cancelarRef.current?.focus();
                }}
            >
                <DialogHeader>
                    <DialogTitle className="flex items-center gap-2 leading-snug">
                        <AlertTriangle className="h-5 w-5 shrink-0 text-red-400" aria-hidden="true" />
                        <span>Eliminar el equipo «{peticion?.nombre}»</span>
                    </DialogTitle>
                    <DialogDescription>
                        {partidos > 0 ? (
                            <>
                                Este equipo tiene {nPartidos(partidos)}
                                {jugados > 0 ? ` (${jugados === 1 ? '1 ya jugado' : `${jugados} ya jugados`})` : ''}.
                            </>
                        ) : (
                            <>Este equipo no tiene partidos, pero está en la fase final.</>
                        )}
                    </DialogDescription>
                </DialogHeader>

                <div className="space-y-3 text-sm text-ink">
                    {partidos > 0 && (
                        <p
                            data-testid="borrar-equipo-aviso"
                            className="rounded-lg border border-red-500/40 bg-red-500/10 p-3 font-medium"
                        >
                            Si eliminas el equipo, {partidos === 1 ? 'se borrará también ese partido' : `se borrarán también sus ${nPartidos(partidos)}`}{' '}
                            y sus resultados se perderán: marcadores, evaluaciones y anotaciones.
                        </p>
                    )}
                    {cruces > 0 && (
                        <p
                            data-testid="borrar-equipo-aviso-cruces"
                            className="rounded-lg border border-red-500/40 bg-red-500/10 p-3 font-medium"
                        >
                            {cruces === 1
                                ? 'El equipo está en 1 cruce de la fase final: ese cruce desaparecerá'
                                : `El equipo está en ${nCruces(cruces)} de la fase final: esos cruces desaparecerán`}{' '}
                            y la fase final quedará incompleta.
                        </p>
                    )}
                    {(partidos > 0 || otroRol > 0) && (
                        <p className="text-sub">
                            {partidos > 0 &&
                                `Los demás equipos dejarán de sumar los puntos de ${partidos === 1 ? 'ese partido' : 'esos partidos'}. `}
                            {otroRol > 0 &&
                                `${partidos > 0 ? 'Además, en' : 'En'} ${nPartidos(otroRol)} de otros equipos su puesto de arbitraje o de grada quedará vacío.`}
                        </p>
                    )}
                    <p className="font-semibold">Esta acción no se puede deshacer.</p>
                </div>

                <DialogFooter className="gap-2 sm:space-x-0">
                    <Button ref={cancelarRef} variant="outline" onClick={onCancelar} disabled={borrando}>
                        Cancelar
                    </Button>
                    <Button
                        variant="destructive"
                        onClick={onConfirmar}
                        disabled={borrando}
                        data-testid="borrar-equipo-confirmar"
                    >
                        {borrando && <Loader2 className="mr-2 h-4 w-4 animate-spin" aria-hidden="true" />}
                        Eliminar equipo y {sePierde}
                    </Button>
                </DialogFooter>
            </DialogContent>
        </Dialog>
    );
}
