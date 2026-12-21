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
"""Regresiones de los fallos detectados en la 3.0.2 al grabar los vídeos."""

import base64
import io
import re
import zlib
from datetime import datetime, timezone

import pytest
from httpx import AsyncClient
from PIL import Image
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Equipo, Jornada, Liga, Partido, PendingAction, TipoDeporte
from app.models.game_submission import GameSubmission
from app.services.image_service import ImageService
from app.services.report_service import ReportService
from app.tests.utils.utils import authentication_token_from_email, create_random_user
from app.utils import dibujos
from app.utils.fechas import formato_fecha_hora


async def _liga_con_equipos(session: AsyncSession, user, nombres: list[str], **liga_kwargs):
    liga = Liga(nombre="Liga Regresiones", usuario_id=user.id, **liga_kwargs)
    session.add(liga)
    await session.commit()
    await session.refresh(liga)

    sport = TipoDeporte(nombre="Fútbol Regresiones", codigo=f"FR{liga.id}", tipo_marcador="goles")
    session.add(sport)
    equipos = [Equipo(nombre=nombre, liga_id=liga.id) for nombre in nombres]
    session.add_all(equipos)
    await session.commit()
    await session.refresh(sport)
    for equipo in equipos:
        await session.refresh(equipo)
    return liga, sport, equipos


def _png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (64, 64), (31, 119, 180)).save(buffer, "PNG")
    return buffer.getvalue()


def _texto_pdf(pdf: bytes) -> str:
    """Texto de los flujos de página de un PDF de reportlab (ASCII85 + Flate)."""
    trozos = []
    for flujo in re.findall(rb"stream\r?\n(.*?)endstream", pdf, re.S):
        try:
            trozos.append(zlib.decompress(base64.a85decode(flujo.strip(), adobe=True)).decode("latin-1"))
        except Exception:
            continue
    return "\n".join(trozos)


# ── Fase final ────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_generar_cruces_toma_los_mejores_de_la_clasificacion(client: AsyncClient, session: AsyncSession):
    """«Generar cruces» daba 500: ordenaba por columnas que Equipo no tiene."""
    user = await create_random_user(session)
    headers = await authentication_token_from_email(client, user.email, session)
    liga, sport, equipos = await _liga_con_equipos(session, user, ["A", "B", "C", "D", "Colista"])
    for equipo, puntos in zip(equipos, [10, 8, 5, 3, 0]):
        equipo.puntos_totales = puntos
    await session.commit()

    fase = await client.post(f"/api/v1/ligas/{liga.id}/fases-finales", json={"nombre": "Semifinales"}, headers=headers)
    assert fase.status_code == 201

    response = await client.post(
        f"/api/v1/ligas/{liga.id}/fases-finales/{fase.json()['id']}/generar-cruces",
        json={"top_n": 4, "tipo_deporte_ids": [sport.id]},
        headers=headers,
    )
    assert response.status_code == 200, response.text
    cruces = response.json()["cruces"]
    assert len(cruces) == 2

    result = await session.execute(select(Partido).where(Partido.liga_id == liga.id, Partido.cruce_id.isnot(None)))
    en_cruces = {pid for p in result.scalars().all() for pid in (p.equipo_local_id, p.equipo_visitante_id)}
    assert en_cruces == {equipo.id for equipo in equipos[:4]}


# ── Logos de equipo ───────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_logo_del_docente_se_aplica_sin_aprobacion(client: AsyncClient, session: AsyncSession, tmp_path, monkeypatch):
    """El dueño de la liga no deja su propio logo pendiente de su propia revisión."""
    monkeypatch.setattr(ImageService, "UPLOAD_DIR", tmp_path)
    user = await create_random_user(session)
    assert not user.is_superuser
    headers = await authentication_token_from_email(client, user.email, session)
    liga, _, equipos = await _liga_con_equipos(session, user, ["Delfines"])

    response = await client.post(
        f"/api/v1/equipos/{equipos[0].id}/logo",
        files={"file": ("delfines.png", _png(), "image/png")},
        headers=headers,
    )
    assert response.status_code == 200, response.text
    assert response.json()["pending"] is False

    await session.refresh(equipos[0])
    assert equipos[0].logo_url == response.json()["logo_url"]
    assert equipos[0].logo_filename.startswith("team_logos/")

    pendientes = await session.execute(select(PendingAction).where(PendingAction.liga_id == liga.id))
    assert pendientes.scalars().all() == []


@pytest.mark.asyncio
async def test_logo_aprobado_guarda_la_ruta_con_carpeta(client: AsyncClient, session: AsyncSession):
    """Al aprobar una propuesta, logo_filename quedaba sin «team_logos/» y la imagen daba 404."""
    user = await create_random_user(session)
    headers = await authentication_token_from_email(client, user.email, session)
    liga, _, equipos = await _liga_con_equipos(session, user, ["Linces"])

    pendiente = PendingAction(
        action_type="logo",
        status="pending",
        liga_id=liga.id,
        target_id=equipos[0].id,
        data_json={"logo_url": "/static/uploads/team_logos/team_9_abc.webp", "logo_filename": "team_9_abc.webp"},
    )
    session.add(pendiente)
    await session.commit()
    await session.refresh(pendiente)

    response = await client.put(f"/api/v1/pending-actions/{pendiente.id}/approve", json={}, headers=headers)
    assert response.status_code == 200, response.text

    await session.refresh(equipos[0])
    assert equipos[0].logo_url == "/static/uploads/team_logos/team_9_abc.webp"
    assert equipos[0].logo_filename == "team_logos/team_9_abc.webp"


# ── Calendario ────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_partidos_generados_llevan_la_fecha_de_la_jornada(client: AsyncClient, session: AsyncSession):
    user = await create_random_user(session)
    headers = await authentication_token_from_email(client, user.email, session)
    liga, sport, _ = await _liga_con_equipos(session, user, [f"Equipo {i}" for i in range(1, 6)])

    fecha = datetime(2027, 1, 15, 9, 0, tzinfo=timezone.utc)
    jornada = Jornada(nombre="Jornada 1", numero=1, liga_id=liga.id, fecha_inicio=fecha)
    session.add(jornada)
    await session.commit()
    await session.refresh(jornada)

    response = await client.post(
        f"/api/v1/jornadas/{jornada.id}/generar-calendario?tipo_deporte_id={sport.id}",
        headers=headers,
    )
    assert response.status_code in (200, 201), response.text

    result = await session.execute(select(Partido).where(Partido.jornada_id == jornada.id))
    partidos = result.scalars().all()
    assert partidos
    for partido in partidos:
        assert partido.fecha_hora.replace(tzinfo=timezone.utc) == fecha


# ── Marcador ──────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_marcador_no_se_edita_con_el_partido_finalizado(client: AsyncClient, session: AsyncSession):
    user = await create_random_user(session)
    headers = await authentication_token_from_email(client, user.email, session)
    liga, sport, equipos = await _liga_con_equipos(session, user, ["Local", "Visitante"])

    partido = Partido(
        liga_id=liga.id,
        tipo_deporte_id=sport.id,
        equipo_local_id=equipos[0].id,
        equipo_visitante_id=equipos[1].id,
        marcador={"goles_local": 3, "goles_visitante": 2},
        finalizado=True,
    )
    session.add(partido)
    await session.commit()
    await session.refresh(partido)

    response = await client.put(
        f"/api/v1/partidos/{partido.id}/marcador",
        json={"marcador": {"goles_local": 0, "goles_visitante": 9}, "expected_version": partido.marcador_version},
        headers=headers,
    )
    assert response.status_code == 400
    assert "finalizado" in response.json()["detail"]

    await session.refresh(partido)
    assert partido.marcador == {"goles_local": 3, "goles_visitante": 2}


# ── Analítica de equipo ───────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_historial_del_equipo_agrupa_por_jornada(client: AsyncClient, session: AsyncSession):
    """Jugar y arbitrar en la misma jornada daba dos puntos «J1» en el gráfico."""
    user = await create_random_user(session)
    headers = await authentication_token_from_email(client, user.email, session)
    liga, sport, (a, b, c) = await _liga_con_equipos(session, user, ["A", "B", "C"])

    j1 = Jornada(nombre="Jornada 1", numero=1, liga_id=liga.id)
    j2 = Jornada(nombre="Jornada 2", numero=2, liga_id=liga.id)
    session.add_all([j1, j2])
    await session.commit()

    comun = dict(liga_id=liga.id, tipo_deporte_id=sport.id, finalizado=True)
    session.add_all([
        # J1: A juega de local y además arbitra otro partido
        Partido(jornada_id=j1.id, equipo_local_id=a.id, equipo_visitante_id=b.id, arbitro_id=c.id,
                puntos_juego_limpio_local=1, puntos_grada_local=1.0, **comun),
        Partido(jornada_id=j1.id, equipo_local_id=b.id, equipo_visitante_id=c.id, arbitro_id=a.id,
                arbitro_conocimiento=8, arbitro_gestion=6, arbitro_apoyo=10, **comun),
        # J2: A juega de visitante
        Partido(jornada_id=j2.id, equipo_local_id=c.id, equipo_visitante_id=a.id, arbitro_id=b.id,
                puntos_juego_limpio_visitante=1, puntos_grada_visitante=0.5, **comun),
    ])
    await session.commit()

    response = await client.get(f"/api/v1/equipos/{a.id}/stats_history", headers=headers)
    assert response.status_code == 200, response.text
    historial = response.json()

    assert [item["jornada"] for item in historial] == ["J1", "J2"]
    assert historial[0]["partidos"] == 2
    assert historial[0]["juego_limpio"] == 1
    assert historial[0]["grada"] == 1.0
    assert historial[0]["arbitraje"] == 8.0
    assert historial[0]["roles"] == ["local", "arbitro"]
    assert historial[1]["grada"] == 0.5


# ── Acta en PDF ───────────────────────────────────────────────────────────


def test_fechas_de_documentos_en_hora_local():
    # Invierno (UTC+1) y verano (UTC+2) en Europe/Madrid
    assert formato_fecha_hora(datetime(2027, 1, 15, 9, 0, tzinfo=timezone.utc)) == "15/01/2027 10:00"
    assert formato_fecha_hora(datetime(2027, 6, 15, 9, 0, tzinfo=timezone.utc)) == "15/06/2027 11:00"
    # Las fechas sin zona vienen de la BD en UTC
    assert formato_fecha_hora(datetime(2027, 1, 15, 9, 0)) == "15/01/2027 10:00"
    assert formato_fecha_hora(None) == ""
    # Partido que hereda el día de su jornada (medianoche UTC): día sin hora inventada
    assert formato_fecha_hora(datetime(2027, 1, 15, 0, 0, tzinfo=timezone.utc)) == "15/01/2027"
    assert formato_fecha_hora(datetime(2027, 6, 15, 0, 0)) == "15/06/2027"


def test_acta_pdf_muestra_la_jornada_y_no_inventa_valores():
    partido = {
        "fecha_hora": "15/01/2027 10:00",
        "jornada_id": 180,
        "jornada_nombre": "Jornada 3",
        "jornada_numero": 3,
        "tipo_deporte": {"nombre": "Fútbol"},
        "equipo_local": {"nombre": "Delfines & Compañía del Tercer Ciclo de Primaria"},
        "equipo_visitante": {"nombre": "Linces"},
        "arbitro_nombre": "Halcones",
        "grada_local_nombre": "Tortugas",
        "grada_visitante_nombre": None,
        "slot_4_label": "Tutor de grada local",
        "slot_5_label": "Tutor de grada visitante",
        "modo_evaluacion": "clasico",
        "marcador_local": 3,
        "marcador_visitante": 2,
        "puntos_local": 3,
        "puntos_visitante": 1,
        "grada_animar_local": 3,
        "grada_animar_visitante": None,
    }
    pdf = ReportService.generate_acta_partido_pdf(partido)
    assert pdf.startswith(b"%PDF")

    texto = _texto_pdf(pdf)
    assert "Jornada: Jornada 3" in texto
    assert "180" not in texto          # id interno de la jornada
    assert "None" not in texto         # criterios sin evaluar
    assert "Sin asignar" not in texto  # roles que el formato del partido no usa
    assert "Tutor de grada local: Tortugas" in texto


# ── Dibujos de las fichas de juego ────────────────────────────────────────


@pytest.mark.asyncio
async def test_dibujo_de_ficha_con_ruta_antigua_se_sirve(client: AsyncClient, session: AsyncSession, tmp_path, monkeypatch):
    """Las fichas anteriores a Docker guardan una ruta que ya no existe; el fichero sigue en la carpeta."""
    monkeypatch.setattr(dibujos, "GRAPHICS_PATH", str(tmp_path))
    (tmp_path / "campo.png").write_bytes(_png())

    con_dibujo = GameSubmission(
        token_hash="ficha-ruta-antigua", title="Tres en raya", is_public=True,
        representacion_grafica="/var/www/servidor-antiguo/static/submissions/graphics/campo.png",
    )
    sin_fichero = GameSubmission(
        token_hash="ficha-dibujo-perdido", title="Pilla-pilla", is_public=True,
        representacion_grafica="/app/static/submissions/graphics/perdido.png",
    )
    session.add_all([con_dibujo, sin_fichero])
    await session.commit()
    await session.refresh(con_dibujo)
    await session.refresh(sin_fichero)

    imagen = await client.get(f"/api/v1/game-resources/wiki/{con_dibujo.id}/graphics")
    assert imagen.status_code == 200
    assert imagen.headers["content-type"] == "image/png"
    assert imagen.content == _png()

    ficha = await client.get(f"/api/v1/game-resources/wiki/{con_dibujo.id}")
    assert ficha.json()["has_graphics"] is True

    # Sin fichero no se anuncia un dibujo: la ficha no enseña una imagen rota
    ficha_perdida = await client.get(f"/api/v1/game-resources/wiki/{sin_fichero.id}")
    assert ficha_perdida.json()["has_graphics"] is False
    assert (await client.get(f"/api/v1/game-resources/wiki/{sin_fichero.id}/graphics")).status_code == 404
