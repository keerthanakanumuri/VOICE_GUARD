import { useState } from 'react';
import { analyzeCall } from '../api/voiceguard';
import ComplianceBadge from '../components/ComplianceBadge';
import RiskBadge from '../components/RiskBadge';
import ViolationCard from '../components/ViolationCard';

export default function Analyze() {
  const [callId, setCallId] = useState('');
  const [transcript, setTranscript] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await analyzeCall(callId.trim(), transcript.trim());
      setResult(res.data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const riskColor = {
    critical: 'text-red-600', high: 'text-orange-500',
    medium: 'text-yellow-600', low: 'text-green-600'
  };

  return (
    <div className="p-8 max-w-3xl">
      <h1 className="text-2xl font-bold text-slate-800 mb-6">Analyze Transcript</h1>
      <form onSubmit={handleSubmit} className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm mb-6">
        <div className="mb-4">
          <label className="block text-sm font-medium text-slate-700 mb-1">Call ID</label>
          <input
            type="text"
            value={callId}
            onChange={(e) => setCallId(e.target.value)}
            required
            placeholder="e.g. CALL-001"
            className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
        <div className="mb-4">
          <label className="block text-sm font-medium text-slate-700 mb-1">Transcript</label>
          <textarea
            value={transcript}
            onChange={(e) => setTranscript(e.target.value)}
            required
            rows={8}
            placeholder="Paste the voice agent transcript here..."
            className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-indigo-500 resize-y"
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="bg-indigo-600 hover:bg-indigo-700 disabled:opacity-60 text-white font-medium text-sm px-5 py-2 rounded-lg transition-colors flex items-center gap-2"
        >
          {loading && <span className="animate-spin inline-block w-4 h-4 border-2 border-white border-t-transparent rounded-full" />}
          {loading ? 'Analyzing...' : 'Analyze'}
        </button>
      </form>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 rounded-lg px-4 py-3 text-sm mb-4">
          {error}
        </div>
      )}

      {result && (
        <div className="space-y-4">
          <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm flex items-center gap-6">
            <div>
              <p className="text-xs text-slate-500 uppercase tracking-wider mb-1">Compliance</p>
              <ComplianceBadge isCompliant={result.compliance.is_compliant} />
            </div>
            <div>
              <p className="text-xs text-slate-500 uppercase tracking-wider mb-1">Risk Score</p>
              <span className={`text-3xl font-bold ${riskColor[result.risk.risk_level] || 'text-slate-800'}`}>
                {result.risk.risk_score}
              </span>
            </div>
            <div>
              <p className="text-xs text-slate-500 uppercase tracking-wider mb-1">Risk Level</p>
              <RiskBadge level={result.risk.risk_level} />
            </div>
            <div className="ml-auto text-right">
              <p className="text-xs text-slate-500">Audit ID</p>
              <p className="text-xs font-mono text-slate-600">{result.audit_id}</p>
            </div>
          </div>

          {result.compliance.invariant_errors?.length > 0 && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <p className="text-xs font-semibold text-red-700 mb-1">Invariant Errors</p>
              {result.compliance.invariant_errors.map((e) => (
                <p key={e} className="text-xs text-red-600 font-mono">{e}</p>
              ))}
            </div>
          )}

          <div>
            <h3 className="text-sm font-semibold text-slate-700 mb-2">Violations ({result.violations.length})</h3>
            {result.violations.length === 0 ? (
              <p className="text-sm text-slate-400">No violations detected.</p>
            ) : (
              <div className="space-y-3">
                {result.violations.map((v, i) => <ViolationCard key={i} violation={v} />)}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
