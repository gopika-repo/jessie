/**
 * Zustand store — NOVA application state.
 * Extended with novaState, audioLevel, and systemStats for the cinematic UI.
 */
import { create } from 'zustand';

export const useNovaStore = create((set, get) => ({
    // ── NOVA state (drives orb + UI animations) ──────────────
    novaState: 'idle', // 'idle' | 'listening' | 'thinking' | 'speaking'
    setNovaState: (state) => set({ novaState: state }),

    // ── Audio level (0–1, drives waveform + particles) ───────
    audioLevel: 0,
    setAudioLevel: (level) => set({ audioLevel: level }),

    // ── Voice state ───────────────────────────────────────────
    isListening: false,
    transcript: '',
    setListening: (val) => set({ isListening: val, novaState: val ? 'listening' : 'idle' }),
    setTranscript: (val) => set({ transcript: val }),

    // ── Task feed ─────────────────────────────────────────────
    tasks: [
        { id: 1, text: 'System initialized', time: 'Just now', status: 'done', tag: 'system' },
        { id: 2, text: 'LLM model loaded (llama3.3)', time: '2s ago', status: 'done', tag: 'llm' },
        { id: 3, text: 'Memory store connected', time: '3s ago', status: 'done', tag: 'memory' },
        { id: 4, text: 'Ambient suggestions active', time: '4s ago', status: 'done', tag: 'ambient' },
        { id: 5, text: 'Waiting for command…', time: 'Now', status: 'active', tag: 'core' },
    ],
    addTask: (task) => set((s) => ({
        tasks: [{ ...task, id: Date.now() }, ...s.tasks].slice(0, 100),
    })),
    clearTasks: () => set({ tasks: [] }),

    // ── Memory ────────────────────────────────────────────────
    memories: [
        { id: 'm1', type: 'contact', label: 'Gomathi', detail: 'Owner — primary user', time: '2 min ago' },
        { id: 'm2', type: 'preference', label: 'Dark Mode', detail: 'Prefers dark theme across all apps', time: '5 min ago' },
        { id: 'm3', type: 'habit', label: 'Morning Routine', detail: 'Check emails → GitHub → Tech news', time: '1 hr ago' },
        { id: 'm4', type: 'contact', label: 'Dev Team', detail: 'Slack workspace, daily standups at 10 AM', time: '2 hr ago' },
        { id: 'm5', type: 'interaction', label: 'Last Command', detail: '"Open Chrome and search for React docs"', time: '3 hr ago' },
        { id: 'm6', type: 'preference', label: 'Browser', detail: 'Chrome as default, incognito for testing', time: '1 day ago' },
        { id: 'm7', type: 'habit', label: 'Code Review', detail: 'Reviews PRs before lunch every day', time: '1 day ago' },
    ],
    setMemories: (memories) => set({ memories }),

    // ── Suggestions ───────────────────────────────────────────
    suggestions: [],
    setSuggestions: (suggestions) => set({ suggestions }),

    // ── System stats ──────────────────────────────────────────
    systemStats: { cpu: 23, ram: 41 },
    setSystemStats: (stats) => set({ systemStats: stats }),

    // ── Service status ────────────────────────────────────────
    services: {
        llm: 'online',
        stt: 'online',
        tts: 'online',
        mcp: 'online',
        memory: 'online',
    },
    setServiceStatus: (name, status) =>
        set((s) => ({ services: { ...s.services, [name]: status } })),

    // ── WebSocket connection ──────────────────────────────────
    isConnected: false,
    setConnected: (val) => set({ isConnected: val }),

    // ── Command processing ────────────────────────────────────
    sendCommand: async (text) => {
        set({ novaState: 'thinking' });
        get().addTask({ text: `Processing: "${text}"`, time: 'Now', status: 'active', tag: 'core' });

        // Simulate processing
        setTimeout(() => {
            get().addTask({ text: `Completed: "${text}"`, time: 'Just now', status: 'done', tag: 'core' });
            set({ novaState: 'speaking' });
            setTimeout(() => set({ novaState: 'idle' }), 3000);
        }, 2000);
    },
}));
