#
# Copyright (C) 2024-2026 Luis Vilela Acuña <contacto@edumind.es>
# Author: Luis Vilela Acuña
#
# SPDX-License-Identifier: AGPL-3.0-or-later
#

"""
Borrar un equipo que ya tiene partidos.

`partidos.equipo_local_id`, `equipo_visitante_id`, `arbitro_id` y los dos
`tutor_grada_*_id` apuntan a `equipos` sin borrado en cascada: en PostgreSQL
borrar un equipo con partidos fallaba con un 500 (violación de clave foránea).
Decisión: al borrar el equipo se borran también sus partidos (como local y
como visitante) y lo que cuelga de ellos; en los partidos de otros equipos
donde solo arbitraba o hacía de grada, el puesto queda vacío.

SQLite no comprueba las claves foráneas por defecto, así que estas pruebas
comprueban además que no queden filas huérfanas: fallan antes del arreglo en
los dos motores.
"""

import pytest
from httpx import AsyncClient
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    CriterioEvaluacion,
    CruceFase,
    Equipo,
    EvaluacionPersonalizada,
    FaseFinal,
    Jornada,
    Liga,
    Partido,
    PartidoNota,
    PendingAction,
    TipoDeporte,
    User,
)
from app.tests.utils.utils import authentication_token_from_email, create_random_user
from app.utils.security import get_password_hash


async def _contar(session: AsyncSession, modelo, *condiciones) -> int:
    return (await session.execute(select(func.count()).select_from(modelo).where(*condiciones))).scalar_one()


async def _liga_inventada(session: AsyncSession, user, nombre: str, n_equipos: int = 4):
    """Liga inventada con equipos de colores (ningún dato real)."""
    liga = Liga(nombre=nombre, usuario_id=user.id)
    session.add(liga)
    await session.commit()
    await session.refresh(liga)

    sport = TipoDeporte(nombre=f"Deporte {liga.id}", codigo=f"BE{liga.id}", tipo_marcador="goles")
    jornada = Jornada(nombre="Jornada 1", numero=1, liga_id=liga.id)
    colores = ["Rojo", "Azul", "Verde", "Amarillo"][:n_equipos]
    equipos = [Equipo(nombre=f"Equipo {c}", liga_id=liga.id) for c in colores]
    session.add_all([sport, jornada, *equipos])
    await session.commit()
    for obj in (sport, jornada, *equipos):
        await session.refresh(obj)
    return liga, sport, jornada, equipos


def _partido(liga, sport, jornada, local, visitante, *, goles=None, **extra) -> Partido:
    """Partido pendiente o, si se dan goles, jugado (3-2-1 puntos)."""
    partido = Partido(
        liga_id=liga.id,
        tipo_deporte_id=sport.id,
        jornada_id=jornada.id,
        equipo_local_id=local.id,
        equipo_visitante_id=visitante.id,
        **extra,
    )
    if goles is not None:
        gl, gv = goles
        partido.marcador = {"goles_local": gl, "goles_visitante": gv}
        partido.finalizado = True
        if gl > gv:
            partido.puntos_local, partido.puntos_visitante, partido.resultado = 3, 1, "V"
        elif gl < gv:
            partido.puntos_local, partido.puntos_visitante, partido.resultado = 1, 3, "D"
        else:
            partido.puntos_local, partido.puntos_visitante, partido.resultado = 2, 2, "E"
    return partido


@pytest.mark.asyncio
async def test_borrar_equipo_con_partidos_borra_sus_partidos(client: AsyncClient, session: AsyncSession):
    user = await create_random_user(session)
    headers = await authentication_token_from_email(client, user.email, session)
    liga, sport, jornada, (rojo, azul, verde, amarillo) = await _liga_inventada(session, user, "Liga Inventada")
    otra_liga, otro_sport, otra_jornada, (o1, o2) = await _liga_inventada(
        session, user, "Otra Liga Inventada", n_equipos=2
    )

    # Partidos del equipo Rojo: jugado como local, pendiente como visitante,
    # jugado como visitante y (más abajo) un partido de fase final
    # (en el jugado como local arbitra Verde, que se lleva 1 punto de arbitraje)
    p_local_jugado = _partido(liga, sport, jornada, rojo, azul, goles=(2, 1), arbitro_id=verde.id, puntos_arbitro=1)
    p_visit_pendiente = _partido(liga, sport, jornada, verde, rojo)
    p_visit_jugado = _partido(liga, sport, jornada, amarillo, rojo, goles=(0, 0))
    # Partidos de otros equipos: uno donde Rojo arbitra y hace de grada, otro sin Rojo
    p_ajeno_con_roles = _partido(
        liga, sport, jornada, azul, verde, goles=(1, 3),
        arbitro_id=rojo.id, tutor_grada_local_id=rojo.id, tutor_grada_visitante_id=amarillo.id,
        puntos_arbitro=1, puntos_grada_local=1, puntos_grada_visitante=1,
    )
    p_ajeno = _partido(liga, sport, jornada, verde, amarillo)
    p_otra_liga = _partido(otra_liga, otro_sport, otra_jornada, o1, o2, goles=(1, 0))
    session.add_all([p_local_jugado, p_visit_pendiente, p_visit_jugado, p_ajeno_con_roles, p_ajeno, p_otra_liga])
    await session.commit()

    fase = FaseFinal(liga_id=liga.id, nombre="Final inventada")
    session.add(fase)
    await session.commit()
    cruce = CruceFase(fase_id=fase.id, equipo_a_id=rojo.id, equipo_b_id=azul.id, ganador_id=None)
    cruce_ajeno = CruceFase(fase_id=fase.id, equipo_a_id=verde.id, equipo_b_id=amarillo.id, ganador_id=None)
    session.add_all([cruce, cruce_ajeno])
    await session.commit()
    p_cruce = _partido(liga, sport, jornada, rojo, azul, cruce_id=cruce.id)
    session.add(p_cruce)

    criterio = CriterioEvaluacion(liga_id=liga.id, nombre="Respeto", codigo="respeto", categoria="general", orden=1)
    session.add(criterio)
    await session.commit()

    del_rojo = [p_local_jugado.id, p_visit_pendiente.id, p_visit_jugado.id, p_cruce.id]
    session.add_all([
        # Cuelgan de partidos del equipo Rojo
        PartidoNota(partido_id=p_local_jugado.id, contenido="Buen ambiente", estado="aprobada", origen="docente"),
        PartidoNota(partido_id=p_visit_pendiente.id, contenido="Nota sin revisar", estado="pendiente"),
        EvaluacionPersonalizada(partido_id=p_local_jugado.id, criterio_id=criterio.id, equipo_id=azul.id, valor=3),
        PendingAction(action_type="marcador_partido", status="pending", liga_id=liga.id,
                      target_id=p_visit_pendiente.id, data_json={"marcador": {"goles_local": 1, "goles_visitante": 1}}),
        PendingAction(action_type="logo", status="pending", liga_id=liga.id, target_id=rojo.id),
        # No cuelgan del equipo Rojo: deben seguir
        PartidoNota(partido_id=p_ajeno_con_roles.id, contenido="Nota de otro partido", estado="aprobada"),
        EvaluacionPersonalizada(partido_id=p_ajeno_con_roles.id, criterio_id=criterio.id, equipo_id=rojo.id, valor=2),
        PendingAction(action_type="marcador_partido", status="pending", liga_id=liga.id, target_id=p_ajeno.id),
        PendingAction(action_type="logo", status="pending", liga_id=liga.id, target_id=azul.id),
        PendingAction(action_type="marcador_partido", status="pending", liga_id=otra_liga.id, target_id=p_otra_liga.id),
    ])
    # Totales guardados en la tabla de equipos tal como quedan tras jugar
    azul.puntos_totales, azul.perdidos, azul.ganados = 2, 2, 0      # perdió con Rojo y con Verde
    amarillo.puntos_totales, amarillo.empatados, amarillo.puntos_grada = 3, 1, 1.0  # empató con Rojo + grada
    verde.puntos_totales, verde.ganados, verde.puntos_arbitro = 4, 1, 1  # ganó a Azul + arbitró a Rojo
    await session.commit()

    ids = {
        "liga": liga.id, "otra_liga": otra_liga.id, "rojo": rojo.id, "azul": azul.id, "verde": verde.id,
        "amarillo": amarillo.id, "ajeno_roles": p_ajeno_con_roles.id, "ajeno": p_ajeno.id,
        "cruce": cruce.id, "cruce_ajeno": cruce_ajeno.id, "criterio": criterio.id,
    }

    # Antes de borrar se puede saber cuántos partidos se van a perder
    response = await client.get(f"/api/v1/equipos/{ids['rojo']}/resumen-borrado", headers=headers)
    assert response.status_code == 200, response.text
    resumen = response.json()
    assert resumen["partidos"] == 4
    assert resumen["partidos_finalizados"] == 2
    assert resumen["partidos_con_otro_rol"] == 1
    # Rojo está en un cruce de la fase final (el otro cruce es de Verde y Amarillo)
    assert resumen["cruces_fase_final"] == 1

    response = await client.delete(f"/api/v1/equipos/{ids['rojo']}", headers=headers)
    assert response.status_code == 204, response.text

    response = await client.get(f"/api/v1/equipos/{ids['rojo']}", headers=headers)
    assert response.status_code == 404

    session.expire_all()
    # El equipo y sus partidos (local y visitante, jugados y pendientes) ya no están
    assert await _contar(session, Equipo, Equipo.id == ids["rojo"]) == 0
    assert await _contar(session, Partido, Partido.id.in_(del_rojo)) == 0
    # ... ni nada que colgase de ellos
    assert await _contar(session, PartidoNota, PartidoNota.partido_id.in_(del_rojo)) == 0
    assert await _contar(session, EvaluacionPersonalizada, EvaluacionPersonalizada.partido_id.in_(del_rojo)) == 0
    assert await _contar(
        session, PendingAction,
        PendingAction.action_type == "marcador_partido", PendingAction.target_id.in_(del_rojo),
    ) == 0
    assert await _contar(
        session, PendingAction, PendingAction.action_type == "logo", PendingAction.target_id == ids["rojo"]
    ) == 0
    # Ningún partido apunta ya al equipo borrado, en ningún papel
    assert await _contar(
        session, Partido,
        or_(
            Partido.equipo_local_id == ids["rojo"], Partido.equipo_visitante_id == ids["rojo"],
            Partido.arbitro_id == ids["rojo"], Partido.tutor_grada_local_id == ids["rojo"],
            Partido.tutor_grada_visitante_id == ids["rojo"],
        ),
    ) == 0

    # El resto de la liga sigue intacto
    assert await _contar(session, Equipo, Equipo.liga_id == ids["liga"]) == 3
    assert await _contar(session, Partido, Partido.liga_id == ids["liga"]) == 2
    ajeno = (await session.execute(select(Partido).where(Partido.id == ids["ajeno_roles"]))).scalar_one()
    assert ajeno.finalizado is True
    assert ajeno.marcador == {"goles_local": 1, "goles_visitante": 3}
    assert (ajeno.equipo_local_id, ajeno.equipo_visitante_id) == (ids["azul"], ids["verde"])
    # El puesto que ocupaba el equipo borrado queda vacío; el del otro equipo, no
    assert ajeno.arbitro_id is None
    assert ajeno.tutor_grada_local_id is None
    assert ajeno.tutor_grada_visitante_id == ids["amarillo"]
    assert await _contar(session, PartidoNota, PartidoNota.partido_id == ids["ajeno_roles"]) == 1
    assert await _contar(session, PendingAction, PendingAction.liga_id == ids["liga"]) == 2
    assert await _contar(session, CruceFase, CruceFase.id == ids["cruce_ajeno"]) == 1
    assert await _contar(session, CriterioEvaluacion, CriterioEvaluacion.id == ids["criterio"]) == 1
    if session.bind.dialect.name == "postgresql":
        # Estas dos limpiezas las hace la propia base de datos (ON DELETE);
        # SQLite no comprueba las claves foráneas en las pruebas
        assert await _contar(session, CruceFase, CruceFase.id == ids["cruce"]) == 0
        evaluacion = (await session.execute(
            select(EvaluacionPersonalizada).where(EvaluacionPersonalizada.partido_id == ids["ajeno_roles"])
        )).scalar_one()
        assert evaluacion.equipo_id is None

    # La otra liga no se ha tocado
    assert await _contar(session, Equipo, Equipo.liga_id == ids["otra_liga"]) == 2
    assert await _contar(session, Partido, Partido.liga_id == ids["otra_liga"]) == 1
    assert await _contar(session, PendingAction, PendingAction.liga_id == ids["otra_liga"]) == 1

    # Los totales guardados de los rivales ya no cuentan los partidos borrados
    azul = (await session.execute(select(Equipo).where(Equipo.id == ids["azul"]))).scalar_one()
    amarillo = (await session.execute(select(Equipo).where(Equipo.id == ids["amarillo"]))).scalar_one()
    verde = (await session.execute(select(Equipo).where(Equipo.id == ids["verde"]))).scalar_one()
    assert (azul.puntos_totales, azul.ganados, azul.empatados, azul.perdidos) == (1, 0, 0, 1)
    assert (amarillo.puntos_totales, amarillo.empatados, amarillo.puntos_grada) == (1, 0, 1.0)
    assert (verde.puntos_totales, verde.ganados, verde.puntos_arbitro) == (3, 1, 0)

    # Y la clasificación de la liga se calcula sin el equipo ni sus partidos
    response = await client.get(f"/api/v1/ligas/{ids['liga']}/clasificacion", headers=headers)
    assert response.status_code == 200, response.text
    cuerpo = response.json()
    filas = cuerpo["clasificacion"] if isinstance(cuerpo, dict) else cuerpo
    assert {fila["equipo_id"] for fila in filas} == {ids["azul"], ids["verde"], ids["amarillo"]}
    por_equipo = {fila["equipo_id"]: fila for fila in filas}
    assert por_equipo[ids["azul"]]["puntos_totales"] == 1
    assert por_equipo[ids["verde"]]["puntos_totales"] == 3
    assert por_equipo[ids["amarillo"]]["puntos_totales"] == 1


@pytest.mark.asyncio
async def test_borrar_equipo_sin_partidos_como_siempre(client: AsyncClient, session: AsyncSession):
    user = await create_random_user(session)
    headers = await authentication_token_from_email(client, user.email, session)
    liga, sport, jornada, (rojo, azul, verde, amarillo) = await _liga_inventada(session, user, "Liga Inventada")
    session.add(_partido(liga, sport, jornada, azul, verde, goles=(1, 0)))
    await session.commit()
    liga_id, amarillo_id = liga.id, amarillo.id

    response = await client.get(f"/api/v1/equipos/{amarillo_id}/resumen-borrado", headers=headers)
    assert response.status_code == 200, response.text
    assert response.json() == {
        "equipo_id": amarillo_id, "partidos": 0, "partidos_finalizados": 0, "partidos_con_otro_rol": 0,
        "cruces_fase_final": 0,
    }

    response = await client.delete(f"/api/v1/equipos/{amarillo_id}", headers=headers)
    assert response.status_code == 204

    session.expire_all()
    assert await _contar(session, Equipo, Equipo.liga_id == liga_id) == 3
    assert await _contar(session, Partido, Partido.liga_id == liga_id) == 1


@pytest.mark.asyncio
async def test_resumen_y_borrado_de_equipo_ajeno_no_permitidos(client: AsyncClient, session: AsyncSession):
    duenio = await create_random_user(session)
    # Segundo docente con código propio (create_random_user puede repetir código)
    otro = User(email="otro-docente@example.com", codigo="OTRO-DOCENTE-99",
                hashed_password=get_password_hash("password123"))
    session.add(otro)
    await session.commit()
    await session.refresh(otro)
    headers_otro = await authentication_token_from_email(client, otro.email, session)
    liga, sport, jornada, (rojo, azul, _v, _a) = await _liga_inventada(session, duenio, "Liga Inventada")
    session.add(_partido(liga, sport, jornada, rojo, azul, goles=(1, 0)))
    await session.commit()
    liga_id, rojo_id = liga.id, rojo.id

    response = await client.get(f"/api/v1/equipos/{rojo_id}/resumen-borrado", headers=headers_otro)
    assert response.status_code == 403
    response = await client.delete(f"/api/v1/equipos/{rojo_id}", headers=headers_otro)
    assert response.status_code == 403

    session.expire_all()
    assert await _contar(session, Equipo, Equipo.liga_id == liga_id) == 4
    assert await _contar(session, Partido, Partido.liga_id == liga_id) == 1


@pytest.mark.asyncio
async def test_resumen_cuenta_los_cruces_de_fase_final_del_equipo(client: AsyncClient, session: AsyncSession):
    """Equipo sin partidos pero con cruces: el resumen los cuenta y el borrado se los lleva."""
    user = await create_random_user(session)
    headers = await authentication_token_from_email(client, user.email, session)
    liga, _sport, _jornada, (rojo, azul, verde, amarillo) = await _liga_inventada(session, user, "Liga Inventada")
    fase = FaseFinal(liga_id=liga.id, nombre="Final inventada")
    session.add(fase)
    await session.commit()
    session.add_all([
        # Rojo como equipo A y como equipo B: dos cruces suyos
        CruceFase(fase_id=fase.id, equipo_a_id=rojo.id, equipo_b_id=azul.id, orden=1),
        CruceFase(fase_id=fase.id, equipo_a_id=verde.id, equipo_b_id=rojo.id, orden=2),
        # Cruce ajeno que Rojo no juega (ser el ganador anotado no lo hace suyo)
        CruceFase(fase_id=fase.id, equipo_a_id=verde.id, equipo_b_id=amarillo.id, ganador_id=rojo.id, orden=3),
    ])
    await session.commit()
    ids = {"rojo": rojo.id, "azul": azul.id, "amarillo": amarillo.id, "fase": fase.id}

    esperado = {"rojo": 2, "azul": 1, "amarillo": 1}
    for nombre, cruces in esperado.items():
        response = await client.get(f"/api/v1/equipos/{ids[nombre]}/resumen-borrado", headers=headers)
        assert response.status_code == 200, response.text
        assert response.json() == {
            "equipo_id": ids[nombre], "partidos": 0, "partidos_finalizados": 0, "partidos_con_otro_rol": 0,
            "cruces_fase_final": cruces,
        }

    response = await client.delete(f"/api/v1/equipos/{ids['rojo']}", headers=headers)
    assert response.status_code == 204, response.text

    session.expire_all()
    if session.bind.dialect.name == "postgresql":
        # El borrado de los cruces lo hace la base (ON DELETE CASCADE): se van
        # justo los que contaba el resumen y queda el ajeno, sin ganador anotado
        restantes = (await session.execute(select(CruceFase).where(CruceFase.fase_id == ids["fase"]))).scalars().all()
        assert len(restantes) == 1
        assert restantes[0].ganador_id is None
    response = await client.get(f"/api/v1/equipos/{ids['azul']}/resumen-borrado", headers=headers)
    if session.bind.dialect.name == "postgresql":
        assert response.json()["cruces_fase_final"] == 0
