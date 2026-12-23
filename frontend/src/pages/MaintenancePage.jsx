import { useCallback, useEffect, useState } from 'react';
import { CheckCircle, Plus, X } from 'lucide-react';
import api from '../api/client';
import StatusBadge from '../components/StatusBadge';

const PRIORITIES = ['Low', 'Medium', 'High', 'Critical'];
const STATUSES = ['Scheduled', 'In Progress', 'Completed', 'Overdue'];
const TYPES = [
  'Preventive Service',
  'Corrective Repair',
  'Hydraulic Overhaul',
  'Safety Inspection',
  'Electrical Diagnostics',
];

export default function MaintenancePage() {
  const [orders, setOrders] = useState([]);
  const [equipmentList, setEquipmentList] = useState([]);
  const [statusFilter, setStatusFilter] = useState('');
  const [priorityFilter, setPriorityFilter] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({
    equipment_id: '',
    maintenance_type: 'Preventive Service',
    description: '',
    assigned_engineer: 'Karthik Subramanian',
    priority: 'Medium',
    scheduled_date: new Date().toISOString().slice(0, 10),
  });

  const loadOrders = useCallback(async () => {
    const params = {};
    if (statusFilter) params.status = statusFilter;
    if (priorityFilter) params.priority = priorityFilter;
    const res = await api.get('/api/maintenance', { params });
    setOrders(res.data);
  }, [statusFilter, priorityFilter]);

  useEffect(() => {
    loadOrders();
  }, [loadOrders]);

  useEffect(() => {
    api.get('/api/equipment', { params: { page_size: 100 } }).then((res) => {
      setEquipmentList(res.data.items);
      if (res.data.items.length > 0) {
        setForm((prev) => ({ ...prev, equipment_id: String(res.data.items[0].id) }));
      }
    });
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    await api.post('/api/maintenance', {
      ...form,
      equipment_id: Number(form.equipment_id),
    });
    setShowModal(false);
    setForm((prev) => ({ ...prev, description: '' }));
    loadOrders();
  };

  const handleComplete = async (id) => {
    await api.post(`/api/maintenance/${id}/complete`);
    loadOrders();
  };

  const handleStart = async (id) => {
    await api.put(`/api/maintenance/${id}`, { status: 'In Progress' });
    loadOrders();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-semibold text-slate-900">Maintenance Management</h2>
          <p className="text-sm text-slate-500">
            Schedule work orders, assign engineers, and track overdue maintenance
          </p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-lg"
        >
          <Plus className="w-4 h-4" />
          New Work Order
        </button>
      </div>

      {/* Filters */}
      <div className="bg-white border border-slate-200 rounded-xl p-4 flex flex-wrap gap-3">
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
        >
          <option value="">All Statuses</option>
          {STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
        <select
          value={priorityFilter}
          onChange={(e) => setPriorityFilter(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
        >
          <option value="">All Priorities</option>
          {PRIORITIES.map((p) => (
            <option key={p} value={p}>
              {p}
            </option>
          ))}
        </select>
      </div>

      {/* Table */}
      <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 text-slate-600 text-xs uppercase">
              <tr>
                <th className="px-4 py-3">Work Order</th>
                <th className="px-4 py-3">Equipment</th>
                <th className="px-4 py-3">Type &amp; Description</th>
                <th className="px-4 py-3">Engineer</th>
                <th className="px-4 py-3">Priority</th>
                <th className="px-4 py-3">Scheduled</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {orders.map((wo) => (
                <tr key={wo.id} className={wo.is_overdue ? 'bg-rose-50/40' : 'hover:bg-slate-50'}>
                  <td className="px-4 py-3 font-mono text-xs font-semibold">
                    {wo.work_order_code}
                  </td>
                  <td className="px-4 py-3">
                    <div className="font-medium text-slate-900">{wo.equipment_code}</div>
                    <div className="text-xs text-slate-500">
                      {wo.equipment_name} ({wo.site})
                    </div>
                  </td>
                  <td className="px-4 py-3 max-w-xs">
                    <div className="font-medium text-slate-800">{wo.maintenance_type}</div>
                    <div className="text-xs text-slate-500 truncate">{wo.description}</div>
                  </td>
                  <td className="px-4 py-3">{wo.assigned_engineer}</td>
                  <td className="px-4 py-3">
                    <StatusBadge value={wo.priority} />
                  </td>
                  <td className="px-4 py-3 text-xs">
                    <div>{wo.scheduled_date}</div>
                    {wo.completion_date && (
                      <div className="text-emerald-700">Done: {wo.completion_date}</div>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge value={wo.status} />
                  </td>
                  <td className="px-4 py-3 text-right">
                    <div className="inline-flex gap-2">
                      {wo.status === 'Scheduled' || wo.status === 'Overdue' ? (
                        <button
                          onClick={() => handleStart(wo.id)}
                          className="px-2.5 py-1 text-xs bg-slate-100 hover:bg-slate-200 text-slate-700 rounded"
                        >
                          Start
                        </button>
                      ) : null}
                      {wo.status !== 'Completed' && (
                        <button
                          onClick={() => handleComplete(wo.id)}
                          className="inline-flex items-center gap-1 px-2.5 py-1 text-xs bg-emerald-600 hover:bg-emerald-700 text-white rounded"
                        >
                          <CheckCircle className="w-3.5 h-3.5" /> Complete
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Create Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-slate-900/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-xl max-w-md w-full p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold">Create Work Order</h3>
              <button onClick={() => setShowModal(false)}>
                <X className="w-5 h-5 text-slate-400" />
              </button>
            </div>
            <form onSubmit={handleCreate} className="space-y-3">
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">Equipment</label>
                <select
                  value={form.equipment_id}
                  onChange={(e) => setForm({ ...form, equipment_id: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
                >
                  {equipmentList.map((eq) => (
                    <option key={eq.id} value={eq.id}>
                      {eq.equipment_code} &mdash; {eq.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">Type</label>
                  <select
                    value={form.maintenance_type}
                    onChange={(e) => setForm({ ...form, maintenance_type: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
                  >
                    {TYPES.map((t) => (
                      <option key={t}>{t}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">Priority</label>
                  <select
                    value={form.priority}
                    onChange={(e) => setForm({ ...form, priority: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
                  >
                    {PRIORITIES.map((p) => (
                      <option key={p}>{p}</option>
                    ))}
                  </select>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">
                    Assigned Engineer
                  </label>
                  <input
                    required
                    value={form.assigned_engineer}
                    onChange={(e) => setForm({ ...form, assigned_engineer: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">
                    Scheduled Date
                  </label>
                  <input
                    type="date"
                    required
                    value={form.scheduled_date}
                    onChange={(e) => setForm({ ...form, scheduled_date: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                  />
                </div>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">
                  Description
                </label>
                <textarea
                  required
                  rows={3}
                  value={form.description}
                  onChange={(e) => setForm({ ...form, description: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                  placeholder="Describe inspection or repair scope..."
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 text-sm border border-slate-300 rounded-lg"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 text-sm bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                >
                  Create Work Order
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
