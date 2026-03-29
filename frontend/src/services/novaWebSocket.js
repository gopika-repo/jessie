class NovaWebSocket {
    constructor(url = 'ws://localhost:8000/ws/voice') {
        this.url = url;
        this.listeners = {};
        this.reconnectAttempts = 0;
        this.connect();
    }

    connect() {
        this.ws = new WebSocket(this.url);
        
        this.ws.onopen = () => {
            console.log('NOVA WebSocket Connected');
            this.reconnectAttempts = 0;
            this.emit('status', { connected: true });
        };
        
        this.ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                this.emit('event', data);
            } catch (e) {
                console.error('Failed to parse WS message:', e);
            }
        };
        
        this.ws.onclose = () => {
            this.emit('status', { connected: false });
            // Exponential backoff reconnect
            setTimeout(() => this.connect(), Math.min(1000 * Math.pow(2, this.reconnectAttempts++), 30000));
        };
        
        this.ws.onerror = (err) => {
            console.error('NOVA WS Error:', err);
        };
    }

    sendMessage(text) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({ type: 'user_message', text }));
        } else {
            console.warn("WS not open, cannot send message");
        }
    }

    on(event, callback) {
        if (!this.listeners[event]) this.listeners[event] = [];
        this.listeners[event].push(callback);
    }

    off(event, callback) {
        if (!this.listeners[event]) return;
        this.listeners[event] = this.listeners[event].filter(cb => cb !== callback);
    }

    emit(event, data) {
        if (this.listeners[event]) {
            this.listeners[event].forEach(cb => cb(data));
        }
    }
}

export const novaSocket = new NovaWebSocket();
