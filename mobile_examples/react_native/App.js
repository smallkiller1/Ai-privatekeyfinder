import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  FlatList,
  ActivityIndicator,
  StyleSheet,
  SafeAreaView,
} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { authAPI, workerAPI, BitCrackWebSocket } from './BitCrackAPI';

export default function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [token, setToken] = useState(null);
  
  useEffect(() => {
    checkAuth();
  }, []);
  
  const checkAuth = async () => {
    const savedToken = await AsyncStorage.getItem('authToken');
    if (savedToken) {
      setToken(savedToken);
      setIsLoggedIn(true);
    }
  };
  
  return (
    <SafeAreaView style={styles.container}>
      {isLoggedIn ? (
        <WorkerListScreen token={token} />
      ) : (
        <LoginScreen onLoginSuccess={async (authToken) => {
          await AsyncStorage.setItem('authToken', authToken);
          setToken(authToken);
          setIsLoggedIn(true);
        }} />
      )}
    </SafeAreaView>
  );
}

function LoginScreen({ onLoginSuccess }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  
  const handleLogin = async () => {
    setLoading(true);
    setError('');
    
    try {
      const response = await authAPI.login(username, password);
      
      if (response.success) {
        onLoginSuccess(response.token);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <View style={styles.loginContainer}>
      <Text style={styles.title}>BitCrack Randomiser</Text>
      
      <TextInput
        style={styles.input}
        placeholder="Username"
        value={username}
        onChangeText={setUsername}
        autoCapitalize="none"
      />
      
      <TextInput
        style={styles.input}
        placeholder="Password"
        value={password}
        onChangeText={setPassword}
        secureTextEntry
      />
      
      <TouchableOpacity
        style={[styles.button, loading && styles.buttonDisabled]}
        onPress={handleLogin}
        disabled={loading || !username || !password}
      >
        {loading ? (
          <ActivityIndicator color="#fff" />
        ) : (
          <Text style={styles.buttonText}>Login</Text>
        )}
      </TouchableOpacity>
      
      {error ? <Text style={styles.errorText}>{error}</Text> : null}
    </View>
  );
}

function WorkerListScreen({ token }) {
  const [workers, setWorkers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  
  useEffect(() => {
    loadWorkers();
    
    // Setup WebSocket for real-time updates
    const ws = new BitCrackWebSocket(token);
    ws.connect((data) => {
      if (data.type === 'worker_update') {
        setWorkers(data.data);
      }
    });
    
    return () => ws.disconnect();
  }, []);
  
  const loadWorkers = async () => {
    try {
      const data = await workerAPI.getWorkers(token);
      setWorkers(data);
    } catch (err) {
      console.error('Error loading workers:', err);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };
  
  const controlWorker = async (workerId, action) => {
    try {
      await workerAPI.controlWorker(token, workerId, action);
      await loadWorkers();
    } catch (err) {
      console.error('Error controlling worker:', err);
    }
  };
  
  const renderWorker = ({ item }) => (
    <View style={styles.workerCard}>
      <Text style={styles.workerName}>{item.worker_name}</Text>
      
      <View style={styles.workerInfo}>
        <Text>Status: <Text style={styles[`status${item.status}`]}>{item.status}</Text></Text>
        <Text>Puzzle: #{item.puzzle_number}</Text>
        <Text>Hash Rate: {formatHashRate(item.hash_rate)}</Text>
        <Text>Progress: {item.progress.toFixed(2)}%</Text>
      </View>
      
      <View style={styles.workerActions}>
        <TouchableOpacity
          style={[styles.actionButton, item.status === 'running' && styles.actionButtonDisabled]}
          onPress={() => controlWorker(item.worker_id, 'start')}
          disabled={item.status === 'running'}
        >
          <Text style={styles.actionButtonText}>Start</Text>
        </TouchableOpacity>
        
        <TouchableOpacity
          style={[styles.actionButton, item.status !== 'running' && styles.actionButtonDisabled]}
          onPress={() => controlWorker(item.worker_id, 'stop')}
          disabled={item.status !== 'running'}
        >
          <Text style={styles.actionButtonText}>Stop</Text>
        </TouchableOpacity>
        
        <TouchableOpacity
          style={[styles.actionButton, item.status !== 'running' && styles.actionButtonDisabled]}
          onPress={() => controlWorker(item.worker_id, 'pause')}
          disabled={item.status !== 'running'}
        >
          <Text style={styles.actionButtonText}>Pause</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
  
  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#F7931A" />
      </View>
    );
  }
  
  return (
    <View style={styles.container}>
      <Text style={styles.header}>Workers</Text>
      
      <FlatList
        data={workers}
        renderItem={renderWorker}
        keyExtractor={(item) => item.worker_id}
        refreshing={refreshing}
        onRefresh={() => {
          setRefreshing(true);
          loadWorkers();
        }}
        contentContainerStyle={styles.listContainer}
      />
    </View>
  );
}

function formatHashRate(hashRate) {
  if (hashRate >= 1_000_000_000) {
    return `${(hashRate / 1_000_000_000).toFixed(1)} GH/s`;
  } else if (hashRate >= 1_000_000) {
    return `${(hashRate / 1_000_000).toFixed(1)} MH/s`;
  } else if (hashRate >= 1_000) {
    return `${(hashRate / 1_000).toFixed(1)} KH/s`;
  } else {
    return `${hashRate} H/s`;
  }
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#1a1a1a',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#1a1a1a',
  },
  loginContainer: {
    flex: 1,
    justifyContent: 'center',
    padding: 20,
    backgroundColor: '#1a1a1a',
  },
  title: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#F7931A',
    textAlign: 'center',
    marginBottom: 40,
  },
  header: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
    padding: 20,
  },
  input: {
    backgroundColor: '#2a2a2a',
    color: '#fff',
    padding: 15,
    borderRadius: 8,
    marginBottom: 15,
    fontSize: 16,
  },
  button: {
    backgroundColor: '#F7931A',
    padding: 15,
    borderRadius: 8,
    alignItems: 'center',
    marginTop: 10,
  },
  buttonDisabled: {
    backgroundColor: '#666',
  },
  buttonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  errorText: {
    color: '#ff4444',
    textAlign: 'center',
    marginTop: 15,
  },
  listContainer: {
    padding: 16,
  },
  workerCard: {
    backgroundColor: '#2a2a2a',
    borderRadius: 8,
    padding: 16,
    marginBottom: 16,
  },
  workerName: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 12,
  },
  workerInfo: {
    marginBottom: 12,
  },
  statusrunning: {
    color: '#4CAF50',
    fontWeight: 'bold',
  },
  statuspaused: {
    color: '#FF9800',
    fontWeight: 'bold',
  },
  statusstopped: {
    color: '#f44336',
    fontWeight: 'bold',
  },
  workerActions: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginTop: 8,
  },
  actionButton: {
    backgroundColor: '#F7931A',
    paddingVertical: 8,
    paddingHorizontal: 16,
    borderRadius: 6,
    flex: 1,
    marginHorizontal: 4,
  },
  actionButtonDisabled: {
    backgroundColor: '#444',
  },
  actionButtonText: {
    color: '#fff',
    textAlign: 'center',
    fontWeight: '600',
  },
});
