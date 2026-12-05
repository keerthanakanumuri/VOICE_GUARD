export default function ComplianceBadge({ isCompliant }) {
  return isCompliant ? (
    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-green-100 text-green-800 border border-green-300">
      ✓ Compliant
    </span>
  ) : (
    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-red-100 text-red-800 border border-red-300">
      ✗ Non-Compliant
    </span>
  );
}
