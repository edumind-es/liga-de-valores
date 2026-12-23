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
"""Dibujos («representación gráfica») de las fichas de juego.

La BD guarda la ruta absoluta con la que se subió cada dibujo. Las fichas
anteriores a Docker guardan una ruta del servidor antiguo que dentro del
contenedor no existe, aunque el fichero sigue en la carpeta de dibujos.
"""

import os

SUBMISSIONS_PATH = "/app/static/submissions"
GRAPHICS_PATH = os.path.join(SUBMISSIONS_PATH, "graphics")


def resolver_ruta_dibujo(ruta_guardada: str | None) -> str | None:
    """Ruta real del dibujo de una ficha, o None si no hay fichero.

    Prueba primero la ruta tal como está en la BD y, si no existe, busca el
    mismo nombre de fichero en la carpeta de dibujos actual.
    """
    if not ruta_guardada:
        return None
    if os.path.isfile(ruta_guardada):
        return ruta_guardada
    candidata = os.path.join(GRAPHICS_PATH, os.path.basename(ruta_guardada))
    return candidata if os.path.isfile(candidata) else None
