/**
 * NOVA — Zustand Store Tests
 * Tests all state actions: novaState, audioLevel, tasks, memories,
 * listening, services, system stats, and command processing.
 */
import { describe, it, expect, beforeEach, vi } from 'vitest';
import { useNovaStore } from '@store/novaStore';

describe('novaStore', () => {
    beforeEach(() => {
        // Reset store to initial state before each test
        useNovaStore.setState({
            novaState: 'idle',
            audioLevel: 0,
            isListening: false,
            transcript: '',
            tasks: [],
            memories: [],
            suggestions: [],
            systemStats: { cpu: 23, ram: 41 },
            services: { llm: 'online', stt: 'online', tts: 'online', mcp: 'online', memory: 'online' },
            isConnected: false,
        });
    });

    // ── novaState ─────────────────────────────────────────────
    describe('novaState', () => {
        it('defaults to idle', () => {
            expect(useNovaStore.getState().novaState).toBe('idle');
        });

        it('setNovaState changes state', () => {
            useNovaStore.getState().setNovaState('thinking');
            expect(useNovaStore.getState().novaState).toBe('thinking');
        });

        it('cycles through all valid states', () => {
            for (const state of ['idle', 'listening', 'thinking', 'speaking']) {
                useNovaStore.getState().setNovaState(state);
                expect(useNovaStore.getState().novaState).toBe(state);
            }
        });
    });

    // ── audioLevel ────────────────────────────────────────────
    describe('audioLevel', () => {
        it('defaults to 0', () => {
            expect(useNovaStore.getState().audioLevel).toBe(0);
        });

        it('setAudioLevel updates level', () => {
            useNovaStore.getState().setAudioLevel(0.75);
            expect(useNovaStore.getState().audioLevel).toBe(0.75);
        });
    });

    // ── Voice / Listening ──────────────────────────────────────
    describe('listening', () => {
        it('defaults to not listening', () => {
            expect(useNovaStore.getState().isListening).toBe(false);
        });

        it('setListening(true) sets isListening and novaState to listening', () => {
            useNovaStore.getState().setListening(true);
            expect(useNovaStore.getState().isListening).toBe(true);
            expect(useNovaStore.getState().novaState).toBe('listening');
        });

        it('setListening(false) sets novaState back to idle', () => {
            useNovaStore.getState().setListening(true);
            useNovaStore.getState().setListening(false);
            expect(useNovaStore.getState().isListening).toBe(false);
            expect(useNovaStore.getState().novaState).toBe('idle');
        });

        it('setTranscript updates transcript', () => {
            useNovaStore.getState().setTranscript('hello nova');
            expect(useNovaStore.getState().transcript).toBe('hello nova');
        });
    });

    // ── Task Feed ─────────────────────────────────────────────
    describe('tasks', () => {
        it('starts empty after reset', () => {
            expect(useNovaStore.getState().tasks).toHaveLength(0);
        });

        it('addTask prepends a task with generated id', () => {
            useNovaStore.getState().addTask({ text: 'Test task', time: 'Now', status: 'active', tag: 'test' });
            const tasks = useNovaStore.getState().tasks;
            expect(tasks).toHaveLength(1);
            expect(tasks[0].text).toBe('Test task');
            expect(tasks[0].id).toBeDefined();
        });

        it('addTask prepends (newest first)', () => {
            useNovaStore.getState().addTask({ text: 'First', time: 'Now', status: 'done', tag: 'a' });
            useNovaStore.getState().addTask({ text: 'Second', time: 'Now', status: 'done', tag: 'b' });
            const tasks = useNovaStore.getState().tasks;
            expect(tasks[0].text).toBe('Second');
            expect(tasks[1].text).toBe('First');
        });

        it('addTask caps at 100 tasks', () => {
            for (let i = 0; i < 110; i++) {
                useNovaStore.getState().addTask({ text: `Task ${i}`, time: 'Now', status: 'done', tag: 'x' });
            }
            expect(useNovaStore.getState().tasks).toHaveLength(100);
        });

        it('clearTasks empties the list', () => {
            useNovaStore.getState().addTask({ text: 'T', time: 'N', status: 'done', tag: 'x' });
            useNovaStore.getState().clearTasks();
            expect(useNovaStore.getState().tasks).toHaveLength(0);
        });
    });

    // ── Memory ────────────────────────────────────────────────
    describe('memories', () => {
        it('starts empty after reset', () => {
            expect(useNovaStore.getState().memories).toHaveLength(0);
        });

        it('setMemories replaces entire memories array', () => {
            const mems = [
                { id: 'm1', type: 'contact', label: 'Alice', detail: 'Friend', time: '1m ago' },
            ];
            useNovaStore.getState().setMemories(mems);
            expect(useNovaStore.getState().memories).toHaveLength(1);
            expect(useNovaStore.getState().memories[0].label).toBe('Alice');
        });
    });

    // ── Suggestions ───────────────────────────────────────────
    describe('suggestions', () => {
        it('defaults to empty array', () => {
            expect(useNovaStore.getState().suggestions).toEqual([]);
        });

        it('setSuggestions replaces array', () => {
            useNovaStore.getState().setSuggestions([{ text: 'Check email' }]);
            expect(useNovaStore.getState().suggestions).toHaveLength(1);
        });
    });

    // ── System Stats ──────────────────────────────────────────
    describe('systemStats', () => {
        it('has default values', () => {
            expect(useNovaStore.getState().systemStats.cpu).toBe(23);
            expect(useNovaStore.getState().systemStats.ram).toBe(41);
        });

        it('setSystemStats updates stats', () => {
            useNovaStore.getState().setSystemStats({ cpu: 55, ram: 80 });
            expect(useNovaStore.getState().systemStats.cpu).toBe(55);
            expect(useNovaStore.getState().systemStats.ram).toBe(80);
        });
    });

    // ── Service Status ────────────────────────────────────────
    describe('services', () => {
        it('all default to online', () => {
            const svc = useNovaStore.getState().services;
            expect(svc.llm).toBe('online');
            expect(svc.stt).toBe('online');
            expect(svc.tts).toBe('online');
            expect(svc.mcp).toBe('online');
            expect(svc.memory).toBe('online');
        });

        it('setServiceStatus updates a single service', () => {
            useNovaStore.getState().setServiceStatus('llm', 'offline');
            expect(useNovaStore.getState().services.llm).toBe('offline');
            // Others remain unchanged
            expect(useNovaStore.getState().services.stt).toBe('online');
        });
    });

    // ── WebSocket ─────────────────────────────────────────────
    describe('connection', () => {
        it('defaults to disconnected', () => {
            expect(useNovaStore.getState().isConnected).toBe(false);
        });

        it('setConnected updates connection state', () => {
            useNovaStore.getState().setConnected(true);
            expect(useNovaStore.getState().isConnected).toBe(true);
        });
    });

    // ── sendCommand ───────────────────────────────────────────
    describe('sendCommand', () => {
        it('sets novaState to thinking', async () => {
            vi.useFakeTimers();
            await useNovaStore.getState().sendCommand('open browser');
            expect(useNovaStore.getState().novaState).toBe('thinking');
            vi.useRealTimers();
        });

        it('adds an active task for the command', async () => {
            vi.useFakeTimers();
            await useNovaStore.getState().sendCommand('test command');
            const tasks = useNovaStore.getState().tasks;
            expect(tasks.some((t) => t.text.includes('test command'))).toBe(true);
            vi.useRealTimers();
        });

        it('transitions to speaking after processing delay', async () => {
            vi.useFakeTimers();
            await useNovaStore.getState().sendCommand('hello');
            vi.advanceTimersByTime(2100);
            expect(useNovaStore.getState().novaState).toBe('speaking');
            vi.useRealTimers();
        });

        it('returns to idle after speaking delay', async () => {
            vi.useFakeTimers();
            await useNovaStore.getState().sendCommand('hello');
            vi.advanceTimersByTime(5200); // 2000 + 3000 + buffer
            expect(useNovaStore.getState().novaState).toBe('idle');
            vi.useRealTimers();
        });
    });
});
