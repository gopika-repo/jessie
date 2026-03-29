/**
 * NOVA — App Component Tests
 * Tests the main layout composition: ensures all cinematic components are mounted.
 */
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, cleanup } from '@testing-library/react';
import App from '../App';
import { useNovaStore } from '@store/novaStore';

describe('App', () => {
    beforeEach(() => {
        useNovaStore.setState({
            novaState: 'idle',
            audioLevel: 0,
            isListening: false,
            systemStats: { cpu: 25, ram: 50 },
            memories: [
                { id: 'm1', type: 'contact', label: 'Test User', detail: 'Test', time: '1m ago' },
            ],
            tasks: [
                { id: 1, text: 'System ready', time: 'Now', status: 'done', tag: 'system' },
            ],
        });
        vi.useFakeTimers();
    });

    afterEach(() => {
        vi.useRealTimers();
        cleanup();
    });

    it('renders without crashing', () => {
        expect(() => render(<App />)).not.toThrow();
    });

    it('renders the TopBar with NOVA logo', () => {
        render(<App />);
        expect(screen.getByText('NOVA')).toBeInTheDocument();
    });

    it('renders the MemoryPanel', () => {
        render(<App />);
        expect(screen.getByText('Memory')).toBeInTheDocument();
    });

    it('renders the TaskFeedPanel', () => {
        render(<App />);
        expect(screen.getByText('Activity')).toBeInTheDocument();
    });

    it('renders the NovaOrb with Ready status', () => {
        render(<App />);
        const readyElements = screen.getAllByText('Ready');
        expect(readyElements.length).toBeGreaterThanOrEqual(1);
    });

    it('renders the ChatBar with input', () => {
        render(<App />);
        expect(screen.getByPlaceholderText(/Ask NOVA anything/i)).toBeInTheDocument();
    });

    it('renders the ParticleBackground canvas', () => {
        const { container } = render(<App />);
        expect(container.querySelector('.particle-canvas')).toBeInTheDocument();
    });

    it('renders the WaveformRing canvas', () => {
        const { container } = render(<App />);
        expect(container.querySelector('.waveform-ring-canvas')).toBeInTheDocument();
    });

    it('renders the main 3-column layout', () => {
        const { container } = render(<App />);
        expect(container.querySelector('.nova-main')).toBeInTheDocument();
    });

    it('renders the nova-app root', () => {
        const { container } = render(<App />);
        expect(container.querySelector('.nova-app')).toBeInTheDocument();
    });

    it('renders memory cards from store', () => {
        render(<App />);
        expect(screen.getByText('Test User')).toBeInTheDocument();
    });

    it('renders task items from store', () => {
        render(<App />);
        expect(screen.getByText('System ready')).toBeInTheDocument();
    });

    it('renders system stats from store', () => {
        render(<App />);
        expect(screen.getByText('25%')).toBeInTheDocument();
        expect(screen.getByText('50%')).toBeInTheDocument();
    });

    it('has all expected IDs for accessibility', () => {
        render(<App />);
        expect(document.getElementById('nova-topbar')).toBeInTheDocument();
        expect(document.getElementById('memory-panel')).toBeInTheDocument();
        expect(document.getElementById('task-feed-panel')).toBeInTheDocument();
        expect(document.getElementById('chatbar')).toBeInTheDocument();
        expect(document.getElementById('btn-mic')).toBeInTheDocument();
        expect(document.getElementById('btn-send')).toBeInTheDocument();
    });
});
