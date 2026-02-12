'use client';

interface ControlPanelProps {
    windSpeed: number;
    pitch: number;
    radius: number;
    tsr: number;
    simulating: boolean;
    onWindSpeedChange: (v: number) => void;
    onPitchChange: (v: number) => void;
    onRadiusChange: (v: number) => void;
    onTsrChange: (v: number) => void;
    onSimToggle: () => void;
    onOptimize: () => void;
    optimizing: boolean;
}

interface SliderProps {
    label: string;
    value: number;
    min: number;
    max: number;
    step: number;
    unit: string;
    onChange: (v: number) => void;
    disabled?: boolean;
}

function Slider({ label, value, min, max, step, unit, onChange, disabled }: SliderProps) {
    return (
        <div className="mb-4">
            <div className="flex justify-between mb-1">
                <span className="text-xs text-gray-400 uppercase tracking-wider">{label}</span>
                <span className="text-xs font-mono text-brand-400">{value.toFixed(1)} {unit}</span>
            </div>
            <input
                type="range"
                min={min}
                max={max}
                step={step}
                value={value}
                onChange={(e) => onChange(parseFloat(e.target.value))}
                disabled={disabled}
                className="w-full"
            />
        </div>
    );
}

export default function ControlPanel(props: ControlPanelProps) {
    return (
        <div className="glass-card">
            <h3 className="text-sm font-semibold text-gray-300 mb-4 uppercase tracking-wider">
                Control Panel
            </h3>

            <Slider label="Wind Speed" value={props.windSpeed} min={3} max={25} step={0.5} unit="m/s"
                onChange={props.onWindSpeedChange} disabled={props.simulating} />
            <Slider label="Pitch Angle" value={props.pitch} min={-2} max={15} step={0.5} unit="°"
                onChange={props.onPitchChange} disabled={props.simulating} />
            <Slider label="Rotor Radius" value={props.radius} min={30} max={80} step={1} unit="m"
                onChange={props.onRadiusChange} disabled={props.simulating} />
            <Slider label="Tip Speed Ratio" value={props.tsr} min={4} max={10} step={0.1} unit=""
                onChange={props.onTsrChange} disabled={props.simulating} />

            <div className="flex gap-2 mt-5">
                <button
                    className={`flex-1 py-2 rounded-lg text-sm font-semibold transition-all ${props.simulating
                            ? 'bg-red-500/20 text-red-400 border border-red-500/30 hover:bg-red-500/30'
                            : 'bg-accent-green/10 text-accent-green border border-accent-green/30 hover:bg-accent-green/20'
                        }`}
                    onClick={props.onSimToggle}
                >
                    {props.simulating ? '■ Stop Sim' : '▶ Live Sim'}
                </button>
                <button
                    className="btn-primary flex-1"
                    onClick={props.onOptimize}
                    disabled={props.optimizing}
                >
                    {props.optimizing ? '⏳ ...' : '⚡ Optimize'}
                </button>
            </div>
        </div>
    );
}
