import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { ShieldCheck } from 'lucide-react';
import { fetchList } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';

interface AuditRow {
  id: number;
  actor_email: string;
  action: string;
  module: string;
  entity_type: string;
  entity_repr: string;
  severity: string;
  integrity_valid: boolean;
  ip_address: string | null;
  created_at: string;
}

export const AuditLogsPage: React.FC = () => {
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);

  const { data, isLoading } = useQuery({
    queryKey: ['audit-logs', search, page],
    queryFn: () => fetchList('/audit/logs/', { search, page }),
  });

  const columns: Column<AuditRow>[] = [
    { key: 'created_at', header: 'Timestamp', render: (r) => <span className="text-xs">{new Date(r.created_at).toLocaleString()}</span> },
    { key: 'actor_email', header: 'Actor', render: (r) => r.actor_email || 'System' },
    { key: 'action', header: 'Action', render: (r) => <StatusBadge status={r.action} /> },
    { key: 'module', header: 'Module', render: (r) => <span className="font-mono text-xs">{r.module}</span> },
    { key: 'entity_repr', header: 'Entity', render: (r) => r.entity_repr || r.entity_type || '-' },
    { key: 'severity', header: 'Severity', render: (r) => <StatusBadge status={r.severity} /> },
    {
      key: 'integrity_valid',
      header: 'Checksum',
      render: (r) => (
        <span className={`inline-flex items-center gap-1 text-xs font-medium ${r.integrity_valid ? 'text-emerald-600' : 'text-red-600'}`}>
          <ShieldCheck className="h-3.5 w-3.5" /> {r.integrity_valid ? 'Verified' : 'Tampered'}
        </span>
      ),
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Audit Logs & Compliance Trail"
        subtitle="Tamper-evident, immutable record of authentication, approvals, permission changes, and system actions"
        breadcrumbs={[{ label: 'Workforce & Admin' }, { label: 'Audit Logs' }]}
      />
      <DataTable columns={columns} data={data?.results || []} isLoading={isLoading} searchValue={search} onSearchChange={setSearch} page={page} totalPages={data?.total_pages || 1} onPageChange={setPage} />
    </div>
  );
};
