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
Borrar una liga (o uno de sus equipos o partidos) cuando el alumnado ya ha
enviado algo pendiente de revisión.

`pending_actions.liga_id` y `game_submissions.liga_id` apuntan a `ligas` sin
borrado en cascada: en PostgreSQL el borrado de la liga fallaba con un 500
(violación de clave foránea). SQLite no comprueba las claves foráneas por
defecto, así que estas pruebas comprueban además que no queden filas
huérfanas: fallan antes del arreglo en los dos motores.
"""

import pytest
from httpx import AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Equipo, Liga, Partido, PendingAction, TipoDeporte
from app.models.game_submission import GameSubmission
from app.tests.utils.utils import authentication_token_from_email, create_random_user


async def _liga_con_partido(session: AsyncSession, user, nombre: str = "Liga Inventada"):
    """Liga inventada con dos equipos y un partido (ningún dato real)."""
    liga = Liga(nombre=nombre, usuario_id=user.id)
    session.add(liga)
    await session.commit()
    await session.refresh(liga)

    sport = TipoDeporte(nombre=f"Deporte {liga.id}", codigo=f"BL{liga.id}", tipo_marcador="goles")
    local = Equipo(nombre="Equipo Rojo", liga_id=liga.id)
    visitante = Equipo(nombre="Equipo Azul", liga_id=liga.id)
    session.add_all([sport, local, visitante])
    await session.commit()
    for obj in (sport, local, visitante):
        await session.refresh(obj)

    partido = Partido(
        liga_id=liga.id,
        tipo_deporte_id=sport.id,
        equipo_local_id=local.id,
        equipo_visitante_id=visitante.id,
    )
    session.add(partido)
    await session.commit()
    await session.refresh(partido)
    return liga, local, visitante, partido


async def _contar(session: AsyncSession, modelo, *condiciones) -> int:
    return (await session.execute(select(func.count()).select_from(modelo).where(*condiciones))).scalar_one()


@pytest.mark.asyncio
async def test_borrar_liga_con_resultado_enviado_por_el_alumnado(client: AsyncClient, session: AsyncSession):
    user = await create_random_user(session)
    headers = await authentication_token_from_email(client, user.email, session)
    liga, local, _visitante, partido = await _liga_con_partido(session, user)
    otra_liga, _l2, _v2, otro_partido = await _liga_con_partido(session, user, nombre="Otra Liga Inventada")
    liga_id, otra_liga_id = liga.id, otra_liga.id

    session.add_all([
        # Marcador enviado desde la página pública del partido, sin revisar
        PendingAction(
            action_type="marcador_partido",
            status="pending",
            liga_id=liga_id,
            target_id=partido.id,
            data_json={"puntos_local": 3, "puntos_visitante": 1, "nota": "anotado por la mesa"},
        ),
        # Logo propuesto por un equipo, ya revisado
        PendingAction(action_type="logo", status="approved", liga_id=liga_id, target_id=local.id),
        # Acción de otra liga: no debe tocarse
        PendingAction(action_type="marcador_partido", status="pending", liga_id=otra_liga_id, target_id=otro_partido.id),
    ])
    await session.commit()

    response = await client.delete(f"/api/v1/ligas/{liga_id}", headers=headers)
    assert response.status_code == 204

    response = await client.get(f"/api/v1/ligas/{liga_id}", headers=headers)
    assert response.status_code == 404

    session.expire_all()
    # Lo enviado por el alumnado se borra con la liga: no quedan filas huérfanas
    assert await _contar(session, PendingAction, PendingAction.liga_id == liga_id) == 0
    assert await _contar(session, Partido, Partido.liga_id == liga_id) == 0
    assert await _contar(session, Equipo, Equipo.liga_id == liga_id) == 0
    # Lo de la otra liga sigue en su sitio
    assert await _contar(session, PendingAction, PendingAction.liga_id == otra_liga_id) == 1
    assert await _contar(session, Partido, Partido.liga_id == otra_liga_id) == 1


@pytest.mark.asyncio
async def test_borrar_liga_conserva_la_ficha_de_juego_sin_origen(client: AsyncClient, session: AsyncSession):
    """La ficha de juego (wiki) no pertenece a la liga: se conserva, sin la referencia."""
    user = await create_random_user(session)
    headers = await authentication_token_from_email(client, user.email, session)
    liga, _local, _visitante, _partido = await _liga_con_partido(session, user)
    liga_id = liga.id

    ficha = GameSubmission(token_hash="a" * 64, title="Juego inventado", liga_id=liga_id)
    session.add(ficha)
    await session.commit()
    await session.refresh(ficha)
    ficha_id = ficha.id

    response = await client.delete(f"/api/v1/ligas/{liga_id}", headers=headers)
    assert response.status_code == 204

    session.expire_all()
    ficha = (await session.execute(select(GameSubmission).where(GameSubmission.id == ficha_id))).scalar_one()
    assert ficha.title == "Juego inventado"
    assert ficha.liga_id is None
