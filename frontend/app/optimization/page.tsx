'use client';

import { useState } from 'react';
import KPICard from '@/components/KPICard';
import GaugeChart from '@/components/GaugeChart';
import { optimizeRotor, OptimizeResponse } from '@/lib/api';
import dynamic from 'next/dynamic';

const Plot = dynamic(() => import('react-plotly.js'), { ssr: false });

export default function OptimizationPage() {
    const [windSpeed, setWindSpeed] = useState(12);
    const [radius, setRadius] = useState(50);
    const [result, setResult] = useState<OptimizeResponse | null>(null);
    const [loading, setLoading] = useState(false);

    const handleOptimize = async () => {
        setLoading(true);
        try {
            const res = await optimizeRotor({ wind_speed: windSpeed, radius });
            setResult(res.data);
        } catch (err) {
            console.error('Optimization failed:', err);
        }
        setLoading(false);
    };

    const trace = result?.convergence_trace ?? [];

    return (
        <div className="space-y-5">
            <h1 className="text-xl font-bold text-white">⚡ Rotor Optimization</h1>

            {/* ── Input controls ── */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="glass-card">
                    <label className="kpi-label">Wind Speed</label>
                    <div className="flex items-center gap-3 mt-2">
                        <input
                            type="range" min={3} max={25} step={0.5} value={windSpeed}
                            onChange={e => setWindSpeed(parseFloat(e.target.value))}
                            className="flex-1"
                        />
                        <span className="font-mono text-brand-400 text-sm">{windSpeed} m/s</span>
                    </div>
                </div>
                <div className="glass-card">
                    <label className="kpi-label">Rotor Radius</label>
                    <div className="flex items-center gap-3 mt-2">
                        <input
                            type="range" min={30} max={80} step={1} value={radius}
                            onChange={e => setRadius(parseFloat(e.target.value))}
                            className="flex-1"
                        />
                        <span className="font-mono text-brand-400 text-sm">{radius} m</span>
                    </div>
                </div>
                <div className="glass-card flex items-end">
                    <button
                        className="btn-primary w-full"
                        onClick={handleOptimize}
                        disabled={loading}
                    >
                        {loading ? '⏳ Optimizing...' : '⚡ Run Optimization'}
                    </button>
                </div>
            </div>

            {result && (
                <>
                    {/* ── Before/After KPI comparison ── */}
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                        <KPICard label="Current Power" value={result.current_power_mw} unit="MW" color="amber" />
                        <KPICard label="Optimal Power" value={result.max_power_mw} unit="MW" color="green" />
                        <KPICard label="Improvement" value={`+${result.improvement_percent.toFixed(1)}%`} color="green" trend="up" />
                        <KPICard label="Status" value={result.success ? 'Converged' : 'Failed'} color={result.success ? 'green' : 'red'} />
                    </div>

                    {/* ── Parameter deltas ── */}
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                        <KPICard label="Optimal Pitch" value={result.optimal_pitch.toFixed(2)} unit="°" />
                        <KPICard label="Optimal TSR" value={result.optimal_tsr.toFixed(2)} />
                        <KPICard label="Iterations" value={result.n_iterations} />
                        <KPICard label="Function Evals" value={result.n_function_evals} />
                    </div>

                    {/* ── Gauges ── */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <GaugeChart
                            label="Optimal Pitch"
                            value={result.optimal_pitch}
                            min={-2}
                            max={15}
                            unit="°"
                            thresholds={{ good: 5, warning: 10 }}
                        />
                        <GaugeChart
                            label="Optimal TSR"
                            value={result.optimal_tsr}
                            min={4}
                            max={10}
                            unit=""
                            thresholds={{ good: 7, warning: 9 }}
                        />
                    </div>

                    {/* ── Convergence chart ── */}
                    {trace.length > 0 && (
                        <div className="glass-card">
                            <h3 className="kpi-label mb-3">Convergence Trace</h3>
                            <Plot
                                data={[
                                    {
                                        x: trace.map((_, i) => i + 1),
                                        y: trace.map(p => p.power / 1e6),
                                        type: 'scatter',
                                        mode: 'lines+markers',
                                        name: 'Power (MW)',
                                        line: { color: '#3b8bff', width: 2 },
                                        marker: { size: 5, color: '#3b8bff' },
                                    },
                                ]}
                                layout={{
                                    paper_bgcolor: 'transparent',
                                    plot_bgcolor: 'transparent',
                                    font: { family: 'Inter', color: '#8892a6', size: 11 },
                                    margin: { l: 55, r: 20, t: 20, b: 40 },
                                    height: 280,
                                    xaxis: {
                                        title: { text: 'Evaluation #', standoff: 10 },
                                        gridcolor: 'rgba(136,146,166,0.1)',
                                    },
                                    yaxis: {
                                        title: { text: 'Power (MW)', standoff: 10 },
                                        gridcolor: 'rgba(136,146,166,0.1)',
                                    },
                                }}
                                config={{ responsive: true, displayModeBar: false }}
                                style={{ width: '100%' }}
                            />
                        </div>
                    )}
                </>
            )}
        </div>
    );
}
