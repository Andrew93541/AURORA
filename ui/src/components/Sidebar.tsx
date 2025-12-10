import { Link, useLocation } from 'react-router-dom'
import { Home, Activity, Settings, Zap } from 'lucide-react'

export default function Sidebar() {
    const location = useLocation()

    const navItems = [
        { path: '/', icon: Home, label: 'Dashboard' },
        { path: '/timeline', icon: Activity, label: 'Timeline' },
        { path: '/settings', icon: Settings, label: 'Settings' },
    ]

    return (
        <aside className="w-64 bg-aurora-dark border-r border-aurora-gray-800 flex flex-col">
            {/* Logo */}
            <div className="p-6 border-b border-aurora-gray-800">
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-aurora-primary to-aurora-secondary flex items-center justify-center glow-cyan">
                        <Zap className="w-6 h-6 text-white" />
                    </div>
                    <div>
                        <h1 className="text-xl font-bold">AURORA</h1>
                        <p className="text-xs text-aurora-gray-400">Sentient OS</p>
                    </div>
                </div>
            </div>

            {/* Navigation */}
            <nav className="flex-1 p-4">
                <ul className="space-y-2">
                    {navItems.map((item) => {
                        const Icon = item.icon
                        const isActive = location.pathname === item.path

                        return (
                            <li key={item.path}>
                                <Link
                                    to={item.path}
                                    className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-all ${isActive
                                            ? 'bg-aurora-primary/20 text-aurora-primary border border-aurora-primary/30'
                                            : 'text-aurora-gray-400 hover:bg-aurora-gray-800 hover:text-white'
                                        }`}
                                >
                                    <Icon className="w-5 h-5" />
                                    <span className="font-medium">{item.label}</span>
                                </Link>
                            </li>
                        )
                    })}
                </ul>
            </nav>

            {/* Footer */}
            <div className="p-4 border-t border-aurora-gray-800">
                <div className="glass rounded-lg p-3">
                    <p className="text-xs text-aurora-gray-400 mb-1">System Status</p>
                    <div className="flex items-center gap-2">
                        <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
                        <span className="text-sm font-medium">Operational</span>
                    </div>
                </div>
            </div>
        </aside>
    )
}
