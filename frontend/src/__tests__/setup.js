/**
 * NOVA — Test Setup
 * Global test configuration: jsdom polyfills, jest-dom matchers, canvas mock.
 */
import '@testing-library/jest-dom';

// ── Mock canvas getContext (jsdom doesn't support canvas) ────
HTMLCanvasElement.prototype.getContext = function () {
    return {
        clearRect: () => {},
        fillRect: () => {},
        beginPath: () => {},
        arc: () => {},
        fill: () => {},
        stroke: () => {},
        moveTo: () => {},
        lineTo: () => {},
        scale: () => {},
        createLinearGradient: () => ({
            addColorStop: () => {},
        }),
        createRadialGradient: () => ({
            addColorStop: () => {},
        }),
        roundRect: () => {},
        set fillStyle(_) {},
        set strokeStyle(_) {},
        set lineWidth(_) {},
        set lineCap(_) {},
    };
};

// ── Mock requestAnimationFrame / cancelAnimationFrame ─────────
if (!globalThis.requestAnimationFrame) {
    globalThis.requestAnimationFrame = (cb) => setTimeout(cb, 0);
    globalThis.cancelAnimationFrame = (id) => clearTimeout(id);
}

// ── Mock window.novaAPI (Electron preload bridge) ────────────
globalThis.window.novaAPI = {
    minimizeWindow: vi.fn(),
    maximizeWindow: vi.fn(),
    closeWindow: vi.fn(),
    startListening: vi.fn(),
    stopListening: vi.fn(),
};

// ── Mock ResizeObserver ──────────────────────────────────────
globalThis.ResizeObserver = class {
    observe() {}
    unobserve() {}
    disconnect() {}
};
