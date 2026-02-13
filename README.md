# RotorTwin AI — Industrial Wind Turbine Digital Twin Platform

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![Next.js 14](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com)
[![MLflow](https://img.shields.io/badge/MLflow-2.9+-blue.svg)](https://mlflow.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A production-grade, full-stack AI platform for wind turbine rotor performance analysis.
Combines physics-based **Blade Element Momentum (BEM)** theory with **ML surrogate models**,
**uncertainty quantification**, and **global optimization** — all in a containerized,
industrial-quality architecture.

---

## � Live Demo

| Service | URL |
|---------|-----|
| **Frontend** | [https://rotor-twin-ai.vercel.app](https://rotor-twin-ai.vercel.app) |
| **Backend API** | [https://rotortwin-ai.onrender.com](https://rotortwin-ai.onrender.com) |
| **API Docs** | [https://rotortwin-ai.onrender.com/docs](https://rotortwin-ai.onrender.com/docs) |

## �🏗️ System Architecture

```mermaid
graph LR
    subgraph Frontend ["Next.js Frontend :3000"]
        D["Dashboard"]
        M["Monitoring"]
        O["Optimization"]
    end

    subgraph Backend ["FastAPI Backend :8000"]
        direction TB
        H["/health"]
        P["/predict"]
        T["/train"]
        DG["/diagnostics"]
        MS["/model-stats"]
        OP["/optimize"]
    end

    subgraph Services ["Core Services"]
        PM["Physics Model - BEM"]
        ML["ML Surrogate - RF"]
        UE["Uncertainty Estimator"]
        OPT["Optimizer - DE + L-BFGS-B"]
    end

    D --> P & DG & H
    M --> H & T & MS
    O --> OP

    P --> PM & ML
    T --> ML & UE
    DG --> PM & UE
    MS --> ML & PM
    OP --> OPT --> PM
```

### Data Flow

| Frontend Page | API Calls | Services Used |
|---------------|-----------|---------------|
| **Dashboard** | `/predict`, `/diagnostics`, `/health` | Physics (BEM), ML Surrogate, Uncertainty Estimator |
| **Monitoring** | `/health`, `/train`, `/model-stats` | ML Surrogate, Uncertainty Estimator, Physics (BEM) |
| **Optimization** | `/optimize` | Optimizer (Differential Evolution → L-BFGS-B), Physics (BEM) |

---

## ✨ Key Features

### 🌊 Physics Engine (BEM Theory)
- Empirical power coefficient model: `Cp = f(λ, β)` with Betz limit clamping
- Swept area, tip-speed ratio, pitch angle parametrization
- Instantaneous power: `P = ½ρAV³Cp`

### 🧠 ML Surrogate Model
- **RandomForest** (100 trees) or **GradientBoosting** regressor
- Trained on synthetic physics data (configurable samples + noise)
- Typical R² > 0.94 | Inference < 10ms vs physics computation

### 📊 Uncertainty Quantification
- Bootstrap ensemble (5 models × 50 trees) for prediction intervals
- 95% confidence intervals on all ML predictions
- Population Stability Index (PSI) drift detection per feature

### ⚡ Global Optimizer
- **Stage 1:** Differential Evolution (global search, 15× population, 50 generations)
- **Stage 2:** L-BFGS-B (local gradient-based polish)
- Finds true optimum across wide parameter space (Pitch: -5° to 20°, TSR: 2 to 15)

### 🖥️ Interactive Dashboard
- Real-time KPI strip (power, error %, 95% CI, model health)
- Slider controls with live prediction updates
- Plotly power curve (Physics vs ML with CI shading)
- Live simulation mode (automatic wind variation)

### 📈 Model Monitoring
- PSI drift detection bar chart with warning/drifted thresholds
- Calibration scatter (predicted vs actual) with decile means
- One-click model retraining with metrics display
- Optional MLflow experiment tracking integration

---

## 📁 Project Structure

```
rotor-twin-ai/
├── backend/                    # FastAPI service
│   ├── app/
│   │   ├── main.py             # App entry point + lifespan
│   │   ├── config.py           # Pydantic Settings (env-driven)
│   │   ├── core/
│   │   │   ├── logging.py      # Structured logging
│   │   │   └── exceptions.py   # Custom error handlers
│   │   ├── services/
│   │   │   ├── physics_model.py    # BEM theory engine
│   │   │   ├── ml_model.py         # RF / GB surrogate
│   │   │   ├── uncertainty.py      # Bootstrap ensemble UQ
│   │   │   └── optimizer.py        # DE + L-BFGS-B optimizer
│   │   ├── routes/
│   │   │   ├── predict.py      # POST /predict
│   │   │   ├── optimize.py     # POST /optimize
│   │   │   ├── diagnostics.py  # POST /diagnostics
│   │   │   ├── train.py        # POST /train
│   │   │   ├── health.py       # GET  /health
│   │   │   └── model_stats.py  # GET  /model-stats
│   │   └── schemas/
│   │       ├── request.py      # Pydantic v2 request models
│   │       └── response.py     # Pydantic v2 response models
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # Next.js 14 (App Router)
│   ├── app/
│   │   ├── page.tsx            # Dashboard
│   │   ├── monitoring/page.tsx # Monitoring + Training
│   │   ├── optimization/page.tsx # Optimizer UI
│   │   └── layout.tsx          # Root layout + navigation
│   ├── components/
│   │   ├── KPICard.tsx         # Metric card component
│   │   ├── ControlPanel.tsx    # Slider controls
│   │   ├── PowerChart.tsx      # Plotly power curve
│   │   └── GaugeChart.tsx      # Plotly gauge meter
│   ├── lib/
│   │   └── api.ts              # Typed Axios API layer
│   └── Dockerfile
├── docker-compose.yml          # 3-service orchestration
└── README.md
```

---

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

```bash
git clone <repo-url>
cd rotor-twin-ai
docker compose up --build
```

| Service   | URL                          |
|-----------|------------------------------|
| Frontend  | http://localhost:3000         |
| Backend   | http://localhost:8000         |
| API Docs  | http://localhost:8000/docs    |
| ReDoc     | http://localhost:8000/redoc   |
| MLflow    | http://localhost:5000         |

### Option 2: Local Development

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

---

## 📡 API Reference

### Endpoints

| Method | Endpoint        | Description                          | Latency |
|--------|-----------------|--------------------------------------|---------|
| `GET`  | `/health`       | System health + model status         | ~50ms   |
| `POST` | `/predict`      | Physics or ML power prediction       | ~100ms  |
| `POST` | `/train`        | Train ML + Uncertainty models        | ~20s    |
| `POST` | `/diagnostics`  | Uncertainty analysis + power curve   | ~2s     |
| `GET`  | `/model-stats`  | Drift detection (PSI) + calibration  | ~3s     |
| `POST` | `/optimize`     | Global optimization (DE + L-BFGS-B) | ~5s     |
| `GET`  | `/docs`         | Swagger UI (interactive docs)        | instant |
| `GET`  | `/redoc`        | ReDoc (readable docs)                | instant |

### Example: Predict Power

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"wind_speed": 12, "pitch": 2, "radius": 50, "tsr": 7, "mode": "physics"}'
```

**Response:**
```json
{
  "power_watts": 2868864.24,
  "power_mw": 2.87,
  "cp": 0.3656,
  "swept_area_m2": 7853.98,
  "mode": "physics",
  "wind_speed": 12.0,
  "pitch": 2.0,
  "radius": 50.0,
  "tsr": 7.0,
  "timestamp": "2026-02-12T20:21:35Z"
}
```

### Example: Train Model

```bash
curl -X POST http://localhost:8000/train \
  -H "Content-Type: application/json" \
  -d '{"n_samples": 10000, "noise_level": 0.05, "model_type": "rf"}'
```

**Response:**
```json
{
  "status": "success",
  "model_type": "rf",
  "n_samples": 10000,
  "metrics": {
    "mae": 105072.0,
    "rmse": 224037.0,
    "r2": 0.9454
  },
  "timestamp": "2026-02-12T20:21:53Z"
}
```

### Example: Optimize Rotor

```bash
curl -X POST http://localhost:8000/optimize \
  -H "Content-Type: application/json" \
  -d '{"wind_speed": 12, "radius": 50}'
```

**Response:**
```json
{
  "optimal_pitch": -3.64,
  "optimal_tsr": 7.84,
  "max_power_mw": 3.73,
  "current_power_mw": 2.87,
  "improvement_percent": 30.74,
  "success": true,
  "n_iterations": 7,
  "n_function_evals": 243,
  "convergence_trace": ["... 37 points ..."]
}
```

---

## 🎨 Frontend Pages

### 1. Dashboard (`/`)
| Feature | Description |
|---------|-------------|
| **KPI Strip** | Wind Speed, Physics Power, ML Power, Error %, 95% CI, Model Health |
| **Control Panel** | Interactive sliders for wind speed, pitch, radius, TSR |
| **Power Curve** | Plotly chart — Physics (dashed cyan) vs ML (solid blue) with CI shading |
| **Live Simulation** | Toggle auto wind variation every 500ms |

### 2. Monitoring (`/monitoring`)
| Feature | Description |
|---------|-------------|
| **System Health** | 5 status cards — Status, Version, ML Model, Uncertainty, MLflow |
| **Model Training** | One-click training with MAE, RMSE, R² metrics display |
| **Drift Detection** | PSI bar chart per feature with warning/drifted threshold lines |
| **Calibration Plot** | Predicted vs actual scatter with decile means and R² score |

### 3. Optimization (`/optimization`)
| Feature | Description |
|---------|-------------|
| **Input Controls** | Wind speed + rotor radius sliders |
| **Results KPIs** | Current Power, Optimal Power, Improvement %, Converged status |
| **Gauge Charts** | Optimal Pitch (-5° to 20°) and TSR (2 to 15) gauges |
| **Convergence Trace** | Plotly line chart — Power (MW) vs Evaluation # |

---

## 🔧 Tech Stack

| Layer          | Technology                                             |
|----------------|--------------------------------------------------------|
| **Backend**    | FastAPI · Pydantic v2 · Uvicorn                       |
| **ML/Physics** | scikit-learn · SciPy · NumPy · Pandas                 |
| **Frontend**   | Next.js 14 · TypeScript · TailwindCSS · Plotly.js     |
| **ML Tracking**| MLflow (optional — platform works without it)          |
| **Infra**      | Docker · Docker Compose · Multi-stage builds           |

---

## ⚙️ Configuration

All settings are configurable via environment variables or `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `HOST` | `0.0.0.0` | Backend bind address |
| `PORT` | `8000` | Backend port |
| `DEBUG` | `false` | Enable debug mode |
| `MLFLOW_TRACKING_URI` | `http://localhost:5000` | MLflow server URL |
| `MLFLOW_EXPERIMENT_NAME` | `rotor-twin-training` | MLflow experiment name |
| `DEFAULT_N_ESTIMATORS` | `100` | RF trees per model |
| `DEFAULT_N_SAMPLES` | `10000` | Training dataset size |
| `DEFAULT_NOISE_LEVEL` | `0.05` | Gaussian noise level |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Backend URL for frontend |

---

## 🧪 Physics Model Details

The power coefficient uses the empirical BEM approximation:

```
Cp = c₁(c₂/λᵢ − c₃β − c₄) · exp(−c₅/λᵢ) + c₆λ

where:
  1/λᵢ = 1/(λ + 0.08β) − 0.035/(β³ + 1)
  
  c₁=0.5176, c₂=116, c₃=0.4, c₄=5, c₅=21, c₆=0.0068
  λ = tip-speed ratio, β = pitch angle (degrees)
```

Power output: **P = ½ρAV³Cp** (clamped to Betz limit: Cp ≤ 0.59)

---

## 📈 Scalability Roadmap

- [ ] **WebSocket streaming** for real-time sensor data ingestion
- [ ] **PostgreSQL** migration for multi-user audit trails
- [ ] **JWT Authentication** with role-based access control
- [ ] **Kubernetes** deployment with Helm charts
- [ ] **Cloud ML** integration (SageMaker / Vertex AI)
- [ ] **OpenFAST** high-fidelity aeroelastic simulation coupling
- [ ] **SCADA integration** for real turbine telemetry
- [ ] **Multi-turbine** fleet optimization dashboard

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📜 License

MIT — see [LICENSE](LICENSE) for details.
