import { useState, useEffect, useCallback, useMemo } from 'react';
import { novaSocket } from './novaWebSocket';
import { novaApi } from './novaApi';

/**
 * useNova Hook
 * 
 * Provides centralized state and actions for the NOVA assistant.
 * Handles WebSocket events (transcripts, thinking, tool calls, results)
 * and manages UI-level state like isListening, isSpeaking, and isThinking.
 */
export function useNova() {
    const [status, setStatus] = useState('idle'); // idle, listening, thinking, speaking
    const [messages, setMessages] = useState([]);
    const [taskFeed, setTaskFeed] = useState([]);
    const [memoryFeed, setMemoryFeed] = useState([]);
    const [isMicMuted, setIsMicMuted] = useState(true);

    // Derived boolean status flags for UI components like NovaOrb
    const isListening = status === 'listening';
    const isSpeaking = status === 'speaking';
    const isThinking = status === 'thinking';
    const isIdle = status === 'idle';

    useEffect(() => {
        // Initial Fetch for Memory on Startup
        novaApi.fetchRecentMemory().then(data => {
            if (data?.results) setMemoryFeed(data.results);
        });

        const handleStatus = (e) => {
            if (e.connected) {
                // If we connect, we should sync our local mic state with the backend
                // but for now we just map connected -> idle
                if (status === 'offline') setStatus('idle');
            } else {
                setStatus('offline');
            }
        };

        const handleEvent = (event) => {
            switch (event.type) {
                case 'wake_detected':
                    setStatus('listening');
                    break;
                case 'recording_start':
                    setStatus('listening');
                    break;
                case 'thinking':
                    setStatus('thinking');
                    break;
                case 'speaking':
                    setStatus('speaking');
                    // Add the final response to messages if not already there
                    setMessages(prev => {
                        const newMsgs = [...prev];
                        if (newMsgs.length > 0 && newMsgs[newMsgs.length - 1].role === 'nova' && !newMsgs[newMsgs.length-1].isFinal) {
                            newMsgs[newMsgs.length - 1].text = event.text;
                        } else {
                            newMsgs.push({ role: 'nova', text: event.text, isFinal: false });
                        }
                        return newMsgs;
                    });
                    break;
                case 'idle':
                    setStatus('idle');
                    // Cleanup any non-final messages
                    setMessages(prev => prev.map(m => ({ ...m, isFinal: true })));
                    break;
                case 'transcript':
                    setStatus('listening');
                    setMessages(prev => {
                       const newMsgs = [...prev];
                       if (newMsgs.length > 0 && newMsgs[newMsgs.length - 1].role === 'user' && !newMsgs[newMsgs.length-1].isFinal) {
                           newMsgs[newMsgs.length - 1].text = event.text;
                           newMsgs[newMsgs.length - 1].isFinal = event.isFinal;
                       } else {
                           newMsgs.push({ role: 'user', text: event.text, isFinal: event.isFinal });
                       }
                       return newMsgs;
                    });
                    break;
                case 'tool_call':
                    setStatus('thinking');
                    setTaskFeed(prev => [...prev.slice(-14), { 
                        type: 'tool', 
                        text: `Calling ${event.tool_name}...`, 
                        timestamp: new Date().toLocaleTimeString() 
                    }]);
                    break;
                case 'tool_result':
                    setTaskFeed(prev => [...prev.slice(-14), { 
                        type: 'result', 
                        text: `Result obtained from ${event.tool_name}`, 
                        timestamp: new Date().toLocaleTimeString() 
                    }]);
                    break;
                case 'error':
                    setStatus('idle');
                    setTaskFeed(prev => [...prev.slice(-14), { 
                        type: 'error', 
                        text: event.content || 'An error occurred' 
                    }]);
                    break;
                default:
                    console.debug("Received event:", event);
            }
        };

        novaSocket.on('status', handleStatus);
        novaSocket.on('event', handleEvent);

        return () => {
            novaSocket.off('status', handleStatus);
            novaSocket.off('event', handleEvent);
        };
    }, []);

    const sendMessage = useCallback((text) => {
        if (!text.trim()) return;
        
        // Push over WS
        novaSocket.sendMessage(text);
        
        // Optimistic UI update — if not already handled by 'transcript' event
        setMessages(prev => {
            if (prev.length > 0 && prev[prev.length-1].text === text) return prev;
            return [...prev, { role: 'user', text, isFinal: true }];
        });
        setStatus('thinking');
    }, []);

    const toggleMic = useCallback(() => {
        setIsMicMuted(prev => {
            const newState = !prev;
            // Notify electron if present
            if (window.api && window.api.nova) {
                window.api.nova.toggleMic();
            }
            return newState;
        });
    }, []);

    return {
        status,           // raw status string: 'offline', 'idle', 'listening', 'thinking', 'speaking'
        isListening,      // boolean flags for UI
        isSpeaking,
        isThinking,
        isIdle,
        
        messages,         // [ {role: 'user'|'nova', text: '...', isFinal: bool} ]
        taskFeed,         // [ {type: 'tool'|'result'|'error', text: '...'} ]
        memoryFeed,       // storage for memory results
        
        isMicMuted,
        sendMessage,
        toggleMic
    };
}
