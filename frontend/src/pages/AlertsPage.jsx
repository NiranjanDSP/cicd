import { useCallback, useEffect, useState } from 'react';
import { Check, CheckCheck } from 'lucide-react';
import api from '../api/client';
import StatusBadge from '../components/StatusBadge';

export default function AlertsPage() {
  const [alerts, setAlerts] = useState([]);
  const [severity, setSeverity] = useState('');
  const [status, setStatus] = useState('');

  const fetchAlerts = useCallback(async () => {
    const params = {};
    if (severity) params.severity = severity;
    if (status) params.status = status;
    const res = await api.get('/api/alerts', { params });
    setAlerts(res.data);
  }, [severity, status]);

  useEffect(() => {
    fetchAlerts();
  }, [fetchAlerts]);

  const handleAcknowledge = async (id) => {
    await api.post(`/api/alerts/${id}/acknowledge`);
    fetchAlerts();
  };

  const handleResolve = async (id) => {
    await api.post(`/api/alerts/${id}/resolve`);
    fetchAlerts();
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-semibold text-slate-900">Alerts &amp; Notifications</h2>
        <p className="text-sm text-slate-500">
          Automated alerts generated from simulated telemetry thresholds and overdue maintenance
        </p>
      </div>

      {/* Filters */}
      <div className="bg-white border border-slate-200 rounded-xl p-4 flex flex-wrap gap-3">
        <select
          value={severity}
          onChange={(e) => setSeverity(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
        >
          <option value="">All Severities</option>
          <option value="Critical">Critical</option>
          <option value="Warning">Warning</option>
          <option value="Info">Info</option>
        </select>
        <select
          value={status}
          onChange={(e) => setStatus(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
        >
          <option value="">All Statuses</option>
          <option value="Active">Active</option>
          <option value="Acknowledged">Acknowledged</option>
          <option value="Resolved">Resolved</option>
        </select>
      </div>

      {/* Alert List */}
      <div className="space-y-3">
        {alerts.length === 0 ? (
          <div className="bg-white border border-slate-200 rounded-xl p-8 text-center text-sm text-slate-500">
            No alerts match the selected filters.
          </div>
        ) : (
          alerts.map((a) => (
            <div
              key={a.id}
              className="bg-white border border-slate-200 rounded-xl p-5 flex flex-wrap items-center justify-between gap-4"
            >
              <div className="space-y-1 max-w-2xl">
                <div className="flex items-center gap-2">
                  <StatusBadge value={a.severity} />
                  <StatusBadge value={a.status} />
                  <span className="text-xs text-slate-500">
                    {a.equipment_code} &bull; {a.site} &bull; Source: {a.source}
                  </span>
                </div>
                <h3 className="text-sm font-semibold text-slate-900">{a.title}</h3>
                <p className="text-xs text-slate-600">{a.message}</p>
                {a.acknowledged_by && (
                  <p className="text-xs text-slate-400">
                    Acknowledged by {a.acknowledged_by}
                  </p>
                )}
              </div>

              <div className="flex items-center gap-2">
                {a.status === 'Active' && (
                  <button
                    onClick={() => handleAcknowledge(a.id)}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-amber-50 hover:bg-amber-100 text-amber-800 border border-amber-200 rounded-lg"
                  >
                    <Check className="w-3.5 h-3.5" /> Acknowledge
                  </button>
                )}
                {a.status !== 'Resolved' && (
                  <button
                    onClick={() => handleResolve(a.id)}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg"
                  >
                    <CheckCheck className="w-3.5 h-3.5" /> Resolve
                  </button>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
