/**
 * NOVA — NovaOrb Component Tests
 * Tests orb rendering, state-based status labels, and CSS class switching.
 */
import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen } from '@testing-library/react';
import NovaOrb from '@components/NovaOrb';
import { useNovaStore } from '@store/novaStore';

describe('NovaOrb', () => {
    beforeEach(() => {
        useNovaStore.setState({ novaState: 'idle' });
    });

    it('renders the orb container', () => {
        const { container } = render(<NovaOrb />);
        expect(container.querySelector('.orb-container')).toBeInTheDocument();
    });

    it('renders the core orb element', () => {
        const { container } = render(<NovaOrb />);
        expect(container.querySelector('.orb-core')).toBeInTheDocument();
    });

    it('renders all three ring layers', () => {
        const { container } = render(<NovaOrb />);
        expect(container.querySelector('.orb-ring--1')).toBeInTheDocument();
        expect(container.querySelector('.orb-ring--2')).toBeInTheDocument();
        expect(container.querySelector('.orb-ring--3')).toBeInTheDocument();
    });

    it('displays "Ready" status label in idle state', () => {
        render(<NovaOrb />);
        expect(screen.getByText('Ready')).toBeInTheDocument();
    });

    it('displays "Listening" status label in listening state', () => {
        useNovaStore.setState({ novaState: 'listening' });
        render(<NovaOrb />);
        expect(screen.getByText('Listening')).toBeInTheDocument();
    });

    it('displays "Processing" status label in thinking state', () => {
        useNovaStore.setState({ novaState: 'thinking' });
        render(<NovaOrb />);
        expect(screen.getByText('Processing')).toBeInTheDocument();
    });

    it('displays "Speaking" status label in speaking state', () => {
        useNovaStore.setState({ novaState: 'speaking' });
        render(<NovaOrb />);
        expect(screen.getByText('Speaking')).toBeInTheDocument();
    });

    it('applies idle CSS class to status element', () => {
        const { container } = render(<NovaOrb />);
        expect(container.querySelector('.orb-status--idle')).toBeInTheDocument();
    });

    it('applies listening CSS class when state changes', () => {
        useNovaStore.setState({ novaState: 'listening' });
        const { container } = render(<NovaOrb />);
        expect(container.querySelector('.orb-status--listening')).toBeInTheDocument();
    });

    it('applies thinking CSS class when state changes', () => {
        useNovaStore.setState({ novaState: 'thinking' });
        const { container } = render(<NovaOrb />);
        expect(container.querySelector('.orb-status--thinking')).toBeInTheDocument();
    });

    it('applies speaking CSS class when state changes', () => {
        useNovaStore.setState({ novaState: 'speaking' });
        const { container } = render(<NovaOrb />);
        expect(container.querySelector('.orb-status--speaking')).toBeInTheDocument();
    });
});
