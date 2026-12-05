import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { getMetrics, getAuditRecords } from '../api/voiceguard';
import ComplianceBadge from '../components/ComplianceBadge';
import RiskBadge from '../components/RiskBadge';

const RISK_COLORS = { low: '#22c55e', medium: '#eab308', high: '#f97316', critical: '#ef4444' };

function StatCard({ label, value, sub }) {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
      <p className="text-xs text-slate-500 uppercase tracking-wider">{label}</p>
      <p className="text-3xl font-bold text-slate-800 mt-1">{value}</p>
      {sub && <p className="text-xs text-slate-400 mt-1">{sub}</p>}
    </div>
  );
}

export default function Dashboard() {
  const [metrics, setMetrics] = useState(null);
  const [recentCalls, setRecentCalls] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    getMetrics()
      .then((res) => setMetrics(res.data))
      .catch((err) => setError(err.message));
    getAuditRecords(5, 0)
      .then((res) => setRecentCalls(res.data.records || []))
      .catch(() => {});
  }, []);

  if (error) return <div className="p-8 text-red-600">Error loading metrics: {error}</div>;
  if (!metrics) return <div className="p-8 text-slate-500">Loading...</div>;

  const pieData = Object.entries(metrics.risk_distribution).map(([name, value]) => ({ name, value }));

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold text-slate-800 mb-6">Dashboard</h1>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4 mb-8">
        <StatCard label="Total Calls" value={metrics.total_calls} />
        <StatCard label="Compliant" value={metrics.compliant_calls} />
        <StatCard label="Non-Compliant" value={metrics.non_compliant_calls} />
        <StatCard label="Critical Violations" value={metrics.critical_violations} />
        <StatCard label="Avg Risk Score" value={metrics.average_risk_score} sub="out of 100" />
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
          <h2 className="text-sm font-semibold text-slate-700 mb-4">Risk Distribution</h2>
          {pieData.length === 0 ? (
            <p className="text-sm text-slate-400 text-center py-8">No data yet</p>
          ) : (
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label>
                  {pieData.map((entry) => (
                    <Cell key={entry.name} fill={RISK_COLORS[entry.name] || '#94a3b8'} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          )}
        </div>
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
          <h2 className="text-sm font-semibold text-slate-700 mb-4">Recent Calls</h2>
          {recentCalls.length === 0 ? (
            <p className="text-sm text-slate-400 text-center py-8">No calls analyzed yet</p>
          ) : (
            <table className="w-full text-sm">
              <thead><tr className="text-left text-xs text-slate-500 border-b border-slate-100">
                <th className="pb-2 font-medium">Call ID</th>
                <th className="pb-2 font-medium">Compliance</th>
                <th className="pb-2 font-medium">Risk</th>
              </tr></thead>
              <tbody>
                {recentCalls.map((r) => (
                  <tr key={r.call_id} className="border-b border-slate-50 hover:bg-slate-50">
                    <td className="py-2">
                      <Link to={`/audit/${r.call_id}`} className="text-indigo-600 hover:underline font-mono text-xs">{r.call_id}</Link>
                    </td>
                    <td className="py-2"><ComplianceBadge isCompliant={r.compliance.is_compliant} /></td>
                    <td className="py-2"><RiskBadge level={r.risk.risk_level} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  );
}
