'use client';

import dynamic from 'next/dynamic';
import { PowerCurvePoint } from '@/lib/api';

const Plot = dynamic(() => import('react-plotly.js'), { ssr: false });

interface PowerChartProps {
    powerCurve: PowerCurvePoint[] | null;
    currentWindSpeed: number;
    currentPhysicsPower: number;
    currentMlPower: number | null;
}

export default function PowerChart({ powerCurve, currentWindSpeed, currentPhysicsPower, currentMlPower }: PowerChartProps) {
    if (!powerCurve || powerCurve.length === 0) {
        return (
            <div className="glass-card flex items-center justify-center h-[420px]">
                <p className="text-gray-500">No power curve data. Run a diagnostics query.</p>
            </div>
        );
    }

    const ws = powerCurve.map(p => p.wind_speed);
    const physPower = powerCurve.map(p => p.physics_power_mw);
    const hasMl = powerCurve[0]?.ml_mean_mw != null;
    const mlMean = hasMl ? powerCurve.map(p => p.ml_mean_mw!) : [];
    const ciLower = hasMl ? powerCurve.map(p => p.ci_lower_mw!) : [];
    const ciUpper = hasMl ? powerCurve.map(p => p.ci_upper_mw!) : [];

    const traces: Plotly.Data[] = [];

    // CI band (fill between)
    if (hasMl && ciLower.length > 0) {
        traces.push({
            x: [...ws, ...ws.slice().reverse()],
            y: [...ciUpper, ...ciLower.slice().reverse()],
            fill: 'toself',
            fillcolor: 'rgba(59, 139, 255, 0.1)',
            line: { color: 'transparent' },
            name: '95% CI',
            hoverinfo: 'skip',
            showlegend: true,
        } as Plotly.Data);
    }

    // Physics power
    traces.push({
        x: ws,
        y: physPower,
        mode: 'lines',
        name: 'Physics (BEM)',
        line: { color: '#18ffff', width: 2, dash: 'dash' },
        hovertemplate: 'Wind: %{x:.1f} m/s<br>Power: %{y:.3f} MW<extra>Physics</extra>',
    } as Plotly.Data);

    // ML mean
    if (hasMl) {
        traces.push({
            x: ws,
            y: mlMean,
            mode: 'lines',
            name: 'ML Surrogate',
            line: { color: '#3b8bff', width: 2.5 },
            hovertemplate: 'Wind: %{x:.1f} m/s<br>Power: %{y:.3f} MW<extra>ML</extra>',
        } as Plotly.Data);
    }

    // Current operating point marker
    traces.push({
        x: [currentWindSpeed],
        y: [currentPhysicsPower / 1e6],
        mode: 'markers',
        name: 'Current',
        marker: {
            size: 12,
            color: '#00e676',
            symbol: 'diamond',
            line: { width: 2, color: '#0a0e17' },
        },
        hovertemplate: 'Wind: %{x:.1f} m/s<br>Power: %{y:.3f} MW<extra>Current</extra>',
    } as Plotly.Data);

    return (
        <div className="glass-card">
            <Plot
                data={traces}
                layout={{
                    paper_bgcolor: 'transparent',
                    plot_bgcolor: 'transparent',
                    font: { family: 'Inter, sans-serif', color: '#8892a6', size: 11 },
                    margin: { l: 55, r: 20, t: 30, b: 45 },
                    height: 400,
                    xaxis: {
                        title: { text: 'Wind Speed (m/s)', standoff: 10 },
                        gridcolor: 'rgba(136,146,166,0.1)',
                        zerolinecolor: 'rgba(136,146,166,0.15)',
                        range: [3, 25],
                    },
                    yaxis: {
                        title: { text: 'Power (MW)', standoff: 10 },
                        gridcolor: 'rgba(136,146,166,0.1)',
                        zerolinecolor: 'rgba(136,146,166,0.15)',
                    },
                    legend: {
                        orientation: 'h',
                        x: 0.5,
                        xanchor: 'center',
                        y: -0.15,
                        font: { size: 10 },
                    },
                    hovermode: 'x unified',
                }}
                config={{ responsive: true, displayModeBar: false }}
                style={{ width: '100%' }}
            />
        </div>
    );
}
