#
# Copyright (C) 2024-2026 Luis Vilela Acuña <contacto@edumind.es>
# Author: Luis Vilela Acuña
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#

"""
API endpoints for Equipos (Teams).
"""
from fastapi import APIRouter, Depends, HTTPException, Request, status, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, delete, func, or_, select
from typing import List, Optional
import secrets
import os
from pathlib import Path

from app.database import get_db
from app.models import Equipo, Liga, User
from app.schemas import EquipoCreate, EquipoUpdate, EquipoResponse, EquipoResumenBorrado
from app.models import Partido, Jornada, PendingAction, CruceFase
from app.api.deps import get_current_user
from app.config import settings

router = APIRouter()


async def _ensure_unique_team_name(
    db: AsyncSession,
    *,
    liga_id: int,
    nombre: str,
    exclude_equipo_id: int | None = None,
) -> None:
    normalized = nombre.strip().lower()
    if not normalized:
        return

    query = select(Equipo.id).where(
        Equipo.liga_id == liga_id,
        func.lower(func.trim(Equipo.nombre)) == normalized,
    )
    if exclude_equipo_id is not None:
        query = query.where(Equipo.id != exclude_equipo_id)

    result = await db.execute(query.limit(1))
    if result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un equipo con ese nombre en la liga",
        )

@router.get("/", response_model=List[EquipoResponse])
async def list_equipos(
    liga_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Listar equipos.
    - Si se especifica liga_id: lista equipos de esa liga (verificando propiedad si no es superuser).
    - Si NO se especifica liga_id: SOLO superusers pueden listar todos los equipos.
    """
    query = select(Equipo)
    
    if liga_id:
        # Verificar que la liga pertenece al usuario si no es superuser
        if not current_user.is_superuser:
            liga = await db.get(Liga, liga_id)
            if not liga or liga.usuario_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Liga no encontrada o sin permisos"
                )
        query = query.where(Equipo.liga_id == liga_id)
    else:
        # Si no hay liga_id, debe ser superuser
        if not current_user.is_superuser:
             raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Se requiere especificar liga_id"
            )

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    equipos = result.scalars().all()
    return equipos

@router.post("/", response_model=EquipoResponse, status_code=status.HTTP_201_CREATED)
async def create_equipo(
    equipo_data: EquipoCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Crear un nuevo equipo en una liga.
    """
    # Verificar que la liga pertenece al usuario
    liga = await db.get(Liga, equipo_data.liga_id)
    # Permiso: Superuser o Propietario
    if not liga:
        raise HTTPException(status_code=404, detail="Liga no encontrada")
        
    if not current_user.is_superuser and liga.usuario_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para crear equipos en esta liga"
        )

    await _ensure_unique_team_name(
        db,
        liga_id=equipo_data.liga_id,
        nombre=equipo_data.nombre,
    )
    
    # Generar token de acceso para QR
    acceso_token = secrets.token_urlsafe(32)
    
    nuevo_equipo = Equipo(
        nombre=equipo_data.nombre.strip(),
        color_principal=equipo_data.color_principal,
        liga_id=equipo_data.liga_id,
        acceso_token=acceso_token
    )
    
    db.add(nuevo_equipo)
    await db.commit()
    await db.refresh(nuevo_equipo)
    
    return nuevo_equipo

@router.get("/{equipo_id}", response_model=EquipoResponse)
async def get_equipo(
    equipo_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Obtener un equipo específico.
    """
    equipo = await db.get(Equipo, equipo_id)
    
    if not equipo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipo no encontrado"
        )
    
    # Verificar permisos
    liga = await db.get(Liga, equipo.liga_id)
    if not liga:  # Should not happen via FK constraints usually
         raise HTTPException(status_code=404, detail="Liga no encontrada")

    if not current_user.is_superuser and liga.usuario_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos"
        )
    
    return equipo

@router.put("/{equipo_id}", response_model=EquipoResponse)
async def update_equipo(
    equipo_id: int,
    equipo_data: EquipoUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Actualizar un equipo.
    """
    equipo = await db.get(Equipo, equipo_id)
    
    if not equipo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipo no encontrado"
        )
    
    # Verificar permisos
    liga = await db.get(Liga, equipo.liga_id)
    if not liga:
         raise HTTPException(status_code=404, detail="Liga no encontrada")

    if not current_user.is_superuser and liga.usuario_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos"
        )
    
    # Actualizar campos
    if equipo_data.nombre is not None:
        await _ensure_unique_team_name(
            db,
            liga_id=equipo.liga_id,
            nombre=equipo_data.nombre,
            exclude_equipo_id=equipo.id,
        )
        equipo.nombre = equipo_data.nombre.strip()
    if equipo_data.color_principal is not None:
        equipo.color_principal = equipo_data.color_principal
    
    await db.commit()
    await db.refresh(equipo)
    
    return equipo

def _juega_en_partido(equipo_id: int):
    """Condición: el equipo juega el partido (como local o como visitante)."""
    return or_(Partido.equipo_local_id == equipo_id, Partido.equipo_visitante_id == equipo_id)


def _otro_rol_en_partido(equipo_id: int):
    """Condición: el equipo no juega el partido, pero arbitra o hace de grada."""
    return and_(
        ~_juega_en_partido(equipo_id),
        or_(
            Partido.arbitro_id == equipo_id,
            Partido.tutor_grada_local_id == equipo_id,
            Partido.tutor_grada_visitante_id == equipo_id,
        ),
    )


def _cruce_del_equipo(equipo_id: int):
    """
    Condición: cruce de fase final en el que participa el equipo. Son los que
    la base borra con él (cruces_fase.equipo_a_id / equipo_b_id llevan
    ON DELETE CASCADE); ganador_id solo se queda a NULL y no cuenta.
    """
    return or_(CruceFase.equipo_a_id == equipo_id, CruceFase.equipo_b_id == equipo_id)


async def _contar_cruces_del_equipo(db: AsyncSession, equipo_id: int) -> int:
    """Cruces de fase final que desaparecen al borrar el equipo."""
    result = await db.execute(
        select(func.count()).select_from(CruceFase).where(_cruce_del_equipo(equipo_id))
    )
    return result.scalar_one()


@router.get("/{equipo_id}/resumen-borrado", response_model=EquipoResumenBorrado)
async def get_resumen_borrado_equipo(
    equipo_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Qué se perdería al borrar el equipo, para decirlo en la confirmación.

    No borra nada: cuenta los partidos que juega el equipo (se borrarían con él),
    los de otros equipos donde solo arbitra o hace de grada (se conservan, con
    ese puesto vacío) y los cruces de fase final en los que está (desaparecen).
    """
    equipo = await db.get(Equipo, equipo_id)
    if not equipo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipo no encontrado"
        )

    liga = await db.get(Liga, equipo.liga_id)
    if not liga:
        raise HTTPException(status_code=404, detail="Liga no encontrada")

    if not current_user.is_superuser and liga.usuario_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos"
        )

    async def _contar(*condiciones) -> int:
        result = await db.execute(select(func.count()).select_from(Partido).where(*condiciones))
        return result.scalar_one()

    return EquipoResumenBorrado(
        equipo_id=equipo.id,
        partidos=await _contar(_juega_en_partido(equipo_id)),
        partidos_finalizados=await _contar(_juega_en_partido(equipo_id), Partido.finalizado == True),  # noqa: E712
        partidos_con_otro_rol=await _contar(_otro_rol_en_partido(equipo_id)),
        cruces_fase_final=await _contar_cruces_del_equipo(db, equipo_id),
    )


@router.delete("/{equipo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_equipo(
    request: Request,
    equipo_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Eliminar un equipo.

    Con el equipo se borran, en la misma transacción, los partidos que juega
    (como local y como visitante) y todo lo que cuelga de ellos. En los partidos
    de otros equipos donde solo arbitraba o hacía de grada, ese puesto queda vacío.
    Sus cruces de fase final los borra la propia base (ON DELETE CASCADE).
    El número de partidos y cruces afectados se consulta antes en /resumen-borrado.
    """
    equipo = await db.get(Equipo, equipo_id)
    
    if not equipo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipo no encontrado"
        )
    
    # Verificar permisos
    liga = await db.get(Liga, equipo.liga_id)
    if not liga:
         raise HTTPException(status_code=404, detail="Liga no encontrada")

    if not current_user.is_superuser and liga.usuario_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos"
        )
    
    from app.services.audit_service import log_audit_event
    from app.services.clasificacion_service import ClasificacionService
    from app.services.image_service import ImageService

    liga_id = equipo.liga_id
    logo_filename = equipo.logo_filename

    # Partidos que juega el equipo: se borran con él (cascada del ORM en Equipo)
    result = await db.execute(
        select(
            Partido.id,
            Partido.finalizado,
            Partido.equipo_local_id,
            Partido.equipo_visitante_id,
            Partido.arbitro_id,
            Partido.tutor_grada_local_id,
            Partido.tutor_grada_visitante_id,
        ).where(_juega_en_partido(equipo_id))
    )
    filas = result.all()
    partido_ids = [fila[0] for fila in filas]
    # Equipos que tenían algún papel en esos partidos: sus totales guardados cambian
    afectados = {eid for fila in filas for eid in fila[2:] if eid is not None and eid != equipo_id}

    # Lo que el alumnado envió para revisar sobre el equipo (logo) o sobre sus
    # partidos (marcador): pending_actions no tiene clave foránea al destino,
    # así que hay que borrarlo a mano para no dejar filas huérfanas
    destino_borrado = and_(PendingAction.action_type == "logo", PendingAction.target_id == equipo_id)
    if partido_ids:
        destino_borrado = or_(
            destino_borrado,
            and_(
                PendingAction.action_type == "marcador_partido",
                PendingAction.target_id.in_(partido_ids),
            ),
        )
    result = await db.execute(
        select(PendingAction).where(PendingAction.liga_id == liga_id, destino_borrado)
    )
    pendientes = result.scalars().all()
    # Ficheros de logos propuestos y aún sin revisar (los aprobados son el logo del equipo)
    logos_propuestos = [
        str(p.data_json["logo_url"])
        for p in pendientes
        if p.action_type == "logo" and p.status == "pending"
        and isinstance(p.data_json, dict) and p.data_json.get("logo_url")
    ]
    if pendientes:
        await db.execute(delete(PendingAction).where(PendingAction.id.in_([p.id for p in pendientes])))

    # Cruces de fase final que la base borrará con el equipo (misma cuenta que el resumen)
    cruces_borrados = await _contar_cruces_del_equipo(db, equipo_id)

    await log_audit_event(
        db,
        user_id=current_user.id,
        action="delete_equipo",
        resource="equipo",
        resource_id=equipo_id,
        resource_name=equipo.nombre,
        ip_address=request.client.host if request.client else None,
        details={
            "liga_id": liga_id,
            "partidos_borrados": len(partido_ids),
            "partidos_finalizados_borrados": sum(1 for fila in filas if fila[1]),
            "cruces_fase_final_borrados": cruces_borrados,
        },
    )

    await db.delete(equipo)
    await db.flush()

    # Los totales guardados de los demás equipos dejan de contar los partidos borrados
    for afectado_id in sorted(afectados):
        await ClasificacionService.recalcular_stats_equipo(afectado_id, db)

    await db.commit()
    await ClasificacionService.invalidar_cache(liga_id)

    # Los ficheros se borran cuando el borrado ya está guardado en la BD
    # (ruta del logo verificada dentro de UPLOAD_DIR)
    if logo_filename:
        upload_root = Path(settings.UPLOAD_DIR).resolve()
        logo_path = (upload_root / logo_filename).resolve()
        if logo_path.is_relative_to(upload_root) and logo_path.exists():
            logo_path.unlink()
    for logo_url in logos_propuestos:
        ImageService.delete_team_logo(logo_url)

@router.post("/{equipo_id}/logo")
async def upload_logo(
    equipo_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Sube el logo de un equipo y lo aplica al momento.

    Solo llegan aquí el docente dueño de la liga y los administradores, que son
    quienes aprueban las solicitudes: no tiene sentido dejarles el logo pendiente
    de su propia revisión. Las propuestas del alumnado entran por el portal de
    equipos (team_access) y esas sí pasan por PendingAction.
    """
    from app.services.image_service import ImageService
    
    equipo = await db.get(Equipo, equipo_id)
    
    if not equipo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipo no encontrado"
        )
    
    # Verificar permisos
    liga = await db.get(Liga, equipo.liga_id)
    if not liga:
         raise HTTPException(status_code=404, detail="Liga no encontrada")

    if not current_user.is_superuser and liga.usuario_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos"
        )
    
    logo_anterior = equipo.logo_url
    logo_url = await ImageService.save_team_logo(file, equipo_id)

    equipo.logo_url = logo_url
    equipo.logo_filename = logo_url.replace("/static/uploads/", "") if logo_url else None
    await db.commit()
    await db.refresh(equipo)

    # El fichero antiguo se borra cuando el nuevo ya está guardado en la BD
    if logo_anterior and logo_anterior != logo_url:
        ImageService.delete_team_logo(logo_anterior)

    return {
        "logo_url": logo_url,
        "message": "Logo actualizado correctamente",
        "pending": False
    }

@router.delete("/{equipo_id}/logo", status_code=status.HTTP_204_NO_CONTENT)
async def delete_logo(
    equipo_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete team logo.
    """
    from app.services.image_service import ImageService
    
    equipo = await db.get(Equipo, equipo_id)
    
    if not equipo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipo no encontrado"
        )
    
    # Verificar permisos
    liga = await db.get(Liga, equipo.liga_id)
    if not liga:
         raise HTTPException(status_code=404, detail="Liga no encontrada")

    if not current_user.is_superuser and liga.usuario_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos"
        )
    
    # Delete logo from disk
    if equipo.logo_url:
        ImageService.delete_team_logo(equipo.logo_url)
        equipo.logo_url = None
        await db.commit()


@router.get("/{equipo_id}/stats_history")
async def get_equipo_stats_history(
    equipo_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Historial educativo del equipo, una entrada por jornada, para el gráfico de evolución.

    En una misma jornada el equipo puede jugar un partido y arbitrar otro: sus
    puntos se suman en la misma entrada (antes salía «J1» repetido en el eje).
    """
    equipo = await db.get(Equipo, equipo_id)
    if not equipo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipo no encontrado"
        )
        
    liga = await db.get(Liga, equipo.liga_id)
    if not liga:
         raise HTTPException(status_code=404, detail="Liga no encontrada")

    if not current_user.is_superuser and liga.usuario_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos"
        )

    # Consulta de partidos finalizados donde participa el equipo
    query = select(Partido, Jornada).join(Jornada).where(
        (Partido.liga_id == liga.id) &
        (Partido.finalizado == True) &
        ((Partido.equipo_local_id == equipo_id) | 
         (Partido.equipo_visitante_id == equipo_id) |
         (Partido.arbitro_id == equipo_id) |
         (Partido.tutor_grada_local_id == equipo_id) |
         (Partido.tutor_grada_visitante_id == equipo_id))
    ).order_by(Jornada.numero, Jornada.id, Partido.id)
    
    result = await db.execute(query)
    rows = result.all()
    
    por_jornada: dict[int, dict] = {}

    for partido, jornada in rows:
        stats = por_jornada.get(jornada.id)
        if stats is None:
            stats = {
                "jornada": f"J{jornada.numero}" if jornada.numero is not None else jornada.nombre,
                "jornada_numero": jornada.numero,
                "partidos": 0,
                "juego_limpio": 0,
                "arbitraje": 0.0,  # Media de las veces que arbitró en la jornada
                "grada": 0.0,
                "roles": [],
            }
            stats["_arbitrajes"] = []
            por_jornada[jornada.id] = stats

        stats["partidos"] += 1

        if partido.equipo_local_id == equipo_id:
            stats["juego_limpio"] += partido.puntos_juego_limpio_local or 0
            stats["grada"] += partido.puntos_grada_local or 0
            rol = "local"
        elif partido.equipo_visitante_id == equipo_id:
            stats["juego_limpio"] += partido.puntos_juego_limpio_visitante or 0
            stats["grada"] += partido.puntos_grada_visitante or 0
            rol = "visitante"
        elif partido.arbitro_id == equipo_id:
            c = partido.arbitro_conocimiento or 0
            g = partido.arbitro_gestion or 0
            a = partido.arbitro_apoyo or 0
            stats["_arbitrajes"].append((c + g + a) / 3)
            rol = "arbitro"
        elif partido.tutor_grada_local_id == equipo_id:
            stats["grada"] += partido.puntos_grada_local or 0
            rol = "grada_local"
        else:
            stats["grada"] += partido.puntos_grada_visitante or 0
            rol = "grada_visitante"

        if rol not in stats["roles"]:
            stats["roles"].append(rol)

    history = []
    for stats in por_jornada.values():
        arbitrajes = stats.pop("_arbitrajes")
        if arbitrajes:
            stats["arbitraje"] = round(sum(arbitrajes) / len(arbitrajes), 2)
        history.append(stats)

    return history

@router.post("/{equipo_id}/regenerate_token")
async def regenerate_token(
    equipo_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Regenerar token de acceso para el equipo.
    """
    equipo = await db.get(Equipo, equipo_id)
    if not equipo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipo no encontrado"
        )
        
    liga = await db.get(Liga, equipo.liga_id)
    if not liga:
         raise HTTPException(status_code=404, detail="Liga no encontrada")

    if not current_user.is_superuser and liga.usuario_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos"
        )
        
    # Regenerar token
    new_token = secrets.token_urlsafe(32)
    equipo.acceso_token = new_token
    
    await db.commit()
    await db.refresh(equipo)
    
    return {"acceso_token": new_token}

@router.get("/{equipo_id}/badges")
async def get_equipo_badges(
    equipo_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Obtener medallas (badges) del equipo calculadas dinámicamente.
    """
    from app.services.badges_service import BadgesService
    
    equipo = await db.get(Equipo, equipo_id)
    if not equipo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipo no encontrado"
        )
        
    liga = await db.get(Liga, equipo.liga_id)
    # Allow public access? For now restrict to authorized users as requested in general
    if not liga:
         raise HTTPException(status_code=404, detail="Liga no encontrada")
    
    if not current_user.is_superuser and liga.usuario_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos"
        )
        
    badges = await BadgesService.calculate_badges(equipo_id, db)
    return badges
