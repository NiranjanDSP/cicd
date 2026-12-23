import { useEffect, useState } from 'react';
import { Database, Server, ShieldCheck } from 'lucide-react';
import api from '../api/client';
import StatusBadge from '../components/StatusBadge';

export default function SystemInfoPage() {
  const [info, setInfo] = useState(null);

  useEffect(() => {
    api.get('/api/system/info').then((res) => setInfo(res.data));
  }, []);

  if (!info) {
    return <div className="text-sm text-slate-500">Loading system diagnostics...</div>;
  }

  const rows = [
    { label: 'Application Name', value: info.application },
    { label: 'Application Version', value: info.version },
    { label: 'Deployment Version', value: info.deployment_version },
    { label: 'Environment', value: info.environment },
    { label: 'Build SHA', value: info.build_sha },
    { label: 'Database Dialect', value: info.database_dialect },
    { label: 'Backend Uptime', value: `${info.uptime_seconds}s` },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-semibold text-slate-900">System Information</h2>
        <p className="text-sm text-slate-500">
          Runtime diagnostics, database connectivity, and deployment metadata
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white border border-slate-200 rounded-xl p-5 flex items-center justify-between">
          <div>
            <p className="text-xs text-slate-500">Backend Health</p>
            <p className="text-lg font-semibold mt-1 capitalize">{info.backend_health}</p>
          </div>
          <Server className="w-6 h-6 text-blue-600" />
        </div>
        <div className="bg-white border border-slate-200 rounded-xl p-5 flex items-center justify-between">
          <div>
            <p className="text-xs text-slate-500">Database Connection</p>
            <p className="text-lg font-semibold mt-1 capitalize">{info.database_status}</p>
          </div>
          <Database className="w-6 h-6 text-emerald-600" />
        </div>
        <div className="bg-white border border-slate-200 rounded-xl p-5 flex items-center justify-between">
          <div>
            <p className="text-xs text-slate-500">Environment Mode</p>
            <div className="mt-1">
              <StatusBadge value={info.environment} />
            </div>
          </div>
          <ShieldCheck className="w-6 h-6 text-slate-700" />
        </div>
      </div>

      <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
        <table className="w-full text-sm">
          <tbody className="divide-y divide-slate-200">
            {rows.map((r) => (
              <tr key={r.label}>
                <td className="px-6 py-3 font-medium text-slate-600 w-64">{r.label}</td>
                <td className="px-6 py-3 font-mono text-slate-900">{r.value}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
