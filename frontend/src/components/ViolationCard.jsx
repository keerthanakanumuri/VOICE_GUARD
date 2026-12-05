import RiskBadge from './RiskBadge';

export default function ViolationCard({ violation }) {
  return (
    <div className="bg-white border border-slate-200 rounded-lg p-4 shadow-sm">
      <div className="flex items-center justify-between mb-2">
        <span className="text-xs font-mono text-indigo-600 font-semibold">{violation.rule_id}</span>
        <RiskBadge level={violation.severity} />
      </div>
      <p className="text-sm font-medium text-slate-800 mb-1">{violation.rule_name}</p>
      <p className="text-xs text-slate-500 italic">&ldquo;{violation.evidence}&rdquo;</p>
    </div>
  );
}
