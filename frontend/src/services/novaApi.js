const API_BASE = 'http://localhost:8000/api';

export const novaApi = {
  fetchMemories: async () => {
    try {
      const res = await fetch(`${API_BASE}/memories`);
      if (!res.ok) throw new Error('Failed to fetch memories');
      return await res.json();
    } catch (err) {
      console.error(err);
      throw err;
    }
  },

  fetchContacts: async () => {
    try {
      const res = await fetch(`${API_BASE}/contacts`);
      if (!res.ok) throw new Error('Failed to fetch contacts');
      return await res.json();
    } catch (err) {
      console.error(err);
      throw err;
    }
  },

  fetchStatus: async () => {
    try {
      const res = await fetch(`${API_BASE}/status`);
      // Fails silently for polling so we don't spam terminal
      if (!res.ok) return { offline: true };
      return await res.json();
    } catch (err) {
      return { offline: true };
    }
  }
};
