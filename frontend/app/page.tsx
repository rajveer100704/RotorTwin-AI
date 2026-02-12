'use client';

import { useState, useEffect, useCallback, useRef } from 'react';
import KPICard from '@/components/KPICard';
import ControlPanel from '@/components/ControlPanel';
import PowerChart from '@/components/PowerChart';
import {
    predictPower,
    getDiagnostics,
    optimizeRotor,
    getHealth,
    PredictResponse,
    DiagnosticsResponse,
    HealthResponse,
} from '@/lib/api';

export default function DashboardPage() {
    // ── State ──
    const [windSpeed, setWindSpeed] = useState(10);
    const [pitch, setPitch] = useState(2);
    const [radius, setRadius] = useState(50);
    const [tsr, setTsr] = useState(7);

    const [physicsPred, setPhysicsPred] = useState<PredictResponse | null>(null);
    const [mlPred, setMlPred] = useState<PredictResponse | null>(null);
    const [diagnostics, setDiagnostics] = useState<DiagnosticsResponse | null>(null);
    const [health, setHealth] = useState<HealthResponse | null>(null);
    const [simulating, setSimulating] = useState(false);
    const [optimizing, setOptimizing] = useState(false);
    const [loading, setLoading] = useState(false);

    const simRef = useRef<NodeJS.Timeout | null>(null);
    const debounceRef = useRef<NodeJS.Timeout | null>(null);

    // ── Fetch predictions ──
    const fetchData = useCallback(async (ws: number, p: number, r: number, t: number) => {
        setLoading(true);
        try {
            const [physRes, diagRes] = await Promise.all([
                predictPower({ wind_speed: ws, pitch: p, radius: r, tsr: t, mode: 'physics' }),
                getDiagnostics({ wind_speed: ws, pitch: p, radius: r, tsr: t, include_power_curve: true }),
            ]);
            setPhysicsPred(physRes.data);
            setDiagnostics(diagRes.data);

            // Try ML prediction (may fail if not trained)
            try {
                const mlRes = await predictPower({ wind_speed: ws, pitch: p, radius: r, tsr: t, mode: 'ml' });
                setMlPred(mlRes.data);
            } catch {
                setMlPred(null);
            }
        } catch (err) {
            console.error('Prediction error:', err);
        }
        setLoading(false);
    }, []);

    // ── Debounced fetch on slider change ──
    useEffect(() => {
        if (simulating) return; // Skip during simulation
        if (debounceRef.current) clearTimeout(debounceRef.current);
        debounceRef.current = setTimeout(() => {
            fetchData(windSpeed, pitch, radius, tsr);
        }, 300);
        return () => { if (debounceRef.current) clearTimeout(debounceRef.current); };
    }, [windSpeed, pitch, radius, tsr, simulating, fetchData]);

    // ── Health check ──
    useEffect(() => {
        getHealth().then(r => setHealth(r.data)).catch(() => { });
        const iv = setInterval(() => {
            getHealth().then(r => setHealth(r.data)).catch(() => { });
        }, 15000);
        return () => clearInterval(iv);
    }, []);

    // ── Real-time simulation ──
    const toggleSim = () => {
        if (simulating) {
            if (simRef.current) clearInterval(simRef.current);
            simRef.current = null;
            setSimulating(false);
        } else {
            setSimulating(true);
            simRef.current = setInterval(() => {
                setWindSpeed(prev => {
                    const drift = (Math.random() - 0.5) * 1.5;
                    return Math.min(25, Math.max(3, parseFloat((prev + drift).toFixed(1))));
                });
            }, 2000);
        }
    };

    // ── Auto-fetch during simulation ──
    useEffect(() => {
        if (!simulating) return;
        const iv = setInterval(() => {
            fetchData(windSpeed, pitch, radius, tsr);
        }, 2500);
        return () => clearInterval(iv);
    }, [simulating, windSpeed, pitch, radius, tsr, fetchData]);

    // ── Optimize ──
    const handleOptimize = async () => {
        setOptimizing(true);
        try {
            const res = await optimizeRotor({ wind_speed: windSpeed, radius });
            setPitch(parseFloat(res.data.optimal_pitch.toFixed(1)));
            setTsr(parseFloat(res.data.optimal_tsr.toFixed(1)));
        } catch (err) {
            console.error('Optimization error:', err);
        }
        setOptimizing(false);
    };

    // ── Derived values ──
    const physicsPower = physicsPred?.power_mw ?? 0;
    const mlPower = mlPred?.power_mw ?? null;
    const cp = physicsPred?.cp ?? 0;
    const errorPct = diagnostics?.error_percent ?? null;
    const ciRange = diagnostics?.ci_lower_mw != null && diagnostics?.ci_upper_mw != null
        ? `${diagnostics.ci_lower_mw.toFixed(3)} — ${diagnostics.ci_upper_mw.toFixed(3)}`
        : '—';
    const modelHealthy = health?.model_loaded ?? false;

    return (
        <div className="space-y-5">
            {/* ── Health banner ── */}
            <div className="flex items-center gap-2 text-xs">
                <span className={`status-dot ${health?.status === 'healthy' ? 'healthy' : 'error'}`} />
                <span className="text-gray-500">
                    API {health?.status ?? 'connecting...'} · v{health?.version ?? '—'}
                    {health?.model_loaded ? ' · ML ✓' : ' · ML ✗'}
                    {health?.mlflow_connected ? ' · MLflow ✓' : ''}
                </span>
                {loading && <span className="ml-auto text-brand-400 animate-pulse text-xs font-mono">computing...</span>}
            </div>

            {/* ── KPI Strip ── */}
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
                <KPICard label="Wind Speed" value={windSpeed} unit="m/s" color="cyan" />
                <KPICard label="Physics Power" value={physicsPower} unit="MW" color="cyan" />
                <KPICard label="ML Power" value={mlPower ?? '—'} unit="MW" color="default" />
                <KPICard label="Error %" value={errorPct != null ? errorPct.toFixed(1) + '%' : '—'} color={errorPct != null && errorPct < 5 ? 'green' : 'amber'} />
                <KPICard label="95% CI (MW)" value={ciRange} color="default" />
                <KPICard label="Model Health" value={modelHealthy ? 'Online' : 'Offline'}
                    color={modelHealthy ? 'green' : 'red'} />
            </div>

            {/* ── Main content ── */}
            <div className="grid grid-cols-1 lg:grid-cols-4 gap-5">
                {/* Control Panel */}
                <div className="lg:col-span-1">
                    <ControlPanel
                        windSpeed={windSpeed}
                        pitch={pitch}
                        radius={radius}
                        tsr={tsr}
                        simulating={simulating}
                        onWindSpeedChange={setWindSpeed}
                        onPitchChange={setPitch}
                        onRadiusChange={setRadius}
                        onTsrChange={setTsr}
                        onSimToggle={toggleSim}
                        onOptimize={handleOptimize}
                        optimizing={optimizing}
                    />

                    {/* Extra info */}
                    <div className="glass-card mt-3 text-xs text-gray-500 space-y-1">
                        <div className="flex justify-between">
                            <span>Cp</span>
                            <span className="font-mono text-gray-300">{cp.toFixed(4)}</span>
                        </div>
                        <div className="flex justify-between">
                            <span>Swept Area</span>
                            <span className="font-mono text-gray-300">{(physicsPred?.swept_area_m2 ?? 0).toFixed(0)} m²</span>
                        </div>
                        {simulating && (
                            <div className="flex items-center gap-1 text-accent-green mt-2">
                                <span className="status-dot healthy" />
                                <span>Live simulation active</span>
                            </div>
                        )}
                    </div>
                </div>

                {/* Power Chart */}
                <div className="lg:col-span-3">
                    <PowerChart
                        powerCurve={diagnostics?.power_curve ?? null}
                        currentWindSpeed={windSpeed}
                        currentPhysicsPower={physicsPred?.power_watts ?? 0}
                        currentMlPower={mlPred?.power_watts ?? null}
                    />
                </div>
            </div>
        </div>
    );
}
