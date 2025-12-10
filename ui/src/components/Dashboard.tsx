import { useState, useEffect } from 'react'
import { Send, Cpu, HardDrive, Activity as ActivityIcon, Clock, CheckCircle, XCircle } from 'lucide-react'
import { taskAPI, agentAPI, systemAPI, Task, AgentStatus, SystemMetrics } from '../services/api'

export default function Dashboard() {
    const [command, setCommand] = useState('')
    const [loading, setLoading] = useState(false)
    const [recentTasks, setRecentTasks] = useState<Task[]>([])
    const [agentStatus, setAgentStatus] = useState<AgentStatus[]>([])
    const [systemMetrics, setSystemMetrics] = useState<SystemMetrics | null>(null)

    useEffect(() => {
        loadData()
        const interval = setInterval(loadData, 5000) // Refresh every 5 seconds
        return () => clearInterval(interval)
    }, [])

    const loadData = async () => {
        try {
            const [tasks, agents, metrics] = await Promise.all([
                taskAPI.list(10),
                agentAPI.getStatus(),
                systemAPI.metrics(),
            ])
            setRecentTasks(tasks)
            setAgentStatus(agents)
            setSystemMetrics(metrics)
        } catch (error) {
            console.error('Error loading data:', error)
        }
    }

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault()
        if (!command.trim()) return

        setLoading(true)
        try {
            await taskAPI.create(command)
            setCommand('')
            loadData() // Refresh data
        } catch (error) {
            console.error('Error creating task:', error)
        } finally {
            setLoading(false)
        }
    }

    const getStatusIcon = (status: string) => {
        switch (status) {
            case 'completed':
                return <CheckCircle className="w-5 h-5 text-green-500" />
            case 'failed':
                return <XCircle className="w-5 h-5 text-red-500" />
            case 'processing':
                return <ActivityIcon className="w-5 h-5 text-aurora-primary animate-pulse" />
            default:
                return <Clock className="w-5 h-5 text-aurora-gray-400" />
        }
    }

    return (
        <div className="h-full overflow-y-auto">
            <div className="p-8 max-w-7xl mx-auto space-y-8">
                {/* Header */}
                <div>
                    <h1 className="text-4xl font-bold mb-2">Welcome to AURORA</h1>
                    <p className="text-aurora-gray-400">Your sentient desktop operating system layer</p>
                </div>

                {/* Command Input */}
                <div className="glass rounded-2xl p-6 glow-cyan">
                    <h2 className="text-xl font-semibold mb-4">What can I help you with?</h2>
                    <form onSubmit={handleSubmit} className="flex gap-3">
                        <input
                            type="text"
                            value={command}
                            onChange={(e) => setCommand(e.target.value)}
                            placeholder="e.g., Organize my downloads folder by type"
                            className="flex-1 bg-aurora-gray-900 border border-aurora-gray-700 rounded-lg px-4 py-3 focus:outline-none focus:border-aurora-primary transition-colors"
                            disabled={loading}
                        />
                        <button
                            type="submit"
                            disabled={loading || !command.trim()}
                            className="bg-gradient-to-r from-aurora-primary to-aurora-secondary px-6 py-3 rounded-lg font-medium hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                        >
                            {loading ? (
                                <>
                                    <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                                    Processing...
                                </>
                            ) : (
                                <>
                                    <Send className="w-5 h-5" />
                                    Execute
                                </>
                            )}
                        </button>
                    </form>
                </div>

                {/* System Metrics */}
                {systemMetrics && (
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div className="glass rounded-xl p-6">
                            <div className="flex items-center gap-3 mb-3">
                                <div className="w-10 h-10 rounded-lg bg-blue-500/20 flex items-center justify-center">
                                    <Cpu className="w-5 h-5 text-blue-400" />
                                </div>
                                <div>
                                    <p className="text-sm text-aurora-gray-400">CPU Usage</p>
                                    <p className="text-2xl font-bold">{systemMetrics.cpu_percent.toFixed(1)}%</p>
                                </div>
                            </div>
                            <div className="w-full bg-aurora-gray-800 rounded-full h-2">
                                <div
                                    className="bg-gradient-to-r from-blue-500 to-blue-400 h-2 rounded-full transition-all"
                                    style={{ width: `${systemMetrics.cpu_percent}%` }}
                                />
                            </div>
                        </div>

                        <div className="glass rounded-xl p-6">
                            <div className="flex items-center gap-3 mb-3">
                                <div className="w-10 h-10 rounded-lg bg-purple-500/20 flex items-center justify-center">
                                    <ActivityIcon className="w-5 h-5 text-purple-400" />
                                </div>
                                <div>
                                    <p className="text-sm text-aurora-gray-400">Memory</p>
                                    <p className="text-2xl font-bold">{systemMetrics.memory_percent.toFixed(1)}%</p>
                                </div>
                            </div>
                            <div className="w-full bg-aurora-gray-800 rounded-full h-2">
                                <div
                                    className="bg-gradient-to-r from-purple-500 to-purple-400 h-2 rounded-full transition-all"
                                    style={{ width: `${systemMetrics.memory_percent}%` }}
                                />
                            </div>
                            <p className="text-xs text-aurora-gray-500 mt-2">
                                {systemMetrics.memory_used_gb.toFixed(1)} / {systemMetrics.memory_total_gb.toFixed(1)} GB
                            </p>
                        </div>

                        <div className="glass rounded-xl p-6">
                            <div className="flex items-center gap-3 mb-3">
                                <div className="w-10 h-10 rounded-lg bg-green-500/20 flex items-center justify-center">
                                    <HardDrive className="w-5 h-5 text-green-400" />
                                </div>
                                <div>
                                    <p className="text-sm text-aurora-gray-400">Disk</p>
                                    <p className="text-2xl font-bold">{systemMetrics.disk_percent.toFixed(1)}%</p>
                                </div>
                            </div>
                            <div className="w-full bg-aurora-gray-800 rounded-full h-2">
                                <div
                                    className="bg-gradient-to-r from-green-500 to-green-400 h-2 rounded-full transition-all"
                                    style={{ width: `${systemMetrics.disk_percent}%` }}
                                />
                            </div>
                            <p className="text-xs text-aurora-gray-500 mt-2">
                                {systemMetrics.disk_used_gb.toFixed(1)} / {systemMetrics.disk_total_gb.toFixed(1)} GB
                            </p>
                        </div>
                    </div>
                )}

                {/* Agent Status */}
                <div className="glass rounded-xl p-6">
                    <h2 className="text-xl font-semibold mb-4">Agent Status</h2>
                    <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
                        {agentStatus.map((agent) => (
                            <div key={agent.agent_type} className="bg-aurora-gray-900 rounded-lg p-4">
                                <div className="flex items-center gap-2 mb-2">
                                    <div className="w-2 h-2 bg-green-500 rounded-full" />
                                    <p className="font-medium capitalize">{agent.agent_type}</p>
                                </div>
                                <p className="text-sm text-aurora-gray-400">
                                    {agent.successful_executions}/{agent.total_executions} successful
                                </p>
                                <p className="text-xs text-aurora-gray-500 mt-1">
                                    Avg: {agent.average_execution_time_ms.toFixed(0)}ms
                                </p>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Recent Tasks */}
                <div className="glass rounded-xl p-6">
                    <h2 className="text-xl font-semibold mb-4">Recent Tasks</h2>
                    <div className="space-y-3">
                        {recentTasks.length === 0 ? (
                            <p className="text-aurora-gray-400 text-center py-8">No tasks yet. Try executing a command above!</p>
                        ) : (
                            recentTasks.map((task) => (
                                <div key={task.id} className="bg-aurora-gray-900 rounded-lg p-4 hover:bg-aurora-gray-800 transition-colors">
                                    <div className="flex items-start justify-between">
                                        <div className="flex-1">
                                            <div className="flex items-center gap-2 mb-1">
                                                {getStatusIcon(task.status)}
                                                <p className="font-medium">{task.command}</p>
                                            </div>
                                            {task.intent && (
                                                <p className="text-sm text-aurora-gray-400">Intent: <code>{task.intent}</code></p>
                                            )}
                                        </div>
                                        <span className={`px-3 py-1 rounded-full text-xs font-medium ${task.status === 'completed' ? 'bg-green-500/20 text-green-400' :
                                                task.status === 'failed' ? 'bg-red-500/20 text-red-400' :
                                                    task.status === 'processing' ? 'bg-aurora-primary/20 text-aurora-primary' :
                                                        'bg-aurora-gray-700 text-aurora-gray-400'
                                            }`}>
                                            {task.status}
                                        </span>
                                    </div>
                                    <p className="text-xs text-aurora-gray-500 mt-2">
                                        {new Date(task.created_at).toLocaleString()}
                                    </p>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            </div>
        </div>
    )
}
