import './StatusBar.css';

/**
 * StatusBar — Shows system status indicators (LLM, STT, TTS, MCP servers).
 */
export default function StatusBar() {
    // TODO: Connect to real-time status from backend WebSocket
    const services = [
        { name: 'LLM', status: 'online' },
        { name: 'STT', status: 'online' },
        { name: 'TTS', status: 'online' },
        { name: 'MCP', status: 'online' },
        { name: 'Memory', status: 'online' },
    ];

    return (
        <div className="nova-panel status-bar" id="status-bar">
            <h3 className="status-bar__title">System</h3>
            <div className="status-bar__grid">
                {services.map((svc) => (
                    <div key={svc.name} className="status-bar__item">
                        <span className={`status-bar__dot status-bar__dot--${svc.status}`} />
                        <span className="status-bar__label">{svc.name}</span>
                    </div>
                ))}
            </div>
        </div>
    );
}
