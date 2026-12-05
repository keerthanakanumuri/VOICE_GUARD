import { NavLink, Outlet } from 'react-router-dom';

const NAV_ITEMS = [
  { to: '/', label: 'Dashboard', icon: '▦' },
  { to: '/analyze', label: 'Analyze', icon: '◎' },
  { to: '/audit', label: 'Audit History', icon: '☰' },
  { to: '/policies', label: 'Policies', icon: '⚑' },
];

export default function Layout() {
  return (
    <div className="flex h-screen bg-slate-50 font-sans">
      <aside className="w-56 bg-[#0f172a] flex flex-col flex-shrink-0">
        <div className="px-6 py-5 border-b border-slate-700">
          <div className="text-white text-lg font-bold tracking-tight">🛡 VoiceGuard</div>
          <div className="text-slate-400 text-xs mt-0.5">Safety &amp; Compliance</div>
        </div>
        <nav className="flex-1 py-4 px-3 space-y-1">
          {NAV_ITEMS.map(({ to, label, icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2 rounded-md text-sm transition-colors ${
                  isActive
                    ? 'bg-indigo-600 text-white font-medium'
                    : 'text-slate-400 hover:bg-slate-800 hover:text-white'
                }`
              }
            >
              <span>{icon}</span>
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="px-6 py-4 text-xs text-slate-600 border-t border-slate-700">
          v1.0.0
        </div>
      </aside>
      <main className="flex-1 overflow-y-auto">
        <Outlet />
      </main>
    </div>
  );
}
