import React from 'react';
import { Navigate } from 'react-router-dom';
import { ShieldAlert } from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';

export const ProtectedRoute: React.FC<{
  children: React.ReactNode;
  permission?: string;
}> = ({ children, permission }) => {
  const { isAuthenticated, isLoading, hasPermission } = useAuth();

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center bg-slate-50">
        <div className="text-sm font-medium text-slate-600">Loading FactoryOS session...</div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (permission && !hasPermission(permission)) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <ShieldAlert className="h-12 w-12 text-red-500 mb-3" />
        <h2 className="text-lg font-semibold text-slate-900">Access Denied</h2>
        <p className="text-sm text-slate-600 mt-1">
          You do not have the required permission (<code className="bg-slate-100 px-1.5 py-0.5 rounded">{permission}</code>) to view this module.
        </p>
      </div>
    );
  }

  return <>{children}</>;
};

export const RequirePermission: React.FC<{
  code: string;
  children: React.ReactNode;
  fallback?: React.ReactNode;
}> = ({ code, children, fallback = null }) => {
  const { hasPermission } = useAuth();
  if (!hasPermission(code)) return <>{fallback}</>;
  return <>{children}</>;
};
