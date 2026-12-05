const COLORS = {
  critical: 'bg-red-100 text-red-800 border border-red-300',
  high: 'bg-orange-100 text-orange-800 border border-orange-300',
  medium: 'bg-yellow-100 text-yellow-800 border border-yellow-300',
  low: 'bg-green-100 text-green-800 border border-green-300',
};

export default function RiskBadge({ level }) {
  const cls = COLORS[level?.toLowerCase()] || 'bg-gray-100 text-gray-800 border border-gray-300';
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${cls}`}>
      {level?.toUpperCase() || 'UNKNOWN'}
    </span>
  );
}
