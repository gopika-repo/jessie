const BACKEND_URL = 'http://127.0.0.1:8000';

export const novaApi = {
    async fetchContacts() {
        try {
            const res = await fetch(`${BACKEND_URL}/api/memory/contacts`);
            if (!res.ok) throw new Error('Failed to fetch contacts');
            return await res.json();
        } catch (e) {
            console.error("API Error - fetchContacts:", e);
            return { contacts: [] }; // Graceful degradation
        }
    },
    
    async fetchRecentMemory() {
        try {
            const res = await fetch(`${BACKEND_URL}/api/memory/recent`);
            if (!res.ok) throw new Error('Failed to fetch memory');
            return await res.json();
        } catch (e) {
            console.error("API Error - fetchRecentMemory:", e);
            return { memory: [] };
        }
    },
    
    async getUserSettings() {
        try {
            const res = await fetch(`${BACKEND_URL}/api/settings`);
            return await res.json();
        } catch (e) {
            return { error: 'Settings offline' };
        }
    }
};
