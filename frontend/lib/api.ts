/**
 * Axios API abstraction layer.
 *
 * Centralizes all backend calls. The base URL is configured
 * via environment variable for Docker portability.
 */
import axios from 'axios';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
    baseURL: API_BASE,
    timeout: 120000,
    headers: { 'Content-Type': 'application/json' },
});

// ── Types ──

export interface PredictParams {
    wind_speed: number;
    pitch: number;
    radius: number;
    tsr: number;
    mode: 'physics' | 'ml';
}

export interface PredictResponse {
    power_watts: number;
    power_mw: number;
    cp: number;
    swept_area_m2: number;
    mode: string;
    wind_speed: number;
    pitch: number;
    radius: number;
    tsr: number;
    timestamp: string;
}

export interface OptimizeParams {
    wind_speed: number;
    radius: number;
}

export interface ConvergencePoint {
    pitch: number;
    tsr: number;
    power: number;
}

export interface OptimizeResponse {
    optimal_pitch: number;
    optimal_tsr: number;
    max_power_watts: number;
    max_power_mw: number;
    current_power_watts: number;
    current_power_mw: number;
    improvement_watts: number;
    improvement_mw: number;
    improvement_percent: number;
    success: boolean;
    message: string;
    n_iterations: number;
    n_function_evals: number;
    convergence_trace: ConvergencePoint[];
    wind_speed: number;
    radius: number;
    timestamp: string;
}

export interface PowerCurvePoint {
    wind_speed: number;
    physics_power_mw: number;
    ml_mean_mw: number | null;
    ci_lower_mw: number | null;
    ci_upper_mw: number | null;
}

export interface DiagnosticsParams {
    wind_speed: number;
    pitch: number;
    radius: number;
    tsr: number;
    include_power_curve: boolean;
}

export interface DiagnosticsResponse {
    physics_power_watts: number;
    physics_power_mw: number;
    ml_mean_watts: number | null;
    ml_mean_mw: number | null;
    ml_std_watts: number | null;
    ci_lower_watts: number | null;
    ci_upper_watts: number | null;
    ci_lower_mw: number | null;
    ci_upper_mw: number | null;
    error_percent: number | null;
    confidence_level: number;
    power_curve: PowerCurvePoint[] | null;
    timestamp: string;
}

export interface HealthResponse {
    status: string;
    version: string;
    model_loaded: boolean;
    uncertainty_ready: boolean;
    mlflow_connected: boolean;
    timestamp: string;
}

export interface TrainResponse {
    status: string;
    model_type: string;
    n_samples: number;
    metrics: Record<string, number>;
    mlflow_run_id: string | null;
    timestamp: string;
}

// ── API calls ──

export const predictPower = (params: PredictParams) =>
    api.post<PredictResponse>('/predict', params);

export const optimizeRotor = (params: OptimizeParams) =>
    api.post<OptimizeResponse>('/optimize', params);

export const getDiagnostics = (params: DiagnosticsParams) =>
    api.post<DiagnosticsResponse>('/diagnostics', params);

export const getHealth = () =>
    api.get<HealthResponse>('/health');

export const trainModel = (params?: { n_samples?: number; noise_level?: number; model_type?: string }) =>
    api.post<TrainResponse>('/train', params || {});

// ── Model Stats (Drift + Calibration) ──

export interface DriftFeature {
    feature: string;
    psi: number;
    bins: number[];
    reference_density: number[];
    current_density: number[];
}

export interface CalibrationBin {
    predicted_mean: number;
    actual_mean: number;
    count: number;
}

export interface ModelStatsResponse {
    drift_features: DriftFeature[];
    overall_drift: number;
    drift_status: string;
    calibration_bins: CalibrationBin[];
    calibration_points_predicted: number[];
    calibration_points_actual: number[];
    r2_calibration: number;
    timestamp: string;
}

export const getModelStats = () =>
    api.get<ModelStatsResponse>('/model-stats');

export default api;
