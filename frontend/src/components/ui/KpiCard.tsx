import React from 'react';

export const KpiCard: React.FC<{
  label: string;
  value: string | number;
  subtext?: string;
  icon?: React.ReactNode;
  accent?: 'blue' | 'emerald' | 'amber' | 'red' | 'slate';
}> = ({ label, value, subtext, icon, accent = 'slate' }) => {
  const borderMap = {
    blue: 'border-l-blue-600',
    emerald: 'border-l-emerald-600',
    amber: 'border-l-amber-500',
    red: 'border-l-red-600',
    slate: 'border-l-slate-600',
  };

  return (
    <div className={`erp-card border-l-4 ${borderMap[accent]} p-3.5`}>
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
          <p className="mt-1 text-xl font-semibold text-slate-900 tabular-nums">{value}</p>
          {subtext && <p className="mt-0.5 text-xs text-slate-500">{subtext}</p>}
        </div>
        {icon && <div className="rounded bg-slate-100 p-2 text-slate-600">{icon}</div>}
      </div>
    </div>
  );
};
