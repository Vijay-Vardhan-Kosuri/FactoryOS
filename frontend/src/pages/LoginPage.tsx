import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useNavigate } from 'react-router-dom';
import { Factory, Lock, Mail, AlertCircle } from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';

const loginSchema = z.object({
  email: z.string().email('Enter a valid corporate email address'),
  password: z.string().min(6, 'Password must be at least 6 characters'),
});

type LoginFormValues = z.infer<typeof loginSchema>;

const DEMO_ACCOUNTS = [
  { label: 'Super Admin', email: 'admin@factoryos.local', pass: 'FactoryOS@Admin2026!' },
  { label: 'Production Manager', email: 'production_manager@factoryos.local', pass: 'FactoryOS@Demo2026!' },
  { label: 'Procurement Manager', email: 'procurement_manager@factoryos.local', pass: 'FactoryOS@Demo2026!' },
  { label: 'QA Manager', email: 'qa_manager@factoryos.local', pass: 'FactoryOS@Demo2026!' },
  { label: 'Maintenance Manager', email: 'maintenance_manager@factoryos.local', pass: 'FactoryOS@Demo2026!' },
  { label: 'Dispatch Manager', email: 'dispatch_manager@factoryos.local', pass: 'FactoryOS@Demo2026!' },
];

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [serverError, setServerError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
  });

  const onSubmit = async (values: LoginFormValues) => {
    setServerError(null);
    try {
      await login(values.email, values.password);
      navigate('/dashboard');
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { error?: string } } })?.response?.data?.error ||
        'Authentication failed. Please check your credentials.';
      setServerError(msg);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-100 px-4 py-10">
      <div className="w-full max-w-md erp-card p-6 sm:p-8">
        <div className="flex items-center gap-3 mb-6">
          <div className="flex h-10 w-10 items-center justify-center rounded bg-blue-700 text-white">
            <Factory className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-slate-900">FactoryOS</h1>
            <p className="text-xs text-slate-500">Enterprise Manufacturing ERP Platform</p>
          </div>
        </div>

        {serverError && (
          <div className="mb-4 flex items-start gap-2 rounded border border-red-200 bg-red-50 p-3 text-xs text-red-700">
            <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />
            <span>{serverError}</span>
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Corporate Email</label>
            <div className="relative">
              <Mail className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-slate-400" />
              <input
                type="email"
                {...register('email')}
                placeholder="admin@factoryos.local"
                className="erp-input pl-8"
              />
            </div>
            {errors.email && <p className="mt-1 text-xs text-red-600">{errors.email.message}</p>}
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Password</label>
            <div className="relative">
              <Lock className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-slate-400" />
              <input
                type="password"
                {...register('password')}
                placeholder="Enter password"
                className="erp-input pl-8"
              />
            </div>
            {errors.password && <p className="mt-1 text-xs text-red-600">{errors.password.message}</p>}
          </div>

          <button type="submit" disabled={isSubmitting} className="erp-btn-primary w-full py-2">
            {isSubmitting ? 'Signing in...' : 'Sign In to FactoryOS'}
          </button>
        </form>

        <div className="mt-6 border-t border-slate-200 pt-4">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-2">
            Development Demo Accounts
          </p>
          <div className="grid grid-cols-2 gap-1.5">
            {DEMO_ACCOUNTS.map((acc) => (
              <button
                key={acc.email}
                type="button"
                onClick={() => {
                  setValue('email', acc.email);
                  setValue('password', acc.pass);
                }}
                className="rounded border border-slate-200 bg-slate-50 px-2 py-1 text-left text-[11px] text-slate-700 hover:bg-slate-100 truncate"
              >
                {acc.label}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
