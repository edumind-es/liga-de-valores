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

import { Link } from 'react-router-dom';
import { BookOpen, Camera, Download, Heart, HelpCircle, Send, Share2, Trophy } from 'lucide-react';
import PublicEditorialShell from '@/components/layout/PublicEditorialShell';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';

export default function FAQ() {
    return (
        <PublicEditorialShell
            title="Preguntas frecuentes"
            eyebrow="Guía de uso y contexto"
            description="Resumen claro de acceso, filosofía del proyecto y recursos útiles para docentes, alumnado y comunidad."
            actions={(
                <div className="flex flex-wrap gap-2">
                    <Button asChild variant="editorialOutline">
                        <a href="https://instagram.com/edumind_es" target="_blank" rel="noopener noreferrer">
                            <Camera className="h-4 w-4" />
                            @edumind_es
                        </a>
                    </Button>
                    <Button asChild variant="editorialOutline">
                        <a href="https://t.me/liga_valores" target="_blank" rel="noopener noreferrer">
                            <Send className="h-4 w-4" />
                            Canal Telegram
                        </a>
                    </Button>
                </div>
            )}
        >
            <section className="grid gap-6 md:grid-cols-2">
                <Card variant="editorial" className="editorial-card">
                    <CardHeader>
                        <CardTitle className="flex items-center gap-3 text-[var(--editorial-ink)]">
                            <Trophy className="h-6 w-6 text-[#315b9a]" />
                            Que es Liga EDUmind
                        </CardTitle>
                        <CardDescription className="text-[var(--editorial-muted)]">
                            Plataforma de gestión de ligas escolares con foco en juego, valores y evaluación competencial.
                        </CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-3 text-sm leading-relaxed text-[var(--editorial-ink)]">
                        <p>
                            Liga EDUmind no solo cuenta resultados deportivos: integra roles de equipo, seguimiento educativo y dinámicas de aula.
                        </p>
                        <p>
                            Forma parte del ecosistema EDUmind, de Luis Vilela Acuña, para llevar la Educación Física a experiencias más narrativas, accesibles y reutilizables.
                        </p>
                    </CardContent>
                </Card>

                <Card variant="editorial" className="editorial-card">
                    <CardHeader>
                        <CardTitle className="flex items-center gap-3 text-[var(--editorial-ink)]">
                            <Heart className="h-6 w-6 text-[#b95f64]" />
                            Es gratuito
                        </CardTitle>
                        <CardDescription className="text-[var(--editorial-muted)]">
                            Uso abierto para centros y profesorado, con soporte comunitario y donación voluntaria.
                        </CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-3 text-sm leading-relaxed text-[var(--editorial-ink)]">
                        <p>
                            Sí, la plataforma es gratuita y de código abierto. La donación solo ayuda a sostener infraestructura y mejoras, nunca desbloquea funciones básicas.
                        </p>
                        <Button asChild variant="editorialOutline">
                            <a href="https://donar.edumind.es" target="_blank" rel="noopener noreferrer">
                                Apoyar el proyecto
                            </a>
                        </Button>
                    </CardContent>
                </Card>

                <Card variant="editorial" className="editorial-card md:col-span-2">
                    <CardHeader>
                        <CardTitle className="flex items-center gap-3 text-[var(--editorial-ink)]">
                            <Share2 className="h-6 w-6 text-[#315b9a]" />
                            Cómo participar
                        </CardTitle>
                        <CardDescription className="text-[var(--editorial-muted)]">
                            Dos caminos principales: uso docente en aula y colaboración abierta con la comunidad.
                        </CardDescription>
                    </CardHeader>
                    <CardContent className="grid gap-5 text-sm leading-relaxed text-[var(--editorial-ink)] md:grid-cols-2">
                        <div className="space-y-3 rounded-xl border border-[var(--editorial-border)] bg-[#f8fbff] p-4">
                            <h3 className="font-semibold text-[var(--editorial-ink)]">Para docentes</h3>
                            <ul className="list-disc space-y-2 pl-5 text-[var(--editorial-muted)]">
                                <li>Crea ligas para tus grupos y cursos.</li>
                                <li>Gestiona equipos, jornadas, clasificaciones y evaluación.</li>
                                <li>Comparte paneles públicos sin exponer administración interna.</li>
                            </ul>
                        </div>
                        <div className="space-y-3 rounded-xl border border-[var(--editorial-border)] bg-[#f8fbff] p-4">
                            <h3 className="font-semibold text-[var(--editorial-ink)]">Para la comunidad</h3>
                            <ul className="list-disc space-y-2 pl-5 text-[var(--editorial-muted)]">
                                <li>Propone deportes o materiales reutilizables.</li>
                                <li>Comparte experiencias y adaptaciones didacticas.</li>
                                <li>Ayuda a mejorar el proyecto con feedback real de aula.</li>
                            </ul>
                        </div>
                    </CardContent>
                </Card>

                <Card variant="editorial" className="editorial-card md:col-span-2">
                    <CardHeader>
                        <CardTitle className="flex items-center gap-3 text-[var(--editorial-ink)]">
                            <BookOpen className="h-6 w-6 text-[#315b9a]" />
                            Recursos didacticos reales
                        </CardTitle>
                        <CardDescription className="text-[var(--editorial-muted)]">
                            Un ejemplo completo para ver cómo aterriza la metodología en una unidad concreta.
                        </CardDescription>
                    </CardHeader>
                    <CardContent className="flex flex-col gap-4 text-sm leading-relaxed text-[var(--editorial-ink)] md:flex-row md:items-center md:justify-between">
                        <p className="max-w-3xl">
                            Hemos preparado una unidad de ejemplo basada en el Modelo de Educación Deportiva y Aprendizaje Cooperativo para que puedas traducir la teoría a una implementación real dentro de Liga EDUmind.
                        </p>
                        <Button asChild>
                            <Link to="/ejemplo-didactico">Ver unidad didáctica</Link>
                        </Button>
                    </CardContent>
                </Card>

                <Card variant="editorial" className="editorial-card md:col-span-2">
                    <CardHeader>
                        <CardTitle className="flex items-center gap-3 text-[var(--editorial-ink)]">
                            <HelpCircle className="h-6 w-6 text-[#315b9a]" />
                            Preguntas tecnicas
                        </CardTitle>
                        <CardDescription className="text-[var(--editorial-muted)]">
                            Respuestas rápidas sobre instalación, acceso y ampliación del catálogo.
                        </CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-3 text-sm text-[var(--editorial-ink)]">
                        <details className="rounded-xl border border-[var(--editorial-border)] bg-[#f8fbff] p-4">
                            <summary className="cursor-pointer list-none font-semibold text-[var(--editorial-ink)]">
                                Necesito instalar algo
                            </summary>
                            <p className="mt-3 leading-relaxed text-[var(--editorial-muted)]">
                                No es obligatorio. Funciona directamente desde el navegador. Pero puedes instalarla como app en cualquier dispositivo sin pasar por ninguna tienda — el botón de instalación aparece en la barra superior cuando inicias sesión.
                            </p>
                            <Button asChild variant="editorialOutline" className="mt-3">
                                <Link to="/pwa">
                                    <Download className="h-4 w-4" />
                                    Guía completa de instalación
                                </Link>
                            </Button>
                        </details>
                        <details className="rounded-xl border border-[var(--editorial-border)] bg-[#f8fbff] p-4">
                            <summary className="cursor-pointer list-none font-semibold text-[var(--editorial-ink)]">
                                ¿Puedo usarla en mi centro sin depender de este servidor?
                            </summary>
                            <p className="mt-3 leading-relaxed text-[var(--editorial-muted)]">
                                Sí. Al ser software libre, puedes descargar la aplicación completa e instalarla en un equipo del centro (modo aula): los datos del alumnado no salen de ese equipo y, tras la instalación, funciona sin internet.
                            </p>
                            <Button asChild variant="editorialOutline" className="mt-3">
                                <Link to="/instalar-centro">
                                    <Download className="h-4 w-4" />
                                    Descarga e instrucciones
                                </Link>
                            </Button>
                        </details>
                        <details className="rounded-xl border border-[var(--editorial-border)] bg-[#f8fbff] p-4">
                            <summary className="cursor-pointer list-none font-semibold text-[var(--editorial-ink)]">
                                Cómo propongo un deporte nuevo
                            </summary>
                            <p className="mt-3 leading-relaxed text-[var(--editorial-muted)]">
                                Puedes usar la ruta de propuesta desde el pie de página o compartir la idea con Luis Vilela Acuña (contacto@edumind.es) para evaluar integración en el catálogo común.
                            </p>
                        </details>
                        <details className="rounded-xl border border-[var(--editorial-border)] bg-[#f8fbff] p-4">
                            <summary className="cursor-pointer list-none font-semibold text-[var(--editorial-ink)]">
                                Créditos, licencia y material ajeno
                            </summary>
                            <div className="mt-3 space-y-2 leading-relaxed text-[var(--editorial-muted)]">
                                <p>
                                    Liga de Valores es software libre de Luis Vilela Acuña · EDUmind®, con licencia doble{' '}
                                    <a className="underline" href="https://www.gnu.org/licenses/agpl-3.0.html" target="_blank" rel="noopener noreferrer">AGPL-3.0-or-later</a>
                                    {' '}/{' '}
                                    <a className="underline" href="https://eupl.eu/1.2/es/" target="_blank" rel="noopener noreferrer">EUPL-1.2</a>.
                                    El código está en{' '}
                                    <a className="underline" href="https://github.com/edumind-es/liga-de-valores" target="_blank" rel="noopener noreferrer">GitHub</a>.
                                </p>
                                <p>
                                    Los pictogramas de las fichas de juego son de ARASAAC. Autor pictogramas: Sergio Palao. Origen: ARASAAC (http://www.arasaac.org). Licencia: CC BY-NC-SA. Propiedad: Gobierno de Aragón (España).
                                </p>
                                <p>
                                    Tipografías (Outfit, IBM Plex Mono, Atkinson Hyperlegible, Literata) con licencia OFL 1.1, servidas desde esta misma web; iconos Lucide (ISC) y componentes Radix (MIT). Lista completa en{' '}
                                    <a className="underline" href="https://github.com/edumind-es/liga-de-valores/blob/main/CREDITS.md" target="_blank" rel="noopener noreferrer">CREDITS.md</a>.
                                </p>
                            </div>
                        </details>
                    </CardContent>
                </Card>
            </section>
        </PublicEditorialShell>
    );
}
