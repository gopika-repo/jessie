/**
 * useWebSocket — Custom hook for real-time WebSocket connection to the backend.
 */
import { useEffect, useRef, useState, useCallback } from 'react';

export function useWebSocket(url = 'ws://localhost:8000/ws/stream') {
    const wsRef = useRef(null);
    const [isConnected, setIsConnected] = useState(false);
    const [lastMessage, setLastMessage] = useState(null);

    const connect = useCallback(() => {
        const ws = new WebSocket(url);
        wsRef.current = ws;

        ws.onopen = () => setIsConnected(true);
        ws.onclose = () => {
            setIsConnected(false);
            // Auto-reconnect after 3 seconds
            setTimeout(connect, 3000);
        };
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            setLastMessage(data);
        };
        ws.onerror = (error) => console.error('[WS] Error:', error);
    }, [url]);

    useEffect(() => {
        connect();
        return () => wsRef.current?.close();
    }, [connect]);

    const sendMessage = useCallback((data) => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            wsRef.current.send(JSON.stringify(data));
        }
    }, []);

    return { isConnected, lastMessage, sendMessage };
}
