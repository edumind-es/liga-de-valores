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
Modelo Equipo - Equipos participantes en una liga.
"""
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Equipo(Base):
    """Equipo participante en una liga."""
    __tablename__ = "equipos"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    logo_filename = Column(String(255), nullable=True)
    color_principal = Column(String(7), nullable=True)  # Hex color (#FF5733)
    logo_url = Column(String(255), nullable=True)  # URL to team logo image
    
    # Token de acceso público (para QR)
    acceso_token = Column(String(64), unique=True, nullable=True, index=True)
    
    # Liga a la que pertenece
    liga_id = Column(Integer, ForeignKey("ligas.id"), nullable=False, index=True)
    
    # Estadísticas acumuladas (denormalizadas para performance)
    puntos_totales = Column(Integer, default=0)
    ganados = Column(Integer, default=0)
    empatados = Column(Integer, default=0)
    perdidos = Column(Integer, default=0)
    
    # Puntos educativos acumulados
    puntos_juego_limpio = Column(Integer, default=0)
    puntos_arbitro = Column(Integer, default=0)
    puntos_grada = Column(Float, default=0.0)  # Soporta medios puntos (0, 0.5, 1)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relaciones
    liga = relationship("Liga", back_populates="equipos")

    # Partidos que juega el equipo: se borran con él (como local y como visitante),
    # y con cada partido lo que cuelga de él (notas, evaluaciones personalizadas).
    # Las claves foráneas partidos.equipo_*_id no llevan ON DELETE CASCADE, así que
    # sin esta cascada del ORM borrar un equipo con partidos fallaba con un error 500.
    # Sin «delete-orphan» a propósito: cambiar el equipo de un partido no debe borrarlo.
    partidos_local = relationship(
        "Partido",
        foreign_keys="Partido.equipo_local_id",
        back_populates="equipo_local",
        cascade="save-update, merge, delete",
    )
    partidos_visitante = relationship(
        "Partido",
        foreign_keys="Partido.equipo_visitante_id",
        back_populates="equipo_visitante",
        cascade="save-update, merge, delete",
    )
    # Partidos de otros equipos donde este solo arbitra o hace de grada: no se
    # borran; al borrar el equipo el ORM deja el puesto vacío (NULL) en el partido.
    partidos_arbitrados = relationship(
        "Partido", foreign_keys="Partido.arbitro_id", back_populates="arbitro"
    )
    partidos_grada_local = relationship(
        "Partido", foreign_keys="Partido.tutor_grada_local_id", back_populates="tutor_grada_local"
    )
    partidos_grada_visitante = relationship(
        "Partido", foreign_keys="Partido.tutor_grada_visitante_id", back_populates="tutor_grada_visitante"
    )
    # estudiantes = relationship("Student", back_populates="equipo", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Equipo(id={self.id}, nombre='{self.nombre}', puntos={self.puntos_totales})>"
