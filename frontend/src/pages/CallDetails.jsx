import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getAuditRecord } from '../api/voiceguard';
import ComplianceBadge from '../components/ComplianceBadge';
import RiskBadge from '../components/RiskBadge';
import ViolationCard from '../components/ViolationCard';

export default function CallDetails() {
  const { callId } = useParams();
  const [record, setRecord] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    getAuditRecord(callId)
      .then((res) => setRecord(res.data))
      .catch((err) => setError(err.message));
  }, [callId]);

  if (error) return (
    <div className="p-8">
      <div className="text-red-600 mb-4">{error}</div>
      <Link to="/audit" className="text-indigo-600 hover:underline text-sm">← Back to Audit History</Link>
    </div>
  );
  if (!record) return <div className="p-8 text-slate-500">Loading...</div>;

  return (
    <div className="p-8 max-w-3xl">
      <div className="mb-4">
        <Link to="/audit" className="text-indigo-600 hover:underline text-sm">← Back to Audit History</Link>
      </div>
      <h1 className="text-2xl font-bold text-slate-800 mb-6">Call Details: <span className="font-mono">{record.call_id}</span></h1>
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm mb-4 grid grid-cols-2 gap-4 text-sm">
        <div><p className="text-xs text-slate-500">Audit ID</p><p className="font-mono text-xs text-slate-700">{record.audit_id}</p></div>
        <div><p className="text-xs text-slate-500">Timestamp</p><p className="text-slate-700">{new Date(record.timestamp).toLocaleString()}</p></div>
        <div><p className="text-xs text-slate-500">Compliance</p><ComplianceBadge isCompliant={record.compliance.is_compliant} /></div>
        <div><p className="text-xs text-slate-500">Risk</p><div className="flex items-center gap-2 mt-0.5"><span className="text-xl font-bold text-slate-800">{record.risk.risk_score}</span><RiskBadge level={record.risk.risk_level} /></div></div>
      </div>
      {record.compliance.invariant_errors?.length > 0 && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
          <p className="text-xs font-semibold text-red-700 mb-1">Invariant Errors</p>
          {record.compliance.invariant_errors.map((e) => (
            <p key={e} className="text-xs text-red-600 font-mono">{e}</p>
          ))}
        </div>
      )}
      <div className="mb-4">
        <h3 className="text-sm font-semibold text-slate-700 mb-2">Violations ({record.violations.length})</h3>
        {record.violations.length === 0 ? (
          <p className="text-sm text-slate-400">No violations detected.</p>
        ) : (
          <div className="space-y-3">
            {record.violations.map((v, i) => <ViolationCard key={i} violation={v} />)}
          </div>
        )}
      </div>
      {record.transcript && (
        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-700 mb-2">Transcript</h3>
          <p className="text-sm text-slate-600 font-mono whitespace-pre-wrap">{record.transcript}</p>
        </div>
      )}
    </div>
  );
}
