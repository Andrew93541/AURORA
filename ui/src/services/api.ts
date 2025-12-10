/**
 * API Service for communicating with AURORA backend
 */
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';
const WS_URL = 'ws://localhost:8000/ws';

// Axios instance
const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Types
export interface Task {
    id: string;
    command: string;
    intent?: string;
    status: 'pending' | 'processing' | 'completed' | 'failed' | 'cancelled';
    steps: any[];
    created_at: string;
    result?: any;
}

export interface AgentStatus {
    agent_type: string;
    enabled: boolean;
    total_executions: number;
    successful_executions: number;
    average_execution_time_ms: number;
}

export interface SystemMetrics {
    cpu_percent: number;
    memory_percent: number;
    memory_used_gb: number;
    memory_total_gb: number;
    disk_percent: number;
    disk_used_gb: number;
    disk_total_gb: number;
    uptime_seconds: number;
}

// Task API
export const taskAPI = {
    create: async (command: string): Promise<Task> => {
        const response = await api.post('/tasks', { command });
        return response.data;
    },

    get: async (taskId: string): Promise<Task> => {
        const response = await api.get(`/tasks/${taskId}`);
        return response.data;
    },

    list: async (limit = 50, skip = 0): Promise<Task[]> => {
        const response = await api.get('/tasks', { params: { limit, skip } });
        return response.data;
    },

    cancel: async (taskId: string): Promise<void> => {
        await api.delete(`/tasks/${taskId}`);
    },
};

// Agent API
export const agentAPI = {
    getStatus: async (): Promise<AgentStatus[]> => {
        const response = await api.get('/agents/status');
        return response.data;
    },

    getLogs: async (agentName: string, limit = 50): Promise<any[]> => {
        const response = await api.get(`/agents/${agentName}/logs`, { params: { limit } });
        return response.data;
    },
};

// System API
export const systemAPI = {
    health: async (): Promise<any> => {
        const response = await api.get('/system/health');
        return response.data;
    },

    metrics: async (): Promise<SystemMetrics> => {
        const response = await api.get('/system/metrics');
        return response.data;
    },

    config: async (): Promise<any> => {
        const response = await api.get('/system/config');
        return response.data;
    },
};

// WebSocket connection
export class WebSocketClient {
    private ws: WebSocket | null = null;
    private reconnectAttempts = 0;
    private maxReconnectAttempts = 5;
    private reconnectDelay = 3000;
    private messageHandlers: ((data: any) => void)[] = [];

    connect() {
        try {
            this.ws = new WebSocket(WS_URL);

            this.ws.onopen = () => {
                console.log('WebSocket connected');
                this.reconnectAttempts = 0;
            };

            this.ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    this.messageHandlers.forEach(handler => handler(data));
                } catch (error) {
                    console.error('Error parsing WebSocket message:', error);
                }
            };

            this.ws.onerror = (error) => {
                console.error('WebSocket error:', error);
            };

            this.ws.onclose = () => {
                console.log('WebSocket disconnected');
                this.attemptReconnect();
            };
        } catch (error) {
            console.error('Error connecting to WebSocket:', error);
            this.attemptReconnect();
        }
    }

    private attemptReconnect() {
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++;
            console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`);
            setTimeout(() => this.connect(), this.reconnectDelay);
        }
    }

    onMessage(handler: (data: any) => void) {
        this.messageHandlers.push(handler);
    }

    send(data: any) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify(data));
        }
    }

    disconnect() {
        if (this.ws) {
            this.ws.close();
            this.ws = null;
        }
    }
}

export const wsClient = new WebSocketClient();
