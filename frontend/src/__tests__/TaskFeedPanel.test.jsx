/**
 * NOVA — TaskFeedPanel Component Tests
 * Tests task feed rendering, timeline layout, status indicators, and tags.
 */
import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen } from '@testing-library/react';
import TaskFeedPanel from '@components/TaskFeed/TaskFeed';
import { useNovaStore } from '@store/novaStore';

const mockTasks = [
    { id: 1, text: 'System initialized', time: 'Just now', status: 'done', tag: 'system' },
    { id: 2, text: 'Loading LLM model', time: '2s ago', status: 'done', tag: 'llm' },
    { id: 3, text: 'Processing query…', time: 'Now', status: 'active', tag: 'core' },
    { id: 4, text: 'Waiting for response', time: 'Soon', status: 'pending', tag: 'api' },
];

describe('TaskFeedPanel', () => {
    beforeEach(() => {
        useNovaStore.setState({ tasks: mockTasks });
    });

    it('renders the panel with Activity title', () => {
        render(<TaskFeedPanel />);
        expect(screen.getByText('Activity')).toBeInTheDocument();
    });

    it('renders the Live badge', () => {
        render(<TaskFeedPanel />);
        expect(screen.getByText('Live')).toBeInTheDocument();
    });

    it('renders all task texts', () => {
        render(<TaskFeedPanel />);
        expect(screen.getByText('System initialized')).toBeInTheDocument();
        expect(screen.getByText('Loading LLM model')).toBeInTheDocument();
        expect(screen.getByText('Processing query…')).toBeInTheDocument();
        expect(screen.getByText('Waiting for response')).toBeInTheDocument();
    });

    it('renders task timestamps', () => {
        render(<TaskFeedPanel />);
        expect(screen.getByText('Just now')).toBeInTheDocument();
        expect(screen.getByText('2s ago')).toBeInTheDocument();
        expect(screen.getByText('Now')).toBeInTheDocument();
    });

    it('renders task tags', () => {
        render(<TaskFeedPanel />);
        expect(screen.getByText('system')).toBeInTheDocument();
        expect(screen.getByText('llm')).toBeInTheDocument();
        expect(screen.getByText('core')).toBeInTheDocument();
    });

    it('applies done status CSS class', () => {
        const { container } = render(<TaskFeedPanel />);
        expect(container.querySelector('.task-step__dot--done')).toBeInTheDocument();
    });

    it('applies active status CSS class', () => {
        const { container } = render(<TaskFeedPanel />);
        expect(container.querySelector('.task-step__dot--active')).toBeInTheDocument();
    });

    it('applies pending status CSS class', () => {
        const { container } = render(<TaskFeedPanel />);
        expect(container.querySelector('.task-step__dot--pending')).toBeInTheDocument();
    });

    it('applies active text highlight class', () => {
        const { container } = render(<TaskFeedPanel />);
        expect(container.querySelector('.task-step__text--active')).toBeInTheDocument();
    });

    it('renders correct number of task steps', () => {
        const { container } = render(<TaskFeedPanel />);
        expect(container.querySelectorAll('.task-step')).toHaveLength(4);
    });

    it('has the correct panel id', () => {
        render(<TaskFeedPanel />);
        expect(document.getElementById('task-feed-panel')).toBeInTheDocument();
    });

    it('renders empty state when no tasks', () => {
        useNovaStore.setState({ tasks: [] });
        const { container } = render(<TaskFeedPanel />);
        expect(container.querySelectorAll('.task-step')).toHaveLength(0);
    });

    it('updates when tasks change in store', () => {
        const { rerender } = render(<TaskFeedPanel />);
        expect(screen.getByText('System initialized')).toBeInTheDocument();

        useNovaStore.setState({
            tasks: [{ id: 99, text: 'New task appeared', time: 'Now', status: 'active', tag: 'new' }],
        });
        rerender(<TaskFeedPanel />);
        expect(screen.getByText('New task appeared')).toBeInTheDocument();
    });
});
