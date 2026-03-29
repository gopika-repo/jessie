import { useState } from 'react';
import './CommandInput.css';

/**
 * CommandInput — Text + voice input bar at the bottom of the app.
 */
export default function CommandInput({ isListening, onToggleListening }) {
    const [input, setInput] = useState('');

    const handleSubmit = (e) => {
        e.preventDefault();
        if (!input.trim()) return;
        // TODO: Send command to backend via store action
        console.log('Command:', input);
        setInput('');
    };

    return (
        <form className="command-input nova-panel" id="command-input" onSubmit={handleSubmit}>
            <button
                type="button"
                className={`command-input__mic ${isListening ? 'command-input__mic--active' : ''}`}
                onClick={onToggleListening}
                id="btn-mic"
                aria-label="Toggle voice input"
            >
                🎙️
            </button>
            <input
                type="text"
                className="command-input__field"
                id="command-field"
                placeholder={isListening ? 'Listening… speak now' : 'Type a command or say "Hey Nova"'}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                autoComplete="off"
            />
            <button type="submit" className="command-input__send" id="btn-send" aria-label="Send command">
                ➤
            </button>
        </form>
    );
}
