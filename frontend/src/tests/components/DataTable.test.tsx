import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { DataTable } from '@/components/ui/DataTable';

describe('DataTable', () => {
  it('renders rows and handles search input', () => {
    const onSearch = vi.fn();
    render(
      <DataTable
        columns={[
          { key: 'code', header: 'Code' },
          { key: 'name', header: 'Name' },
        ]}
        data={[{ id: 1, code: 'RM-01', name: 'Steel Bar' }]}
        searchValue=""
        onSearchChange={onSearch}
      />
    );
    expect(screen.getByText('RM-01')).toBeInTheDocument();
    expect(screen.getByText('Steel Bar')).toBeInTheDocument();
    fireEvent.change(screen.getByPlaceholderText('Search records...'), { target: { value: 'Steel' } });
    expect(onSearch).toHaveBeenCalledWith('Steel');
  });
});
