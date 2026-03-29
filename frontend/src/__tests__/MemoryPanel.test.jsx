/**
 * NOVA — MemoryPanel Component Tests
 * Tests memory card rendering, category icons, badge count, and animations.
 */
import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen } from '@testing-library/react';
import MemoryPanel from '@components/MemoryPanel/MemoryPanel';
import { useNovaStore } from '@store/novaStore';

const mockMemories = [
    { id: 'm1', type: 'contact', label: 'Alice', detail: 'Best friend', time: '1m ago' },
    { id: 'm2', type: 'preference', label: 'Theme', detail: 'Dark mode enabled', time: '5m ago' },
    { id: 'm3', type: 'habit', label: 'Workout', detail: 'Daily at 7AM', time: '1h ago' },
    { id: 'm4', type: 'interaction', label: 'Last Chat', detail: 'Discussed project plan', time: '2h ago' },
];

describe('MemoryPanel', () => {
    beforeEach(() => {
        useNovaStore.setState({ memories: mockMemories });
    });

    it('renders the panel with Memory title', () => {
        render(<MemoryPanel />);
        expect(screen.getByText('Memory')).toBeInTheDocument();
    });

    it('renders the correct item count badge', () => {
        render(<MemoryPanel />);
        expect(screen.getByText('4 items')).toBeInTheDocument();
    });

    it('renders all memory card labels', () => {
        render(<MemoryPanel />);
        expect(screen.getByText('Alice')).toBeInTheDocument();
        expect(screen.getByText('Theme')).toBeInTheDocument();
        expect(screen.getByText('Workout')).toBeInTheDocument();
        expect(screen.getByText('Last Chat')).toBeInTheDocument();
    });

    it('renders memory card details', () => {
        render(<MemoryPanel />);
        expect(screen.getByText('Best friend')).toBeInTheDocument();
        expect(screen.getByText('Dark mode enabled')).toBeInTheDocument();
    });

    it('renders memory card timestamps', () => {
        render(<MemoryPanel />);
        expect(screen.getByText('1m ago')).toBeInTheDocument();
        expect(screen.getByText('5m ago')).toBeInTheDocument();
    });

    it('applies category-specific icon class for contact', () => {
        const { container } = render(<MemoryPanel />);
        expect(container.querySelector('.memory-card__icon--contact')).toBeInTheDocument();
    });

    it('applies category-specific icon class for preference', () => {
        const { container } = render(<MemoryPanel />);
        expect(container.querySelector('.memory-card__icon--preference')).toBeInTheDocument();
    });

    it('applies category-specific icon class for habit', () => {
        const { container } = render(<MemoryPanel />);
        expect(container.querySelector('.memory-card__icon--habit')).toBeInTheDocument();
    });

    it('applies category-specific icon class for interaction', () => {
        const { container } = render(<MemoryPanel />);
        expect(container.querySelector('.memory-card__icon--interaction')).toBeInTheDocument();
    });

    it('has the correct panel id', () => {
        render(<MemoryPanel />);
        expect(document.getElementById('memory-panel')).toBeInTheDocument();
    });

    it('renders correct number of memory cards', () => {
        const { container } = render(<MemoryPanel />);
        expect(container.querySelectorAll('.memory-card')).toHaveLength(4);
    });

    it('renders empty state when no memories', () => {
        useNovaStore.setState({ memories: [] });
        render(<MemoryPanel />);
        expect(screen.getByText('0 items')).toBeInTheDocument();
    });

    it('updates when memories change in store', () => {
        const { rerender } = render(<MemoryPanel />);
        expect(screen.getByText('4 items')).toBeInTheDocument();

        useNovaStore.setState({
            memories: [{ id: 'x1', type: 'general', label: 'New', detail: 'Fresh', time: 'Now' }],
        });
        rerender(<MemoryPanel />);
        expect(screen.getByText('1 items')).toBeInTheDocument();
        expect(screen.getByText('New')).toBeInTheDocument();
    });
});
