import React from 'react';

const STATUS_STYLES: Record<string, string> = {
  ACTIVE: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  OPERATIONAL: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  PASSED: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  APPROVED: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  COMPLETED: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  DELIVERED: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  PRESENT: 'bg-emerald-50 text-emerald-700 border-emerald-200',

  IN_PROGRESS: 'bg-blue-50 text-blue-700 border-blue-200',
  IN_EXECUTION: 'bg-blue-50 text-blue-700 border-blue-200',
  MATERIALS_RESERVED: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  SCHEDULED: 'bg-sky-50 text-sky-700 border-sky-200',
  DISPATCHED: 'bg-blue-50 text-blue-700 border-blue-200',
  SENT_TO_SUPPLIER: 'bg-blue-50 text-blue-700 border-blue-200',
  PACKED: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  ASSIGNED: 'bg-sky-50 text-sky-700 border-sky-200',

  PENDING: 'bg-amber-50 text-amber-700 border-amber-200',
  PENDING_APPROVAL: 'bg-amber-50 text-amber-700 border-amber-200',
  PENDING_INSPECTION: 'bg-amber-50 text-amber-700 border-amber-200',
  PENDING_QC: 'bg-amber-50 text-amber-700 border-amber-200',
  QUALITY_INSPECTION: 'bg-amber-50 text-amber-700 border-amber-200',
  UNDER_MAINTENANCE: 'bg-amber-50 text-amber-700 border-amber-200',
  PARTIALLY_RECEIVED: 'bg-amber-50 text-amber-700 border-amber-200',
  CONDITIONAL_APPROVAL: 'bg-amber-50 text-amber-700 border-amber-200',
  SUBMITTED: 'bg-amber-50 text-amber-700 border-amber-200',
  OPEN: 'bg-amber-50 text-amber-700 border-amber-200',

  FAILED: 'bg-red-50 text-red-700 border-red-200',
  BREAKDOWN: 'bg-red-50 text-red-700 border-red-200',
  REJECTED: 'bg-red-50 text-red-700 border-red-200',
  CANCELLED: 'bg-red-50 text-red-700 border-red-200',
  QUARANTINED: 'bg-red-50 text-red-700 border-red-200',
  CRITICAL: 'bg-red-50 text-red-700 border-red-200',

  DRAFT: 'bg-slate-100 text-slate-700 border-slate-200',
  IDLE: 'bg-slate-100 text-slate-700 border-slate-200',
  CLOSED: 'bg-slate-100 text-slate-700 border-slate-200',
};

export const StatusBadge: React.FC<{ status: string }> = ({ status }) => {
  const cls = STATUS_STYLES[status] || 'bg-slate-100 text-slate-700 border-slate-200';
  return (
    <span className={`inline-flex items-center rounded border px-2 py-0.5 text-xs font-medium ${cls}`}>
      {status.replace(/_/g, ' ')}
    </span>
  );
};
