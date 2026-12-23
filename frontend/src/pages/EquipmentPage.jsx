import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Activity, Edit2, Plus, Search, Trash2, X } from 'lucide-react';
import api from '../api/client';
import StatusBadge from '../components/StatusBadge';

const SITES = ['Chennai', 'Coimbatore', 'Bengaluru'];
const CATEGORIES = [
  'Excavator',
  'Crane',
  'Generator',
  'Bulldozer',
  'Loader',
  'Concrete Mixer',
];
const STATUSES = ['Operational', 'Under Maintenance', 'Needs Attention', 'Out of Service'];

const EMPTY_FORM = {
  equipment_code: '',
  name: '',
  category: 'Excavator',
  manufacturer: '',
  model: '',
  site: 'Chennai',
  purchase_date: '2024-01-15',
  operating_hours: 0,
  status: 'Operational',
  utilization_pct: 80,
};

export default function EquipmentPage() {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [site, setSite] = useState('');
  const [category, setCategory] = useState('');
  const [status, setStatus] = useState('');

  const [showModal, setShowModal] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [deleteTarget, setDeleteTarget] = useState(null);
  const [error, setError] = useState('');

  const fetchEquipment = useCallback(async () => {
    setLoading(true);
    try {
      const params = { page_size: 100 };
      if (search) params.search = search;
      if (site) params.site = site;
      if (category) params.category = category;
      if (status) params.status = status;
      const res = await api.get('/api/equipment', { params });
      setItems(res.data.items);
      setTotal(res.data.total);
    } catch {
      setError('Failed to load equipment list.');
    } finally {
      setLoading(false);
    }
  }, [search, site, category, status]);

  useEffect(() => {
    fetchEquipment();
  }, [fetchEquipment]);

  const openCreate = () => {
    setEditing(null);
    setForm(EMPTY_FORM);
    setError('');
    setShowModal(true);
  };

  const openEdit = (eq) => {
    setEditing(eq);
    setForm({
      equipment_code: eq.equipment_code,
      name: eq.name,
      category: eq.category,
      manufacturer: eq.manufacturer,
      model: eq.model,
      site: eq.site,
      purchase_date: eq.purchase_date,
      operating_hours: eq.operating_hours,
      status: eq.status,
      utilization_pct: eq.utilization_pct,
    });
    setError('');
    setShowModal(true);
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const payload = {
        ...form,
        operating_hours: Number(form.operating_hours),
        utilization_pct: Number(form.utilization_pct),
      };
      if (editing) {
        await api.put(`/api/equipment/${editing.id}`, payload);
      } else {
        await api.post('/api/equipment', payload);
      }
      setShowModal(false);
      fetchEquipment();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save equipment.');
    }
  };

  const handleDelete = async () => {
    if (!deleteTarget) return;
    try {
      await api.delete(`/api/equipment/${deleteTarget.id}`);
      setDeleteTarget(null);
      fetchEquipment();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to delete equipment.');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-semibold text-slate-900">Equipment Fleet</h2>
          <p className="text-sm text-slate-500">
            Showing {items.length} of {total} registered construction assets
          </p>
        </div>
        <button
          onClick={openCreate}
          className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-lg transition-colors"
        >
          <Plus className="w-4 h-4" />
          Register Equipment
        </button>
      </div>

      {/* Filters */}
      <div className="bg-white border border-slate-200 rounded-xl p-4 grid grid-cols-1 md:grid-cols-4 gap-3">
        <div className="relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search ID, name, model..."
            className="w-full pl-9 pr-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
        </div>
        <select
          value={site}
          onChange={(e) => setSite(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
        >
          <option value="">All Sites</option>
          {SITES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
        >
          <option value="">All Categories</option>
          {CATEGORIES.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
        <select
          value={status}
          onChange={(e) => setStatus(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
        >
          <option value="">All Statuses</option>
          {STATUSES.map((st) => (
            <option key={st} value={st}>
              {st}
            </option>
          ))}
        </select>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-700 text-sm">
          {error}
        </div>
      )}

      {/* Table */}
      <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 text-slate-600 text-xs uppercase">
              <tr>
                <th className="px-4 py-3">Equipment ID</th>
                <th className="px-4 py-3">Name &amp; Model</th>
                <th className="px-4 py-3">Category</th>
                <th className="px-4 py-3">Site</th>
                <th className="px-4 py-3">Hours</th>
                <th className="px-4 py-3">Health</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Next Service</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {loading ? (
                <tr>
                  <td colSpan={9} className="px-4 py-6 text-center text-slate-500">
                    Loading equipment...
                  </td>
                </tr>
              ) : items.length === 0 ? (
                <tr>
                  <td colSpan={9} className="px-4 py-6 text-center text-slate-500">
                    No equipment matches the selected filters.
                  </td>
                </tr>
              ) : (
                items.map((eq) => (
                  <tr key={eq.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3 font-mono text-xs font-semibold text-slate-800">
                      {eq.equipment_code}
                    </td>
                    <td className="px-4 py-3">
                      <div className="font-medium text-slate-900">{eq.name}</div>
                      <div className="text-xs text-slate-500">
                        {eq.manufacturer} &bull; {eq.model}
                      </div>
                    </td>
                    <td className="px-4 py-3">{eq.category}</td>
                    <td className="px-4 py-3">{eq.site}</td>
                    <td className="px-4 py-3">{eq.operating_hours.toFixed(1)}h</td>
                    <td className="px-4 py-3 font-medium">{eq.health_score}</td>
                    <td className="px-4 py-3">
                      <StatusBadge value={eq.status} />
                    </td>
                    <td className="px-4 py-3 text-xs text-slate-600">
                      {eq.next_maintenance_date || '—'}
                    </td>
                    <td className="px-4 py-3 text-right">
                      <div className="inline-flex items-center gap-2">
                        <Link
                          to={`/health-monitoring/${eq.id}`}
                          title="Health & Telemetry"
                          className="p-1.5 text-blue-600 hover:bg-blue-50 rounded"
                        >
                          <Activity className="w-4 h-4" />
                        </Link>
                        <button
                          onClick={() => openEdit(eq)}
                          title="Edit"
                          className="p-1.5 text-slate-600 hover:bg-slate-100 rounded"
                        >
                          <Edit2 className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => setDeleteTarget(eq)}
                          title="Delete"
                          className="p-1.5 text-rose-600 hover:bg-rose-50 rounded"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Create/Edit Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-slate-900/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-xl max-w-lg w-full p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold">
                {editing ? 'Edit Equipment' : 'Register Equipment'}
              </h3>
              <button onClick={() => setShowModal(false)}>
                <X className="w-5 h-5 text-slate-400" />
              </button>
            </div>
            <form onSubmit={handleSave} className="space-y-3">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">
                    Equipment Code
                  </label>
                  <input
                    required
                    disabled={Boolean(editing)}
                    value={form.equipment_code}
                    onChange={(e) => setForm({ ...form, equipment_code: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm disabled:bg-slate-100"
                    placeholder="EQ-CHN-011"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">
                    Equipment Name
                  </label>
                  <input
                    required
                    value={form.name}
                    onChange={(e) => setForm({ ...form, name: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">
                    Category
                  </label>
                  <select
                    value={form.category}
                    onChange={(e) => setForm({ ...form, category: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
                  >
                    {CATEGORIES.map((c) => (
                      <option key={c}>{c}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">Site</label>
                  <select
                    value={form.site}
                    onChange={(e) => setForm({ ...form, site: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
                  >
                    {SITES.map((s) => (
                      <option key={s}>{s}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">
                    Manufacturer
                  </label>
                  <input
                    required
                    value={form.manufacturer}
                    onChange={(e) => setForm({ ...form, manufacturer: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">Model</label>
                  <input
                    required
                    value={form.model}
                    onChange={(e) => setForm({ ...form, model: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">
                    Operating Hours
                  </label>
                  <input
                    type="number"
                    step="0.1"
                    value={form.operating_hours}
                    onChange={(e) => setForm({ ...form, operating_hours: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-600 mb-1">Status</label>
                  <select
                    value={form.status}
                    onChange={(e) => setForm({ ...form, status: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
                  >
                    {STATUSES.map((st) => (
                      <option key={st}>{st}</option>
                    ))}
                  </select>
                </div>
              </div>
              <div className="flex justify-end gap-2 pt-3">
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
                  Save Equipment
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      {deleteTarget && (
        <div className="fixed inset-0 bg-slate-900/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-xl max-w-sm w-full p-6 space-y-4">
            <h3 className="text-lg font-semibold text-slate-900">Confirm Deletion</h3>
            <p className="text-sm text-slate-600">
              Delete <strong>{deleteTarget.equipment_code}</strong> ({deleteTarget.name})? This
              removes associated telemetry, maintenance records, and alerts.
            </p>
            <div className="flex justify-end gap-2">
              <button
                onClick={() => setDeleteTarget(null)}
                className="px-4 py-2 text-sm border border-slate-300 rounded-lg"
              >
                Cancel
              </button>
              <button
                onClick={handleDelete}
                className="px-4 py-2 text-sm bg-rose-600 text-white rounded-lg hover:bg-rose-700"
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
