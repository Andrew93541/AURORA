import { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Dashboard from './components/Dashboard'
import TaskTimeline from './components/TaskTimeline'
import Sidebar from './components/Sidebar'
import { wsClient } from './services/api'

function App() {
    const [wsConnected, setWsConnected] = useState(false)

    useEffect(() => {
        // Connect to WebSocket
        wsClient.connect()

        wsClient.onMessage((data) => {
            console.log('WebSocket message:', data)
            if (data.type === 'message_bus') {
                // Handle real-time updates
                console.log('Message bus event:', data.topic, data.data)
            }
        })

        // Cleanup
        return () => {
            wsClient.disconnect()
        }
    }, [])

    return (
        <Router>
            <div className="flex h-screen bg-aurora-darker text-white overflow-hidden">
                {/* Sidebar */}
                <Sidebar />

                {/* Main Content */}
                <main className="flex-1 overflow-hidden">
                    <Routes>
                        <Route path="/" element={<Dashboard />} />
                        <Route path="/timeline" element={<TaskTimeline />} />
                    </Routes>
                </main>

                {/* WebSocket Status Indicator */}
                <div className="fixed bottom-4 right-4 flex items-center gap-2 glass px-3 py-2 rounded-lg text-xs">
                    <div className={`w-2 h-2 rounded-full ${wsConnected ? 'bg-green-500' : 'bg-red-500'} animate-pulse`} />
                    <span>{wsConnected ? 'Connected' : 'Disconnected'}</span>
                </div>
            </div>
        </Router>
    )
}

export default App
