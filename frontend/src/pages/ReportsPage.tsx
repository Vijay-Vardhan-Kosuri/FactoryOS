import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Download, FileText } from 'lucide-react';
import { apiClient, fetchList } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { RequirePermission } from '@/permissions/PermissionGuard';

export const ReportsPage: React.FC = () => {
  const [selectedReport, setSelectedReport] = useState('production_order_status');

  const { data: catalog } = useQuery<Array<{ key: string; title: string }>>({
    queryKey: ['report-catalog'],
    queryFn: () => fetchList('/reports/catalog/'),
  });

  const { data: reportData, isLoading } = useQuery<{
    title: string;
    headers: string[];
    rows: string[][];
    total_rows: number;
  }>({
    queryKey: ['report-preview', selectedReport],
    queryFn: () => fetchList(`/reports/${selectedReport}/`),
    enabled: !!selectedReport,
  });

  const handleDownload = async (fmt: 'csv' | 'pdf') => {
    const res = await apiClient.get(`/reports/${selectedReport}/?export=${fmt}`, { responseType: 'blob' });
    const url = window.URL.createObjectURL(new Blob([res.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `factoryos_${selectedReport}.${fmt}`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  return (
    <div className="space-y-4">
      <PageHeader
        title="Reports & Analytics"
        subtitle="Generate operational, financial, quality, and inventory reports with CSV & PDF exports"
        breadcrumbs={[{ label: 'Overview' }, { label: 'Reports & Analytics' }]}
        actions={
          <RequirePermission code="reports.export">
            <div className="flex gap-2">
              <button onClick={() => handleDownload('csv')} className="erp-btn-secondary">
                <Download className="h-4 w-4" /> Export CSV
              </button>
              <button onClick={() => handleDownload('pdf')} className="erp-btn-primary">
                <FileText className="h-4 w-4" /> Export PDF
              </button>
            </div>
          </RequirePermission>
        }
      />

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-4">
        <div className="erp-card p-3 space-y-1">
          <div className="text-xs font-semibold uppercase tracking-wider text-slate-500 px-2 pb-1">
            Available Reports
          </div>
          {(catalog || []).map((r) => (
            <button
              key={r.key}
              onClick={() => setSelectedReport(r.key)}
              className={`w-full text-left rounded px-2.5 py-1.5 text-xs font-medium transition-colors ${
                selectedReport === r.key ? 'bg-blue-700 text-white' : 'text-slate-700 hover:bg-slate-100'
              }`}
            >
              {r.title}
            </button>
          ))}
        </div>

        <div className="erp-card p-4 lg:col-span-3 overflow-hidden">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-semibold text-slate-900">{reportData?.title || 'Report Preview'}</h2>
            <span className="text-xs text-slate-500">{reportData?.total_rows ?? 0} rows</span>
          </div>
          {isLoading ? (
            <div className="py-12 text-center text-sm text-slate-500">Generating report...</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50 text-slate-600 uppercase">
                    {(reportData?.headers || []).map((h, i) => (
                      <th key={i} className="px-3 py-2 font-semibold">{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {(reportData?.rows || []).map((row, idx) => (
                    <tr key={idx} className="hover:bg-slate-50">
                      {row.map((cell, ci) => (
                        <td key={ci} className="px-3 py-2 text-slate-700">{cell}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
