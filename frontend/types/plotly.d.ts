declare module 'react-plotly.js' {
    import { Component } from 'react';
    import Plotly from 'plotly.js';

    interface PlotParams {
        data: Plotly.Data[];
        layout?: Partial<Plotly.Layout>;
        config?: Partial<Plotly.Config>;
        style?: React.CSSProperties;
        className?: string;
        useResizeHandler?: boolean;
        onInitialized?: (figure: Plotly.Figure, graphDiv: HTMLElement) => void;
        onUpdate?: (figure: Plotly.Figure, graphDiv: HTMLElement) => void;
        onPurge?: (figure: Plotly.Figure, graphDiv: HTMLElement) => void;
        onError?: (err: Error) => void;
    }

    class Plot extends Component<PlotParams> { }
    export default Plot;
}

declare namespace Plotly {
    interface Data {
        x?: (number | string)[];
        y?: (number | string)[];
        z?: (number | string)[] | (number | string)[][];
        type?: string;
        mode?: string;
        name?: string;
        text?: string | string[];
        hoverinfo?: string;
        hovertemplate?: string;
        showlegend?: boolean;
        fill?: string;
        fillcolor?: string;
        line?: {
            color?: string;
            width?: number;
            dash?: string;
        };
        marker?: {
            size?: number | number[];
            color?: string | string[] | number[];
            symbol?: string;
            line?: {
                width?: number;
                color?: string;
            };
        };
        [key: string]: any;
    }

    interface Layout {
        title?: string | { text?: string; font?: any };
        paper_bgcolor?: string;
        plot_bgcolor?: string;
        font?: { family?: string; color?: string; size?: number };
        margin?: { l?: number; r?: number; t?: number; b?: number };
        height?: number;
        width?: number;
        xaxis?: any;
        yaxis?: any;
        legend?: any;
        hovermode?: string;
        [key: string]: any;
    }

    interface Config {
        responsive?: boolean;
        displayModeBar?: boolean;
        displaylogo?: boolean;
        [key: string]: any;
    }

    interface Figure {
        data: Data[];
        layout: Partial<Layout>;
    }
}
