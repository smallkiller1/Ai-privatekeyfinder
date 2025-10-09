import axios from 'axios';

const BASE_URL = 'https://your-domain.com/api';

// Create axios instance
const api = axios.create({
  baseURL: BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add token
api.interceptors.request.use(
  (config) => {
    // Get token from storage (AsyncStorage in React Native)
    // const token = await AsyncStorage.getItem('authToken');
    // if (token) {
    //   config.headers.Authorization = `Bearer ${token}`;
    // }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle token expiration
      // Clear token and redirect to login
    }
    return Promise.reject(error);
  }
);

// Authentication
export const authAPI = {
  login: async (username, password) => {
    const response = await api.post('/auth/login', { username, password });
    return response.data;
  },
  
  register: async (username, email, password) => {
    const response = await api.post('/auth/register', { username, email, password });
    return response.data;
  },
};

// Workers
export const workerAPI = {
  getWorkers: async (token) => {
    const response = await api.get('/workers/list', {
      headers: { Authorization: `Bearer ${token}` }
    });
    return response.data.workers;
  },
  
  createWorker: async (token, workerData) => {
    const response = await api.post('/workers/create', workerData, {
      headers: { Authorization: `Bearer ${token}` }
    });
    return response.data;
  },
  
  controlWorker: async (token, workerId, action) => {
    const response = await api.post('/workers/control', 
      { worker_id: workerId, action },
      { headers: { Authorization: `Bearer ${token}` } }
    );
    return response.data;
  },
  
  getWorkerStatus: async (token, workerId) => {
    const response = await api.get(`/workers/${workerId}/status`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    return response.data.status;
  },
};

// Vanity Search
export const vanityAPI = {
  startSearch: async (token, prefix, puzzleNumber = null, caseSensitive = false) => {
    const response = await api.post('/vanity/search', 
      { prefix, puzzle_number: puzzleNumber, case_sensitive: caseSensitive },
      { headers: { Authorization: `Bearer ${token}` } }
    );
    return response.data;
  },
  
  getResults: async (token, searchId) => {
    const response = await api.get(`/vanity/results/${searchId}`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    return response.data.results;
  },
};

// Statistics
export const statsAPI = {
  getPoolStats: async () => {
    const response = await api.get('/stats/pool');
    return response.data.stats;
  },
  
  getUserStats: async (token) => {
    const response = await api.get('/stats/user', {
      headers: { Authorization: `Bearer ${token}` }
    });
    return response.data;
  },
  
  getLeaderboard: async (limit = 50) => {
    const response = await api.get(`/leaderboard?limit=${limit}`);
    return response.data.leaderboard;
  },
};

// WebSocket Connection
export class BitCrackWebSocket {
  constructor(token) {
    this.token = token;
    this.ws = null;
    this.onUpdate = null;
  }
  
  connect(onUpdate) {
    this.onUpdate = onUpdate;
    this.ws = new WebSocket(`wss://your-domain.com/ws/updates/${this.token}`);
    
    this.ws.onopen = () => {
      console.log('WebSocket connected');
    };
    
    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (this.onUpdate) {
        this.onUpdate(data);
      }
    };
    
    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };
    
    this.ws.onclose = () => {
      console.log('WebSocket disconnected');
      // Auto-reconnect after 5 seconds
      setTimeout(() => this.connect(onUpdate), 5000);
    };
  }
  
  disconnect() {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }
}

export default api;
