import { useState, useEffect } from 'react'
import { ArrowRight, CheckCircle, Circle } from 'lucide-react'
import { taskAPI, Task } from '../services/api'

export default function TaskTimeline() {
    const [tasks, setTasks] = useState<Task[]>([])
    const [selectedTask, setSelectedTask] = useState<Task | null>(null)

    useEffect(() => {
        loadTasks()
    }, [])

    const loadTasks = async () => {
        try {
            const data = await taskAPI.list(20)
            setTasks(data)
            if (data.length > 0 && !selectedTask) {
                setSelectedTask(data[0])
            }
        } catch (error) {
            console.error('Error loading tasks:', error)
        }
    }

    const agentFlow = ['Perception', 'Planner', 'Executor', 'Evaluator', 'Trainer']

    return (
        <div className="h-full overflow-y-auto">
            <div className="p-8 max-w-7xl mx-auto space-y-8">
                <div>
                    <h1 className="text-4xl font-bold mb-2">Task Timeline</h1>
                    <p className="text-aurora-gray-400">Visualize how tasks flow through the agent system</p>
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    {/* Task List */}
                    <div className="glass rounded-xl p-6">
                        <h2 className="text-xl font-semibold mb-4">Tasks</h2>
                        <div className="space-y-2 max-h-[600px] overflow-y-auto">
                            {tasks.map((task) => (
                                <button
                                    key={task.id}
                                    onClick={() => setSelectedTask(task)}
                                    className={`w-full text-left p-3 rounded-lg transition-all ${selectedTask?.id === task.id
                                            ? 'bg-aurora-primary/20 border border-aurora-primary/30'
                                            : 'bg-aurora-gray-900 hover:bg-aurora-gray-800'
                                        }`}
                                >
                                    <p className="font-medium truncate">{task.command}</p>
                                    <div className="flex items-center justify-between mt-1">
                                        <span className="text-xs text-aurora-gray-400">{task.intent || 'Unknown'}</span>
                                        <span className={`text-xs px-2 py-0.5 rounded ${task.status === 'completed' ? 'bg-green-500/20 text-green-400' :
                                                task.status === 'failed' ? 'bg-red-500/20 text-red-400' :
                                                    'bg-aurora-primary/20 text-aurora-primary'
                                            }`}>
                                            {task.status}
                                        </span>
                                    </div>
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Agent Flow Visualization */}
                    <div className="lg:col-span-2 glass rounded-xl p-6">
                        <h2 className="text-xl font-semibold mb-6">Agent Flow</h2>

                        {selectedTask ? (
                            <div className="space-y-6">
                                {/* Task Info */}
                                <div className="bg-aurora-gray-900 rounded-lg p-4">
                                    <p className="text-sm text-aurora-gray-400 mb-1">Command</p>
                                    <p className="font-medium">{selectedTask.command}</p>
                                    {selectedTask.intent && (
                                        <p className="text-sm text-aurora-gray-400 mt-2">
                                            Intent: <code className="text-aurora-primary">{selectedTask.intent}</code>
                                        </p>
                                    )}
                                </div>

                                {/* Agent Pipeline */}
                                <div className="space-y-4">
                                    {agentFlow.map((agent, index) => {
                                        const isCompleted = selectedTask.status === 'completed' ||
                                            selectedTask.status === 'failed'
                                        const isActive = selectedTask.status === 'processing' && index === 2 // Executor

                                        return (
                                            <div key={agent}>
                                                <div className={`flex items-center gap-4 p-4 rounded-lg transition-all ${isActive ? 'bg-aurora-primary/10 border border-aurora-primary/30 glow-cyan' :
                                                        isCompleted ? 'bg-aurora-gray-900' :
                                                            'bg-aurora-gray-900 opacity-50'
                                                    }`}>
                                                    <div className={`w-10 h-10 rounded-full flex items-center justify-center ${isCompleted ? 'bg-green-500/20' :
                                                            isActive ? 'bg-aurora-primary/20' :
                                                                'bg-aurora-gray-800'
                                                        }`}>
                                                        {isCompleted ? (
                                                            <CheckCircle className="w-5 h-5 text-green-400" />
                                                        ) : (
                                                            <Circle className={`w-5 h-5 ${isActive ? 'text-aurora-primary animate-pulse' : 'text-aurora-gray-600'}`} />
                                                        )}
                                                    </div>
                                                    <div className="flex-1">
                                                        <p className="font-medium">{agent} Agent</p>
                                                        <p className="text-sm text-aurora-gray-400">
                                                            {agent === 'Perception' && 'Classifying intent and extracting slots'}
                                                            {agent === 'Planner' && 'Generating execution plan'}
                                                            {agent === 'Executor' && 'Executing task steps'}
                                                            {agent === 'Evaluator' && 'Evaluating results and calculating reward'}
                                                            {agent === 'Trainer' && 'Learning from execution'}
                                                        </p>
                                                    </div>
                                                    {isActive && (
                                                        <div className="w-5 h-5 border-2 border-aurora-primary border-t-transparent rounded-full animate-spin" />
                                                    )}
                                                </div>

                                                {index < agentFlow.length - 1 && (
                                                    <div className="flex justify-center py-2">
                                                        <ArrowRight className={`w-5 h-5 ${isCompleted ? 'text-green-400' : 'text-aurora-gray-600'}`} />
                                                    </div>
                                                )}
                                            </div>
                                        )
                                    })}
                                </div>

                                {/* Result */}
                                {selectedTask.result && (
                                    <div className="bg-aurora-gray-900 rounded-lg p-4">
                                        <p className="text-sm text-aurora-gray-400 mb-2">Result</p>
                                        <div className="space-y-2">
                                            <p className="text-sm">
                                                Success: <span className={selectedTask.result.success ? 'text-green-400' : 'text-red-400'}>
                                                    {selectedTask.result.success ? 'Yes' : 'No'}
                                                </span>
                                            </p>
                                            {selectedTask.result.reward !== undefined && (
                                                <p className="text-sm">
                                                    Reward: <span className="text-aurora-primary">{(selectedTask.result.reward * 100).toFixed(0)}%</span>
                                                </p>
                                            )}
                                            {selectedTask.result.evaluation?.feedback && (
                                                <p className="text-sm text-aurora-gray-400 mt-2">
                                                    {selectedTask.result.evaluation.feedback}
                                                </p>
                                            )}
                                        </div>
                                    </div>
                                )}
                            </div>
                        ) : (
                            <div className="text-center py-12 text-aurora-gray-400">
                                <p>Select a task to view its flow through the agent system</p>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    )
}
