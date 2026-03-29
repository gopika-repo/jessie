import { useState, useEffect } from 'react';
import { Settings, Cpu, HardDrive, Minus, Square, X } from 'lucide-react';
import { useNovaStore } from '@store/novaStore';

/**
 * TopBar — System stats, clock, NOVA branding, and window controls.
 */
export default function TopBar() {
    const systemStats = useNovaStore((s) => s.systemStats);
    const [time, setTime] = useState(new Date());

    useEffect(() => {
        const interval = setInterval(() => setTime(new Date()), 1000);
        return () => clearInterval(interval);
    }, []);

    const formatTime = (d) => {
        const h = d.getHours().toString().padStart(2, '0');
        const m = d.getMinutes().toString().padStart(2, '0');
        const s = d.getSeconds().toString().padStart(2, '0');
        return `${h}:${m}:${s}`;
    };

    const formatDate = (d) => {
        return d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
    };

    return (
        <header className="nova-topbar" id="nova-topbar">
            <div className="topbar__left">
                <span className="topbar__logo">NOVA</span>
                <span className="topbar__divider" />
                <div className="topbar__stat">
                    <Cpu size={12} />
                    <span>CPU</span>
                    <span className="topbar__stat-value">{systemStats.cpu}%</span>
                </div>
                <div className="topbar__stat">
                    <HardDrive size={12} />
                    <span>RAM</span>
                    <span className="topbar__stat-value">{systemStats.ram}%</span>
                </div>
            </div>

            <div className="topbar__center">
                <span className="topbar__time">{formatTime(time)}</span>
                <span className="topbar__stat" style={{ marginLeft: 8 }}>{formatDate(time)}</span>
            </div>

            <div className="topbar__right">
                <button
                    className="topbar__icon-btn"
                    id="btn-settings"
                    aria-label="Settings"
                >
                    <Settings size={16} />
                </button>
                <span className="topbar__divider" />
                <div className="topbar__controls">
                    <button
                        className="topbar__btn"
                        id="btn-minimize"
                        onClick={() => window.novaAPI?.minimizeWindow()}
                        aria-label="Minimize"
                    >
                        <Minus size={14} />
                    </button>
                    <button
                        className="topbar__btn"
                        id="btn-maximize"
                        onClick={() => window.novaAPI?.maximizeWindow()}
                        aria-label="Maximize"
                    >
                        <Square size={12} />
                    </button>
                    <button
                        className="topbar__btn topbar__btn--close"
                        id="btn-close"
                        onClick={() => window.novaAPI?.closeWindow()}
                        aria-label="Close"
                    >
                        <X size={14} />
                    </button>
                </div>
            </div>
        </header>
    );
}
