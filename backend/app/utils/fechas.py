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
"""Fechas en la hora del centro para documentos (PDF y CSV).

La base de datos guarda las fechas en UTC. En pantalla las convierte el
navegador; en los documentos que genera el servidor hay que hacerlo aquí.
"""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from app.config import settings

FORMATO_FECHA = "%d/%m/%Y"
FORMATO_FECHA_HORA = "%d/%m/%Y %H:%M"


def a_hora_local(fecha: datetime) -> datetime:
    """Convierte una fecha a la zona horaria de la aplicación (APP_TIMEZONE)."""
    if fecha.tzinfo is None:
        # Sin zona (SQLite en los tests): se guardó en UTC
        fecha = fecha.replace(tzinfo=timezone.utc)
    return fecha.astimezone(ZoneInfo(settings.APP_TIMEZONE))


def tiene_hora(fecha: datetime) -> bool:
    """False si la fecha es un «día sin hora».

    Una jornada solo tiene día (se guarda a medianoche UTC) y los partidos
    generados desde ella heredan esa fecha: no hay una hora real que mostrar.
    """
    if fecha.tzinfo is not None:
        fecha = fecha.astimezone(timezone.utc)
    return (fecha.hour, fecha.minute, fecha.second) != (0, 0, 0)


def formato_fecha_hora(fecha: datetime | None, vacio: str = "") -> str:
    """«15/01/2027 10:00» en hora local; solo «15/01/2027» si es un día sin hora."""
    if fecha is None:
        return vacio
    if not tiene_hora(fecha):
        # El día se lee en UTC, que es como se guardó
        return fecha.strftime(FORMATO_FECHA)
    return a_hora_local(fecha).strftime(FORMATO_FECHA_HORA)


def ahora_local() -> datetime:
    return datetime.now(ZoneInfo(settings.APP_TIMEZONE))
