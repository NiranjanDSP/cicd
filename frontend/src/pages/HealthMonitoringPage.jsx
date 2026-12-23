import { useCallback, useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { Activity, Cpu, Fuel, Gauge, Play, Thermometer } from 'lucide-react';
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import api from '../api/client';
import StatusBadge from '../components/StatusBadge';

export default function HealthMonitoringPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [equipmentList, setEquipmentList] = useState([]);
  const [selectedId, setSelectedId] = useState(id || '');
  const [detail, setDetail] = useState(null);
  const [autoSim, setAutoSim] = useState(false);
  const [simulating, setSimulating] = useState(false);

  useEffect(() => {
    api.get('/api/equipment', { params: { page_size: 100 } }).then((res) => {
      const list = res.data.items;
      setEquipmentList(list);
      if (!id && list.length > 0) {
        setSelectedId(String(list[0].id));
      }
    });
  }, [id]);

  const loadHealth = useCallback(async (eqId) => {
    if (!eqId) return;
    const res = await api.get(`/api/health-monitoring/${eqId}`);
    setDetail(res.data);
  }, []);

  useEffect(() => {
    if (selectedId) {
      loadHealth(selectedId);
    }
  }, [selectedId, loadHealth]);

  const triggerSimulation = useCallback(
    async (mode = null) => {
      if (!selectedId) return;
      setSimulating(true);
      try {
        await api.post(`/api/telemetry/simulate/${selectedId}`, {
          anomaly_mode: mode,
        });
        await loadHealth(selectedId);
      } finally {
        setSimulating(false);
      }
    },
    [selectedId, loadHealth]
  );

  useEffect(() => {
    if (!autoSim || !selectedId) return undefined;
    const timer = setInterval(() => {
      triggerSimulation(null);
    }, 8000);
    return () => clearInterval(timer);
  }, [autoSim, selectedId, triggerSimulation]);

  const chartData =
    detail?.history?.map((h) => ({
      time: new Date(h.recorded_at).toLocaleTimeString([], {
        hour: '2-digit',
        minute: '2-digit',
      }),
      temp: h.engine_temp_c,
      vibration: h.vibration_mms,
      fuel: h.fuel_level_pct,
      health: h.health_score,
    })) || [];

  const latest = detail?.latest_telemetry;
  const eq = detail?.equipment;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-semibold text-slate-900">Equipment Health Monitoring</h2>
          <p className="text-sm text-slate-500">
            Simulated IoT sensor telemetry with deterministic rule-based threshold evaluation
          </p>
        </div>

        <select
          value={selectedId}
          onChange={(e) => {
            setSelectedId(e.target.value);
            navigate(`/health-monitoring/${e.target.value}`);
          }}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white min-w-[260px]"
        >
          {equipmentList.map((item) => (
            <option key={item.id} value={item.id}>
              {item.equipment_code} &mdash; {item.name} ({item.site})
            </option>
          ))}
        </select>
      </div>

      {/* Simulated Telemetry Controls */}
      <div className="bg-white border border-slate-200 rounded-xl p-4 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-blue-50 text-blue-700 rounded-lg">
            <Cpu className="w-5 h-5" />
          </div>
          <div>
            <p className="text-sm font-semibold text-slate-900">
              Simulated Telemetry Generator
            </p>
            <p className="text-xs text-slate-500">
              Rule-based threshold evaluation (not a trained ML model). Generates synthetic sensor
              readings without physical IoT hardware.
            </p>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            disabled={simulating}
            onClick={() => triggerSimulation('normal')}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg"
          >
            <Play className="w-3.5 h-3.5" /> Simulate Normal
          </button>
          <button
            disabled={simulating}
            onClick={() => triggerSimulation('warning')}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-amber-600 hover:bg-amber-700 text-white rounded-lg"
          >
            <Play className="w-3.5 h-3.5" /> Simulate Warning
          </button>
          <button
            disabled={simulating}
            onClick={() => triggerSimulation('critical')}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-rose-600 hover:bg-rose-700 text-white rounded-lg"
          >
            <Play className="w-3.5 h-3.5" /> Simulate Critical
          </button>
          <label className="inline-flex items-center gap-2 ml-2 text-xs text-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={autoSim}
              onChange={(e) => setAutoSim(e.target.checked)}
              className="rounded border-slate-300"
            />
            Auto-stream (8s)
          </label>
        </div>
      </div>

      {eq && latest && (
        <>
          {/* Sensor Cards */}
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
            <div className="bg-white border border-slate-200 rounded-xl p-4">
              <div className="flex items-center justify-between text-slate-500 text-xs">
                <span>Engine Temp</span>
                <Thermometer className="w-4 h-4" />
              </div>
              <p className="text-2xl font-semibold mt-1">{latest.engine_temp_c} °C</p>
              <p className="text-xs text-slate-400 mt-1">
                Warn &ge; {detail.thresholds.engine_temp_warning_c}°C
              </p>
            </div>
            <div className="bg-white border border-slate-200 rounded-xl p-4">
              <div className="flex items-center justify-between text-slate-500 text-xs">
                <span>Vibration Level</span>
                <Activity className="w-4 h-4" />
              </div>
              <p className="text-2xl font-semibold mt-1">{latest.vibration_mms} mm/s</p>
              <p className="text-xs text-slate-400 mt-1">
                Warn &ge; {detail.thresholds.vibration_warning_mms} mm/s
              </p>
            </div>
            <div className="bg-white border border-slate-200 rounded-xl p-4">
              <div className="flex items-center justify-between text-slate-500 text-xs">
                <span>Fuel Level</span>
                <Fuel className="w-4 h-4" />
              </div>
              <p className="text-2xl font-semibold mt-1">{latest.fuel_level_pct}%</p>
              <p className="text-xs text-slate-400 mt-1">
                Low &le; {detail.thresholds.fuel_low_warning_pct}%
              </p>
            </div>
            <div className="bg-white border border-slate-200 rounded-xl p-4">
              <div className="flex items-center justify-between text-slate-500 text-xs">
                <span>Operating Hours</span>
                <Gauge className="w-4 h-4" />
              </div>
              <p className="text-2xl font-semibold mt-1">{latest.operating_hours} h</p>
              <p className="text-xs text-slate-400 mt-1">Site: {eq.site}</p>
            </div>
            <div className="bg-white border border-slate-200 rounded-xl p-4">
              <div className="flex items-center justify-between text-slate-500 text-xs">
                <span>Health Score</span>
                <StatusBadge value={latest.evaluation_status} />
              </div>
              <p className="text-2xl font-semibold mt-1 text-blue-700">
                {latest.health_score} / 100
              </p>
              <p className="text-xs text-slate-400 mt-1">Rule-based score</p>
            </div>
          </div>

          {/* Rule warnings */}
          {detail.rule_warnings.length > 0 && (
            <div className="bg-amber-50 border border-amber-200 rounded-xl p-4">
              <h3 className="text-sm font-semibold text-amber-900 mb-1">
                Active Threshold Warnings
              </h3>
              <ul className="list-disc list-inside text-xs text-amber-800 space-y-1">
                {detail.rule_warnings.map((w) => (
                  <li key={w}>{w}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white border border-slate-200 rounded-xl p-5">
              <h3 className="text-sm font-semibold text-slate-800 mb-4">
                Engine Temperature (°C) &amp; Vibration (mm/s)
              </h3>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="time" tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Legend />
                    <Line
                      type="monotone"
                      dataKey="temp"
                      name="Engine Temp (°C)"
                      stroke="#ef4444"
                      strokeWidth={2}
                    />
                    <Line
                      type="monotone"
                      dataKey="vibration"
                      name="Vibration (mm/s)"
                      stroke="#2563eb"
                      strokeWidth={2}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="bg-white border border-slate-200 rounded-xl p-5">
              <h3 className="text-sm font-semibold text-slate-800 mb-4">
                Health Score &amp; Fuel Level (%)
              </h3>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="time" tick={{ fontSize: 11 }} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Legend />
                    <Line
                      type="monotone"
                      dataKey="health"
                      name="Health Score"
                      stroke="#10b981"
                      strokeWidth={2}
                    />
                    <Line
                      type="monotone"
                      dataKey="fuel"
                      name="Fuel Level (%)"
                      stroke="#f59e0b"
                      strokeWidth={2}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
