/**
 * NOVA — WaveformRing Component Tests
 * Tests canvas rendering and animation lifecycle.
 */
import { describe, it, expect, vi, afterEach } from 'vitest';
import { render, cleanup } from '@testing-library/react';
import WaveformRing from '@components/WaveformRing';
import { useNovaStore } from '@store/novaStore';

describe('WaveformRing', () => {
    afterEach(() => {
        cleanup();
    });

    it('renders a canvas element', () => {
        const { container } = render(<WaveformRing />);
        expect(container.querySelector('canvas')).toBeInTheDocument();
    });

    it('applies the waveform-ring-canvas CSS class', () => {
        const { container } = render(<WaveformRing />);
        expect(container.querySelector('.waveform-ring-canvas')).toBeInTheDocument();
    });

    it('sets canvas size to 320px display size', () => {
        const { container } = render(<WaveformRing />);
        const canvas = container.querySelector('canvas');
        expect(canvas.style.width).toBe('320px');
        expect(canvas.style.height).toBe('320px');
    });

    it('starts animation on mount', () => {
        const spy = vi.spyOn(globalThis, 'requestAnimationFrame');
        render(<WaveformRing />);
        expect(spy).toHaveBeenCalled();
        spy.mockRestore();
    });

    it('stops animation on unmount', () => {
        const spy = vi.spyOn(globalThis, 'cancelAnimationFrame');
        const { unmount } = render(<WaveformRing />);
        unmount();
        expect(spy).toHaveBeenCalled();
        spy.mockRestore();
    });

    it('does not crash across all four states', () => {
        for (const state of ['idle', 'listening', 'thinking', 'speaking']) {
            useNovaStore.setState({ novaState: state, audioLevel: 0.5 });
            expect(() => render(<WaveformRing />)).not.toThrow();
            cleanup();
        }
    });
});
