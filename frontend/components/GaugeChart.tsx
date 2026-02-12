'use client';

import dynamic from 'next/dynamic';

const Plot = dynamic(() => import('react-plotly.js'), { ssr: false });

interface GaugeChartProps {
    label: string;
    value: number;
    min: number;
    max: number;
    unit: string;
    thresholds?: { good: number; warning: number };
}

export default function GaugeChart({ label, value, min, max, unit, thresholds }: GaugeChartProps) {
    const steps = thresholds
        ? [
            { range: [min, thresholds.good], color: 'rgba(0, 230, 118, 0.15)' },
            { range: [thresholds.good, thresholds.warning], color: 'rgba(255, 171, 64, 0.15)' },
            { range: [thresholds.warning, max], color: 'rgba(255, 82, 82, 0.15)' },
        ]
        : [{ range: [min, max], color: 'rgba(59, 139, 255, 0.1)' }];

    return (
        <div className="glass-card">
            <Plot
                data={[
                    {
                        type: 'indicator',
                        mode: 'gauge+number',
                        value,
                        number: {
                            suffix: ` ${unit}`,
                            font: { family: 'JetBrains Mono', size: 24, color: '#e0e6f0' },
                        },
                        title: {
                            text: label,
                            font: { family: 'Inter', size: 12, color: '#8892a6' },
                        },
                        gauge: {
                            axis: {
                                range: [min, max],
                                tickcolor: '#8892a6',
                                tickfont: { color: '#8892a6', size: 9 },
                            },
                            bar: { color: '#3b8bff', thickness: 0.6 },
                            bgcolor: 'transparent',
                            bordercolor: 'rgba(59,139,255,0.15)',
                            steps,
                        },
                    } as Plotly.Data,
                ]}
                layout={{
                    paper_bgcolor: 'transparent',
                    plot_bgcolor: 'transparent',
                    height: 200,
                    margin: { l: 20, r: 20, t: 40, b: 10 },
                    font: { color: '#8892a6' },
                }}
                config={{ responsive: true, displayModeBar: false }}
                style={{ width: '100%' }}
            />
        </div>
    );
}
