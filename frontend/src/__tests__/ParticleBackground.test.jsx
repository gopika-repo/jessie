/**
 * NOVA — ParticleBackground Component Tests
 * Tests canvas rendering and cleanup.
 */
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, cleanup } from '@testing-library/react';
import ParticleBackground from '@components/ParticleBackground';
import { useNovaStore } from '@store/novaStore';

describe('ParticleBackground', () => {
    beforeEach(() => {
        useNovaStore.setState({ audioLevel: 0, novaState: 'idle' });
    });

    afterEach(() => {
        cleanup();
    });

    it('renders a canvas element', () => {
        const { container } = render(<ParticleBackground />);
        const canvas = container.querySelector('canvas');
        expect(canvas).toBeInTheDocument();
    });

    it('applies the particle-canvas CSS class', () => {
        const { container } = render(<ParticleBackground />);
        expect(container.querySelector('.particle-canvas')).toBeInTheDocument();
    });

    it('canvas dimensions match window size', () => {
        const { container } = render(<ParticleBackground />);
        const canvas = container.querySelector('canvas');
        // Canvas gets sized to window dimensions in the effect
        expect(canvas.width).toBe(window.innerWidth);
        expect(canvas.height).toBe(window.innerHeight);
    });

    it('calls requestAnimationFrame on mount', () => {
        const spy = vi.spyOn(globalThis, 'requestAnimationFrame');
        render(<ParticleBackground />);
        expect(spy).toHaveBeenCalled();
        spy.mockRestore();
    });

    it('calls cancelAnimationFrame on unmount', () => {
        const spy = vi.spyOn(globalThis, 'cancelAnimationFrame');
        const { unmount } = render(<ParticleBackground />);
        unmount();
        expect(spy).toHaveBeenCalled();
        spy.mockRestore();
    });

    it('does not crash with various novaState values', () => {
        for (const state of ['idle', 'listening', 'thinking', 'speaking']) {
            useNovaStore.setState({ novaState: state });
            expect(() => render(<ParticleBackground />)).not.toThrow();
            cleanup();
        }
    });

    it('does not crash with various audioLevel values', () => {
        for (const level of [0, 0.25, 0.5, 0.75, 1]) {
            useNovaStore.setState({ audioLevel: level });
            expect(() => render(<ParticleBackground />)).not.toThrow();
            cleanup();
        }
    });
});
