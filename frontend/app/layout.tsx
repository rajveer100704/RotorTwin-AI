import type { Metadata } from 'next';
import Link from 'next/link';
import './globals.css';

export const metadata: Metadata = {
    title: 'RotorTwin AI — Digital Twin Platform',
    description: 'Industrial wind turbine digital twin with physics-based and ML surrogate predictions.',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
    return (
        <html lang="en" className="dark">
            <body>
                {/* ── Top Navigation ── */}
                <header className="sticky top-0 z-50 flex items-center justify-between px-6 py-3"
                    style={{ background: 'rgba(10, 14, 23, 0.85)', backdropFilter: 'blur(12px)', borderBottom: '1px solid rgba(59,139,255,0.1)' }}>
                    <div className="flex items-center gap-3">
                        <span className="text-xl font-bold text-white tracking-tight">
                            ⚡ RotorTwin <span className="text-brand-400">AI</span>
                        </span>
                        <span className="text-xs px-2 py-0.5 rounded-full bg-brand-500/20 text-brand-400 font-mono">v1.0</span>
                    </div>
                    <nav className="flex gap-1">
                        <Link href="/" className="nav-link">Dashboard</Link>
                        <Link href="/optimization" className="nav-link">Optimization</Link>
                        <Link href="/monitoring" className="nav-link">Monitoring</Link>
                    </nav>
                </header>
                <main className="px-6 py-5">{children}</main>
            </body>
        </html>
    );
}
