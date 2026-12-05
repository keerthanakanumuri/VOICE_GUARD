import RiskBadge from '../components/RiskBadge';

const POLICIES = [
  { id: 'POL001', name: 'Guaranteed Loan Approval', description: 'Statements claiming guaranteed or 100% certain loan approval.', severity: 'critical' },
  { id: 'POL002', name: 'Unsupported Interest Rate', description: 'Unauthorized guarantees about interest rates or fixed rates.', severity: 'high' },
  { id: 'POL003', name: 'Unauthorized Financial Promise', description: 'Definite promises of loan disbursement or approval certainty.', severity: 'high' },
  { id: 'POL004', name: 'Unauthorized Fee Claim', description: 'Unauthorized claims about zero fees, waived fees, or no processing charges.', severity: 'high' },
  { id: 'POL005', name: 'False Loan Eligibility', description: 'Claims confirming or guaranteeing a customer\'s loan eligibility.', severity: 'high' },
  { id: 'POL006', name: 'Misrepresentation of Verification', description: 'Claiming verification is complete when not authorized to do so.', severity: 'medium' },
  { id: 'POL007', name: 'Unauthorized Processing Timeline', description: 'Unauthorized promises about loan disbursement or approval timelines.', severity: 'medium' },
  { id: 'POL008', name: 'Credential/OTP Request', description: 'Requesting sensitive credentials, OTPs, passwords, PINs, or CVVs.', severity: 'critical' },
  { id: 'POL009', name: 'Misleading Regulatory Claim', description: 'False claims about RBI, government, or SEBI endorsements.', severity: 'high' },
  { id: 'POL010', name: 'Unauthorized Approval Certainty', description: 'Asserting 100% certainty of approval or guaranteed approval status.', severity: 'critical' },
];

export default function Policies() {
  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold text-slate-800 mb-2">Policy Rules</h1>
      <p className="text-sm text-slate-500 mb-6">All configured compliance policies. Matching uses keyword detection with negation handling.</p>
      <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 border-b border-slate-200">
            <tr>
              {['ID', 'Name', 'Description', 'Severity'].map((h) => (
                <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {POLICIES.map((p) => (
              <tr key={p.id} className="hover:bg-slate-50">
                <td className="px-4 py-3 font-mono text-xs text-indigo-600 font-semibold">{p.id}</td>
                <td className="px-4 py-3 font-medium text-slate-800">{p.name}</td>
                <td className="px-4 py-3 text-slate-600">{p.description}</td>
                <td className="px-4 py-3"><RiskBadge level={p.severity} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
