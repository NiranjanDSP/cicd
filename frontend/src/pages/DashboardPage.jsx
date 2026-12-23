import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Activity,
  AlertOctagon,
  CheckCircle2,
  Gauge,
  Truck,
  Wrench,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import api from '../api/client';
import StatusBadge from '../components/StatusBadge';

const STATUS_COLORS = {
  Operational: '#10b981',
  'Under Maintenance': '#f59e0b',
  'Needs Attention': '#ef4444',
  'Out of Service': '#64748b',
};

export default function DashboardPage() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    api
      .get('/api/dashboard/summary')
      .then((res) => {
        if (active) setSummary(res.data);
      })
      .catch(() => {
        if (active) setError('Failed to load dashboard summary.');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return <div className="text-sm text-slate-500">Loading fleet dashboard...</div>;
  }
  if (error || !summary) {
    return <div className="text-sm text-rose-600">{error || 'No dashboard data available.'}</div>;
  }

  const kpis = [
    {
      label: 'Total Equipment',
      value: summary.total_equipment,
      icon: Truck,
      color: 'text-slate-700 bg-slate-100',
    },
    {
      label: 'Operational',
      value: summary.operational_equipment,
      icon: CheckCircle2,
      color: 'text-emerald-700 bg-emerald-50',
    },
    {
      label: 'Under Maintenance',
      value: summary.under_maintenance_equipment,
      icon: Wrench,
      color: 'text-amber-700 bg-amber-50',
    },
    {
      label: 'Needs Attention',
      value: summary.needs_attention_equipment,
      icon: Activity,
      color: 'text-rose-700 bg-rose-50',
    },
    {
      label: 'Critical Alerts',
      value: summary.critical_alerts_count,
      icon: AlertOctagon,
      color: 'text-rose-700 bg-rose-50',
    },
    {
      label: 'Avg. Utilization',
      value: `${summary.avg_utilization}%`,
      icon: Gauge,
      color: 'text-blue-700 bg-blue-50',
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-semibold text-slate-900">Fleet Operations Dashboard</h2>
          <p className="text-sm text-slate-500">
            Real-time overview across Chennai, Coimbatore, and Bengaluru project sites
          </p>
        </div>
        <div className="text-right">
          <span className="text-xs text-slate-500">Fleet Avg Health Score</span>
          <p className="text-xl font-semibold text-blue-700">{summary.avg_health_score} / 100</p>
        </div>
      </div>

      {/* KPI Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-4">
        {kpis.map(({ label, value, icon: Icon, color }) => (
          <div
            key={label}
            className="bg-white border border-slate-200 rounded-xl p-4 flex items-center justify-between"
          >
            <div>
              <p className="text-xs font-medium text-slate-500">{label}</p>
              <p className="text-2xl font-semibold text-slate-900 mt-1">{value}</p>
            </div>
            <div className={`p-2.5 rounded-lg ${color}`}>
              <Icon className="w-5 h-5" />
            </div>
          </div>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white border border-slate-200 rounded-xl p-5">
          <h3 className="text-sm font-semibold text-slate-800 mb-4">
            Equipment Status Distribution
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={summary.status_distribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="status" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="count" name="Units" radius={[4, 4, 0, 0]}>
                  {summary.status_distribution.map((entry) => (
                    <Cell
                      key={entry.status}
                      fill={STATUS_COLORS[entry.status] || '#2563eb'}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5">
          <h3 className="text-sm font-semibold text-slate-800 mb-4">
            Site Utilization &amp; Health Overview (%)
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={summary.site_summary}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="site" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Bar
                  dataKey="avg_utilization"
                  name="Avg Utilization %"
                  fill="#2563eb"
                  radius={[4, 4, 0, 0]}
                />
                <Bar
                  dataKey="avg_health_score"
                  name="Avg Health Score"
                  fill="#0f172a"
                  radius={[4, 4, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Site-wise Equipment Summary */}
      <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200">
          <h3 className="text-sm font-semibold text-slate-800">Site-wise Equipment Summary</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 text-slate-600 text-xs uppercase">
              <tr>
                <th className="px-5 py-3">Site</th>
                <th className="px-5 py-3">Total</th>
                <th className="px-5 py-3">Operational</th>
                <th className="px-5 py-3">Under Maintenance</th>
                <th className="px-5 py-3">Needs Attention</th>
                <th className="px-5 py-3">Avg Health</th>
                <th className="px-5 py-3">Avg Utilization</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {summary.site_summary.map((site) => (
                <tr key={site.site} className="hover:bg-slate-50">
                  <td className="px-5 py-3 font-medium text-slate-900">{site.site}</td>
                  <td className="px-5 py-3">{site.total}</td>
                  <td className="px-5 py-3 text-emerald-700 font-medium">{site.operational}</td>
                  <td className="px-5 py-3 text-amber-700 font-medium">
                    {site.under_maintenance}
                  </td>
                  <td className="px-5 py-3 text-rose-700 font-medium">
                    {site.needs_attention}
                  </td>
                  <td className="px-5 py-3">{site.avg_health_score}</td>
                  <td className="px-5 py-3">{site.avg_utilization}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Recent Maintenance & Alerts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-800">Recent Maintenance Activities</h3>
            <Link to="/maintenance" className="text-xs font-medium text-blue-600 hover:underline">
              View all
            </Link>
          </div>
          <div className="divide-y divide-slate-200">
            {summary.recent_maintenance.map((m) => (
              <div key={m.id} className="px-5 py-3 flex items-center justify-between gap-4">
                <div className="min-w-0">
                  <p className="text-sm font-medium text-slate-900 truncate">
                    {m.work_order_code} &mdash; {m.equipment_name}
                  </p>
                  <p className="text-xs text-slate-500 truncate">
                    {m.maintenance_type} &bull; {m.assigned_engineer} &bull; {m.scheduled_date}
                  </p>
                </div>
                <StatusBadge value={m.status} />
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-200 flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-800">Recent Alerts</h3>
            <Link to="/alerts" className="text-xs font-medium text-blue-600 hover:underline">
              View all
            </Link>
          </div>
          <div className="divide-y divide-slate-200">
            {summary.recent_alerts.map((a) => (
              <div key={a.id} className="px-5 py-3 flex items-center justify-between gap-4">
                <div className="min-w-0">
                  <p className="text-sm font-medium text-slate-900 truncate">{a.title}</p>
                  <p className="text-xs text-slate-500 truncate">{a.message}</p>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <StatusBadge value={a.severity} />
                  <StatusBadge value={a.status} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
