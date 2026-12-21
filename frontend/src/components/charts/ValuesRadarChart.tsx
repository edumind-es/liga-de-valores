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

import { ResponsiveContainer, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, Tooltip } from 'recharts';

interface ValuesRadarChartProps {
    data: {
        subject: string;
        A: number;
        fullMark: number;
    }[];
}

// Techo «redondo» para el eje: 4 → 4, 7 → 10, 23 → 25, 130 → 150
function techoEscala(maximo: number): number {
    if (maximo <= 5) return Math.max(1, Math.ceil(maximo));
    const paso = maximo <= 50 ? 5 : maximo <= 200 ? 25 : 100;
    return Math.ceil(maximo / paso) * paso;
}

export function ValuesRadarChart({ data }: ValuesRadarChartProps) {
    const techo = techoEscala(Math.max(0, ...data.map((item) => Number(item.A) || 0)));

    return (
        <div className="h-[300px] w-full">
            <ResponsiveContainer width="100%" height="100%">
                <RadarChart cx="50%" cy="50%" outerRadius="80%" data={data}>
                    <PolarGrid stroke="rgba(150,170,199,0.18)" />
                    <PolarAngleAxis
                        dataKey="subject"
                        tick={{ fill: '#b8b1a3', fontSize: 12, fontWeight: 500 }}
                    />
                    <PolarRadiusAxis
                        angle={30}
                        domain={[0, techo]}
                        tickCount={Math.min(techo, 5) + 1}
                        allowDecimals={false}
                        tick={{ fill: 'rgba(150,170,199,0.72)', fontSize: 11 }}
                        axisLine={false}
                    />
                    <Radar
                        name="Puntos"
                        dataKey="A"
                        stroke="#3ddad7"
                        fill="#3ddad7"
                        fillOpacity={0.35}
                        strokeWidth={2}
                    />
                    <Tooltip
                        contentStyle={{
                            backgroundColor: 'rgba(30,27,22,0.94)',
                            border: '1px solid rgba(125,118,106,0.4)',
                            borderRadius: '3px',
                            color: '#ece8dd',
                        }}
                        labelStyle={{ color: '#ece8dd', fontWeight: 600 }}
                        itemStyle={{ color: '#b8b1a3' }}
                    />
                </RadarChart>
            </ResponsiveContainer>
        </div>
    );
}
