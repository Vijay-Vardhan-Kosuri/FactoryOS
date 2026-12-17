import React from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { CheckCheck } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { useToast } from '@/contexts/ToastContext';

interface NotificationRow {
  id: number;
  title: string;
  message: string;
  category: string;
  severity: string;
  is_read: boolean;
  created_at: string;
}

export const NotificationsPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ['notifications-list'],
    queryFn: () => fetchList('/notifications/'),
  });

  const markAllMut = useMutation({
    mutationFn: () => postAction('/notifications/mark-all-read/'),
    onSuccess: () => {
      addToast('All notifications marked as read', 'success');
      qc.invalidateQueries({ queryKey: ['notifications-list'] });
      qc.invalidateQueries({ queryKey: ['unread-notifications-count'] });
    },
  });

  const markOneMut = useMutation({
    mutationFn: (id: number) => postAction(`/notifications/${id}/mark-read/`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['notifications-list'] });
      qc.invalidateQueries({ queryKey: ['unread-notifications-count'] });
    },
  });

  return (
    <div className="space-y-4">
      <PageHeader
        title="Notifications & Operational Alerts"
        subtitle="Low-stock warnings, breakdown alerts, procurement approvals, and quality notifications"
        breadcrumbs={[{ label: 'Overview' }, { label: 'Notifications' }]}
        actions={
          <button onClick={() => markAllMut.mutate()} className="erp-btn-secondary">
            <CheckCheck className="h-4 w-4" /> Mark All Read
          </button>
        }
      />

      <div className="erp-card divide-y divide-slate-100">
        {isLoading ? (
          <div className="p-8 text-center text-sm text-slate-500">Loading alerts...</div>
        ) : (data?.results || []).length === 0 ? (
          <div className="p-8 text-center text-sm text-slate-500">No notifications.</div>
        ) : (
          (data?.results || []).map((n: NotificationRow) => (
            <div key={n.id} className={`flex items-start justify-between p-4 ${n.is_read ? 'bg-white' : 'bg-blue-50/40'}`}>
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <StatusBadge status={n.severity} />
                  <span className="text-sm font-semibold text-slate-900">{n.title}</span>
                </div>
                <p className="text-xs text-slate-600">{n.message}</p>
                <p className="text-[11px] text-slate-400">{new Date(n.created_at).toLocaleString()}</p>
              </div>
              {!n.is_read && (
                <button onClick={() => markOneMut.mutate(n.id)} className="erp-btn-secondary px-2.5 py-1 text-xs shrink-0">
                  Mark Read
                </button>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};
