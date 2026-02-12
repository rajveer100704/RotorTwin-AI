'use client';

import { useState, useEffect } from 'react';
import dynamic from 'next/dynamic';
import KPICard from '@/components/KPICard';
import {
    getHealth, trainModel, getModelStats,
    HealthResponse, TrainResponse, ModelStatsResponse,
} from '@/lib/api';

const Plot = dynamic(() => import('react-plotly.js'), { ssr: false });

export default function MonitoringPage() {
    const [health, setHealth] = useState<HealthResponse | null>(null);
    const [trainResult, setTrainResult] = useState<TrainResponse | null>(null);
    const [training, setTraining] = useState(false);
    const [stats, setStats] = useState<ModelStatsResponse | null>(null);
    const [loadingStats, setLoadingStats] = useState(false);

    useEffect(() => {
        const fetchHealth = () => getHealth().then(r => setHealth(r.data)).catch(() => { });
        fetchHealth();
        const iv = setInterval(fetchHealth, 10000);
        return () => clearInterval(iv);
    }, []);

    // Auto-fetch model stats if model is loaded
    useEffect(() => {
        if (health?.model_loaded && !stats && !loadingStats) {
            setLoadingStats(true);
            getModelStats()
                .then(r => setStats(r.data))
                .catch(() => { })
                .finally(() => setLoadingStats(false));
        }
    }, [health?.model_loaded, stats, loadingStats]);

    const handleTrain = async () => {
        setTraining(true);
        try {
            const res = await trainModel({ n_samples: 10000, noise_level: 0.05, model_type: 'rf' });
            setTrainResult(res.data);
            // Refresh health + stats
            getHealth().then(r => setHealth(r.data)).catch(() => { });
            setStats(null); // triggers re-fetch via useEffect
        } catch (err) {
            console.error('Training failed:', err);
        }
        setTraining(false);
    };

    const driftColor = (status: string) => {
        if (status === 'stable') return '#00e676';
        if (status === 'warning') return '#ffab00';
        return '#ff1744';
    };

    return (
        <div className="space-y-5">
            <h1 className="text-xl font-bold text-white">📊 Monitoring & Model Management</h1>

            {/* ── System Health ── */}
            <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
                <KPICard label="Status"
                    value={health?.status ?? '—'}
                    color={health?.status === 'healthy' ? 'green' : 'red'} />
                <KPICard label="Version" value={health?.version ?? '—'} />
                <KPICard label="ML Model"
                    value={health?.model_loaded ? 'Loaded' : 'Not Loaded'}
                    color={health?.model_loaded ? 'green' : 'red'} />
                <KPICard label="Uncertainty"
                    value={health?.uncertainty_ready ? 'Ready' : 'Not Ready'}
                    color={health?.uncertainty_ready ? 'green' : 'amber'} />
                <KPICard label="MLflow"
                    value={health?.mlflow_connected ? 'Connected' : 'Offline'}
                    color={health?.mlflow_connected ? 'green' : 'amber'} />
            </div>

            {/* ── Training Section ── */}
            <div className="glass-card">
                <div className="flex items-center justify-between mb-4">
                    <div>
                        <h3 className="text-sm font-semibold text-gray-300 uppercase tracking-wider">Model Training</h3>
                        <p className="text-xs text-gray-500 mt-1">
                            Generate synthetic dataset and train the RF surrogate model.
                        </p>
                    </div>
                    <button
                        className="btn-primary"
                        onClick={handleTrain}
                        disabled={training}
                    >
                        {training ? '⏳ Training...' : '🚀 Train Model'}
                    </button>
                </div>

                {trainResult && (
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-4 pt-4"
                        style={{ borderTop: '1px solid rgba(59,139,255,0.1)' }}>
                        <KPICard label="Status" value={trainResult.status}
                            color={trainResult.status === 'success' ? 'green' : 'red'} />
                        <KPICard label="MAE" value={trainResult.metrics.mae?.toFixed(0) ?? '—'} unit="W" />
                        <KPICard label="RMSE" value={trainResult.metrics.rmse?.toFixed(0) ?? '—'} unit="W" />
                        <KPICard label="R² Score" value={trainResult.metrics.r2?.toFixed(4) ?? '—'}
                            color={trainResult.metrics.r2 > 0.95 ? 'green' : 'amber'} />
                    </div>
                )}
            </div>

            {/* ── MLflow Panel ── */}
            <div className="glass-card">
                <h3 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-3">
                    MLflow Experiment Tracking
                </h3>
                {health?.mlflow_connected ? (
                    <div className="text-xs text-gray-400 space-y-2">
                        <p>MLflow is connected. Access the tracking UI at:</p>
                        <a href="http://localhost:5000" target="_blank" rel="noreferrer"
                            className="text-brand-400 hover:underline font-mono">
                            http://localhost:5000
                        </a>
                        {trainResult?.mlflow_run_id && (
                            <p className="mt-2">
                                Last Run ID: <span className="font-mono text-gray-300">{trainResult.mlflow_run_id}</span>
                            </p>
                        )}
                    </div>
                ) : (
                    <div className="text-xs text-gray-500">
                        <p>MLflow is not connected. Start MLflow with Docker Compose to enable experiment tracking.</p>
                        <code className="block mt-2 p-2 bg-surface-800 rounded text-gray-400 font-mono">
                            docker compose up mlflow
                        </code>
                    </div>
                )}
            </div>

            {/* ── Drift Detection & Calibration Charts ── */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* Drift Detection */}
                <div className="glass-card">
                    <h3 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-3">
                        🔄 Model Drift Detection (PSI)
                    </h3>
                    {stats ? (
                        <div>
                            <div className="flex items-center gap-3 mb-3">
                                <span className="text-xs text-gray-500">Overall PSI:</span>
                                <span className="font-mono text-sm" style={{ color: driftColor(stats.drift_status) }}>
                                    {stats.overall_drift.toFixed(4)}
                                </span>
                                <span className="text-xs px-2 py-0.5 rounded-full font-semibold"
                                    style={{
                                        background: driftColor(stats.drift_status) + '20',
                                        color: driftColor(stats.drift_status),
                                    }}>
                                    {stats.drift_status.toUpperCase()}
                                </span>
                            </div>
                            <Plot
                                data={stats.drift_features.map((f) => ({
                                    x: [f.feature],
                                    y: [f.psi],
                                    type: 'bar' as const,
                                    name: f.feature,
                                    marker: {
                                        color: f.psi < 0.1 ? '#00e676' : f.psi < 0.25 ? '#ffab00' : '#ff1744',
                                    },
                                    hovertemplate: `<b>${f.feature}</b><br>PSI: ${f.psi.toFixed(4)}<extra></extra>`,
                                }))}
                                layout={{
                                    height: 220,
                                    margin: { l: 50, r: 20, t: 10, b: 40 },
                                    paper_bgcolor: 'transparent',
                                    plot_bgcolor: 'transparent',
                                    font: { color: '#94a3b8', size: 11 },
                                    xaxis: {
                                        color: '#64748b',
                                        gridcolor: 'rgba(71,85,105,0.3)',
                                    },
                                    yaxis: {
                                        title: 'PSI Score',
                                        color: '#64748b',
                                        gridcolor: 'rgba(71,85,105,0.3)',
                                    },
                                    showlegend: false,
                                    shapes: [
                                        {
                                            type: 'line',
                                            x0: -0.5,
                                            x1: 3.5,
                                            y0: 0.1,
                                            y1: 0.1,
                                            line: { color: '#ffab00', width: 1, dash: 'dash' },
                                        },
                                        {
                                            type: 'line',
                                            x0: -0.5,
                                            x1: 3.5,
                                            y0: 0.25,
                                            y1: 0.25,
                                            line: { color: '#ff1744', width: 1, dash: 'dash' },
                                        },
                                    ],
                                    annotations: [
                                        { x: 3.5, y: 0.1, text: 'Warning', showarrow: false, font: { color: '#ffab00', size: 9 }, xanchor: 'right' },
                                        { x: 3.5, y: 0.25, text: 'Drifted', showarrow: false, font: { color: '#ff1744', size: 9 }, xanchor: 'right' },
                                    ],
                                }}
                                config={{ displayModeBar: false, responsive: true }}
                                style={{ width: '100%' }}
                            />
                        </div>
                    ) : (
                        <div className="flex items-center justify-center h-40 text-gray-600 text-sm">
                            <div className="text-center">
                                {loadingStats ? (
                                    <p>⏳ Loading drift data...</p>
                                ) : (
                                    <>
                                        <p className="text-2xl mb-2">📈</p>
                                        <p>Train a model to see drift analysis</p>
                                    </>
                                )}
                            </div>
                        </div>
                    )}
                </div>

                {/* Calibration Plot */}
                <div className="glass-card">
                    <h3 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-3">
                        📉 Calibration Plot
                    </h3>
                    {stats ? (
                        <div>
                            <div className="flex items-center gap-3 mb-3">
                                <span className="text-xs text-gray-500">Calibration R²:</span>
                                <span className="font-mono text-sm"
                                    style={{ color: stats.r2_calibration > 0.95 ? '#00e676' : stats.r2_calibration > 0.8 ? '#ffab00' : '#ff1744' }}>
                                    {stats.r2_calibration.toFixed(4)}
                                </span>
                            </div>
                            <Plot
                                data={[
                                    // Scatter: predicted vs actual
                                    {
                                        x: stats.calibration_points_predicted,
                                        y: stats.calibration_points_actual,
                                        type: 'scatter' as const,
                                        mode: 'markers' as const,
                                        marker: {
                                            color: '#3b8bff',
                                            size: 4,
                                            opacity: 0.4,
                                        },
                                        name: 'Samples',
                                        hovertemplate: 'Predicted: %{x:.2f} MW<br>Actual: %{y:.2f} MW<extra></extra>',
                                    },
                                    // Decile bins: predicted mean vs actual mean
                                    {
                                        x: stats.calibration_bins.map(b => b.predicted_mean),
                                        y: stats.calibration_bins.map(b => b.actual_mean),
                                        type: 'scatter' as const,
                                        mode: 'markers+lines' as const,
                                        marker: {
                                            color: '#00e676',
                                            size: 8,
                                            symbol: 'diamond',
                                        },
                                        line: { color: '#00e676', width: 2 },
                                        name: 'Decile Means',
                                    },
                                    // Perfect calibration line
                                    {
                                        x: [
                                            Math.min(...stats.calibration_points_predicted, ...stats.calibration_points_actual),
                                            Math.max(...stats.calibration_points_predicted, ...stats.calibration_points_actual),
                                        ],
                                        y: [
                                            Math.min(...stats.calibration_points_predicted, ...stats.calibration_points_actual),
                                            Math.max(...stats.calibration_points_predicted, ...stats.calibration_points_actual),
                                        ],
                                        type: 'scatter' as const,
                                        mode: 'lines' as const,
                                        line: { color: '#ff1744', width: 1, dash: 'dash' },
                                        name: 'Perfect Calibration',
                                    },
                                ]}
                                layout={{
                                    height: 220,
                                    margin: { l: 55, r: 20, t: 10, b: 45 },
                                    paper_bgcolor: 'transparent',
                                    plot_bgcolor: 'transparent',
                                    font: { color: '#94a3b8', size: 11 },
                                    xaxis: {
                                        title: 'Predicted (MW)',
                                        color: '#64748b',
                                        gridcolor: 'rgba(71,85,105,0.3)',
                                    },
                                    yaxis: {
                                        title: 'Actual (MW)',
                                        color: '#64748b',
                                        gridcolor: 'rgba(71,85,105,0.3)',
                                    },
                                    legend: {
                                        x: 0.02,
                                        y: 0.98,
                                        font: { size: 9, color: '#94a3b8' },
                                        bgcolor: 'transparent',
                                    },
                                }}
                                config={{ displayModeBar: false, responsive: true }}
                                style={{ width: '100%' }}
                            />
                        </div>
                    ) : (
                        <div className="flex items-center justify-center h-40 text-gray-600 text-sm">
                            <div className="text-center">
                                {loadingStats ? (
                                    <p>⏳ Loading calibration data...</p>
                                ) : (
                                    <>
                                        <p className="text-2xl mb-2">🎯</p>
                                        <p>Train a model to see calibration plot</p>
                                    </>
                                )}
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
