'use client';

interface KPICardProps {
    label: string;
    value: string | number;
    unit?: string;
    trend?: 'up' | 'down' | 'neutral';
    color?: 'green' | 'red' | 'cyan' | 'amber' | 'default';
}

const colorMap = {
    green: '#00e676',
    red: '#ff5252',
    cyan: '#18ffff',
    amber: '#ffab40',
    default: '#e0e6f0',
};

export default function KPICard({ label, value, unit, trend, color = 'default' }: KPICardProps) {
    const trendArrow = trend === 'up' ? '▲' : trend === 'down' ? '▼' : '';
    const trendColor = trend === 'up' ? '#00e676' : trend === 'down' ? '#ff5252' : '#8892a6';

    return (
        <div className="glass-card flex flex-col justify-between min-w-[160px]">
            <p className="kpi-label">{label}</p>
            <div className="flex items-baseline gap-2">
                <span className="kpi-value" style={{ color: colorMap[color] }}>
                    {typeof value === 'number' ? value.toFixed(3) : value}
                </span>
                {unit && <span className="text-xs text-gray-500 font-mono">{unit}</span>}
                {trendArrow && (
                    <span className="text-xs font-bold" style={{ color: trendColor }}>
                        {trendArrow}
                    </span>
                )}
            </div>
        </div>
    );
}
