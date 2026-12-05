import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { getAuditRecords } from '../api/voiceguard';
import ComplianceBadge from '../components/ComplianceBadge';
import RiskBadge from '../components/RiskBadge';

const PAGE_SIZE = 20;

export default function AuditHistory() {
  const [records, setRecords] = useState([]);
  const [total, setTotal] = useState(0);
  const [offset, setOffset] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    setLoading(true);
    getAuditRecords(PAGE_SIZE, offset)
      .then((res) => {
        setRecords(res.data.records || []);
        setTotal(res.data.total_count || 0);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [offset]);

  const totalPages = Math.ceil(total / PAGE_SIZE);
  const currentPage = Math.floor(offset / PAGE_SIZE) + 1;

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold text-slate-800 mb-6">Audit History</h1>
      {error && <div className="text-red-600 mb-4 text-sm">{error}</div>}
      <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 border-b border-slate-200">
            <tr>
              {['Call ID', 'Timestamp', 'Compliance', 'Risk Score', 'Risk Level', 'Actions'].map((h) => (
                <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {loading && (
              <tr><td colSpan={6} className="px-4 py-8 text-center text-slate-400">Loading...</td></tr>
            )}
            {!loading && records.length === 0 && (
              <tr><td colSpan={6} className="px-4 py-8 text-center text-slate-400">No audit records yet. Analyze a call to get started.</td></tr>
            )}
            {!loading && records.map((r) => (
              <tr key={r.audit_id} className="hover:bg-slate-50">
                <td className="px-4 py-3 font-mono text-xs text-slate-700">{r.call_id}</td>
                <td className="px-4 py-3 text-xs text-slate-500">{new Date(r.timestamp).toLocaleString()}</td>
                <td className="px-4 py-3"><ComplianceBadge isCompliant={r.compliance.is_compliant} /></td>
                <td className="px-4 py-3 text-sm font-semibold text-slate-700">{r.risk.risk_score}</td>
                <td className="px-4 py-3"><RiskBadge level={r.risk.risk_level} /></td>
                <td className="px-4 py-3">
                  <Link to={`/audit/${r.call_id}`} className="text-indigo-600 hover:underline text-xs font-medium">View Details</Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        <div className="px-4 py-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
          <span>Showing {total === 0 ? 0 : offset + 1}–{Math.min(offset + PAGE_SIZE, total)} of {total}</span>
          <div className="flex gap-2">
            <button
              disabled={offset === 0}
              onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))}
              className="px-3 py-1 rounded border border-slate-200 disabled:opacity-40 hover:bg-slate-50"
            >Prev</button>
            <span className="px-2 py-1">{currentPage} / {totalPages || 1}</span>
            <button
              disabled={offset + PAGE_SIZE >= total}
              onClick={() => setOffset(offset + PAGE_SIZE)}
              className="px-3 py-1 rounded border border-slate-200 disabled:opacity-40 hover:bg-slate-50"
            >Next</button>
          </div>
        </div>
      </div>
    </div>
  );
}
