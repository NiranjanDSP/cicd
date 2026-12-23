import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import StatusBadge from '../components/StatusBadge';
import { AuthProvider } from '../context/AuthContext';
import LoginPage from '../pages/LoginPage';

describe('EquipPulse UI Components', () => {
  it('renders StatusBadge with status text', () => {
    render(<StatusBadge value="Operational" />);
    expect(screen.getByText('Operational')).toBeInTheDocument();
  });

  it('renders LoginPage with demonstration credentials notice', () => {
    render(
      <AuthProvider>
        <MemoryRouter>
          <LoginPage />
        </MemoryRouter>
      </AuthProvider>
    );
    expect(screen.getByText('EquipPulse')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /sign in/i })).toBeInTheDocument();
    expect(
      screen.getByText(/demonstration credentials only/i)
    ).toBeInTheDocument();
  });
});
