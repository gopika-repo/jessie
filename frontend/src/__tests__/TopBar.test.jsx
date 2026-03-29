/**
 * NOVA — TopBar Component Tests
 * Tests NOVA logo, system stats display, live clock, and window controls.
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import TopBar from '@components/TopBar';
import { useNovaStore } from '@store/novaStore';

describe('TopBar', () => {
    beforeEach(() => {
        useNovaStore.setState({ systemStats: { cpu: 42, ram: 67 } });
    });

    it('renders the NOVA logo', () => {
        render(<TopBar />);
        expect(screen.getByText('NOVA')).toBeInTheDocument();
    });

    it('displays CPU stat from store', () => {
        render(<TopBar />);
        expect(screen.getByText('42%')).toBeInTheDocument();
        expect(screen.getByText('CPU')).toBeInTheDocument();
    });

    it('displays RAM stat from store', () => {
        render(<TopBar />);
        expect(screen.getByText('67%')).toBeInTheDocument();
        expect(screen.getByText('RAM')).toBeInTheDocument();
    });

    it('updates when systemStats change', () => {
        const { rerender } = render(<TopBar />);
        expect(screen.getByText('42%')).toBeInTheDocument();

        useNovaStore.setState({ systemStats: { cpu: 99, ram: 88 } });
        rerender(<TopBar />);
        expect(screen.getByText('99%')).toBeInTheDocument();
        expect(screen.getByText('88%')).toBeInTheDocument();
    });

    it('renders settings button', () => {
        render(<TopBar />);
        expect(screen.getByLabelText('Settings')).toBeInTheDocument();
    });

    it('renders minimize button', () => {
        render(<TopBar />);
        expect(screen.getByLabelText('Minimize')).toBeInTheDocument();
    });

    it('renders maximize button', () => {
        render(<TopBar />);
        expect(screen.getByLabelText('Maximize')).toBeInTheDocument();
    });

    it('renders close button', () => {
        render(<TopBar />);
        expect(screen.getByLabelText('Close')).toBeInTheDocument();
    });

    it('calls minimizeWindow on minimize click', () => {
        render(<TopBar />);
        fireEvent.click(screen.getByLabelText('Minimize'));
        expect(window.novaAPI.minimizeWindow).toHaveBeenCalled();
    });

    it('calls maximizeWindow on maximize click', () => {
        render(<TopBar />);
        fireEvent.click(screen.getByLabelText('Maximize'));
        expect(window.novaAPI.maximizeWindow).toHaveBeenCalled();
    });

    it('calls closeWindow on close click', () => {
        render(<TopBar />);
        fireEvent.click(screen.getByLabelText('Close'));
        expect(window.novaAPI.closeWindow).toHaveBeenCalled();
    });

    it('has the correct topbar id', () => {
        render(<TopBar />);
        expect(document.getElementById('nova-topbar')).toBeInTheDocument();
    });
});
