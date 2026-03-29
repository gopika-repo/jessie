import './AmbientSuggestions.css';

/**
 * AmbientSuggestions — Proactive suggestion cards based on context.
 */
export default function AmbientSuggestions() {
    // TODO: Feed suggestions from the ambient_service via WebSocket
    const suggestions = [
        { id: 1, text: 'You have 3 unread emails', icon: '📧' },
        { id: 2, text: 'standup meeting in 15 min', icon: '📅' },
    ];

    return (
        <div className="nova-panel ambient" id="ambient-panel">
            <h3 className="ambient__title">Suggestions</h3>
            <div className="ambient__list">
                {suggestions.map((s) => (
                    <button key={s.id} className="ambient__card">
                        <span className="ambient__icon">{s.icon}</span>
                        <span className="ambient__text">{s.text}</span>
                    </button>
                ))}
            </div>
        </div>
    );
}
