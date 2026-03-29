import { useState, useRef } from 'react';
import { motion } from 'framer-motion';
import { Mic, Send } from 'lucide-react';
import { useNovaStore } from '@store/novaStore';

/**
 * ChatBar — Bottom input bar with mic button, send button, and state indicator.
 */
export default function ChatBar() {
    const [input, setInput] = useState('');
    const inputRef = useRef(null);
    const novaState = useNovaStore((s) => s.novaState);
    const setListening = useNovaStore((s) => s.setListening);
    const isListening = useNovaStore((s) => s.isListening);
    const sendCommand = useNovaStore((s) => s.sendCommand);

    const handleSubmit = (e) => {
        e.preventDefault();
        if (!input.trim()) return;
        sendCommand(input.trim());
        setInput('');
    };

    const toggleMic = () => {
        setListening(!isListening);
    };

    const stateLabels = {
        idle: 'Ready',
        listening: 'Listening',
        thinking: 'Processing',
        speaking: 'Speaking',
    };

    const placeholders = {
        idle: 'Ask NOVA anything or say "Hey Nova"...',
        listening: 'Listening… speak now',
        thinking: 'Processing your command…',
        speaking: 'NOVA is responding…',
    };

    return (
        <div className="nova-chatbar">
            <form className="chatbar" onSubmit={handleSubmit} id="chatbar">
                {/* Mic Button */}
                <motion.button
                    type="button"
                    className={`chatbar__mic ${isListening ? 'chatbar__mic--active' : ''}`}
                    onClick={toggleMic}
                    id="btn-mic"
                    aria-label="Toggle voice input"
                    whileTap={{ scale: 0.9 }}
                >
                    <Mic size={18} />
                </motion.button>

                {/* Text Input */}
                <input
                    ref={inputRef}
                    type="text"
                    className="chatbar__input"
                    id="command-field"
                    placeholder={placeholders[novaState]}
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    autoComplete="off"
                    disabled={novaState === 'thinking' || novaState === 'speaking'}
                />

                {/* Status Indicator */}
                <div className={`chatbar__status chatbar__status--${novaState}`}>
                    <span className="chatbar__status-dot" />
                    <span>{stateLabels[novaState]}</span>
                </div>

                {/* Send Button */}
                <motion.button
                    type="submit"
                    className="chatbar__send"
                    id="btn-send"
                    aria-label="Send command"
                    disabled={!input.trim() || novaState === 'thinking'}
                    whileTap={{ scale: 0.9 }}
                    whileHover={{ scale: 1.05 }}
                >
                    <Send size={16} />
                </motion.button>
            </form>
        </div>
    );
}
