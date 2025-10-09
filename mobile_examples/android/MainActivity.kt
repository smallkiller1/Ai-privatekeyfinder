package com.bitcrack.randomiser

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import com.bitcrack.randomiser.api.BitCrackRepository
import com.bitcrack.randomiser.api.Worker
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            BitCrackTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    BitCrackApp()
                }
            }
        }
    }
}

@Composable
fun BitCrackApp() {
    val viewModel: MainViewModel = viewModel()
    var showLogin by remember { mutableStateOf(true) }
    
    if (showLogin) {
        LoginScreen(
            onLoginSuccess = { 
                showLogin = false
                viewModel.loadWorkers()
            }
        )
    } else {
        WorkerListScreen(viewModel)
    }
}

@Composable
fun LoginScreen(onLoginSuccess: () -> Unit) {
    val repository = remember { BitCrackRepository() }
    var username by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var isLoading by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Text(
            text = "BitCrack Randomiser",
            style = MaterialTheme.typography.headlineMedium,
            color = MaterialTheme.colorScheme.primary
        )
        
        Spacer(modifier = Modifier.height(32.dp))
        
        OutlinedTextField(
            value = username,
            onValueChange = { username = it },
            label = { Text("Username") },
            modifier = Modifier.fillMaxWidth()
        )
        
        Spacer(modifier = Modifier.height(16.dp))
        
        OutlinedTextField(
            value = password,
            onValueChange = { password = it },
            label = { Text("Password") },
            modifier = Modifier.fillMaxWidth()
        )
        
        Spacer(modifier = Modifier.height(24.dp))
        
        Button(
            onClick = {
                scope.launch {
                    isLoading = true
                    error = null
                    
                    val result = repository.login(username, password)
                    
                    isLoading = false
                    
                    result.onSuccess { response ->
                        // Save token securely (use EncryptedSharedPreferences in production)
                        onLoginSuccess()
                    }.onFailure { e ->
                        error = e.message ?: "Login failed"
                    }
                }
            },
            modifier = Modifier.fillMaxWidth(),
            enabled = !isLoading && username.isNotBlank() && password.isNotBlank()
        ) {
            if (isLoading) {
                CircularProgressIndicator(
                    modifier = Modifier.size(24.dp),
                    color = MaterialTheme.colorScheme.onPrimary
                )
            } else {
                Text("Login")
            }
        }
        
        error?.let {
            Spacer(modifier = Modifier.height(16.dp))
            Text(
                text = it,
                color = MaterialTheme.colorScheme.error
            )
        }
    }
}

@Composable
fun WorkerListScreen(viewModel: MainViewModel) {
    val workers by viewModel.workers.collectAsState()
    val isLoading by viewModel.isLoading.collectAsState()
    
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp)
    ) {
        Text(
            text = "Workers",
            style = MaterialTheme.typography.headlineMedium
        )
        
        Spacer(modifier = Modifier.height(16.dp))
        
        if (isLoading && workers.isEmpty()) {
            Box(
                modifier = Modifier.fillMaxSize(),
                contentAlignment = Alignment.Center
            ) {
                CircularProgressIndicator()
            }
        } else {
            LazyColumn {
                items(workers) { worker ->
                    WorkerCard(worker, viewModel)
                }
            }
        }
    }
}

@Composable
fun WorkerCard(worker: Worker, viewModel: MainViewModel) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 8.dp)
    ) {
        Column(
            modifier = Modifier.padding(16.dp)
        ) {
            Text(
                text = worker.worker_name,
                style = MaterialTheme.typography.titleMedium
            )
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Text("Status: ${worker.status}")
            Text("Puzzle: #${worker.puzzle_number}")
            Text("Hash Rate: ${formatHashRate(worker.hash_rate)}")
            Text("Progress: ${String.format("%.2f", worker.progress)}%")
            
            Spacer(modifier = Modifier.height(8.dp))
            
            Row {
                Button(
                    onClick = { viewModel.controlWorker(worker.worker_id, "start") },
                    enabled = worker.status != "running"
                ) {
                    Text("Start")
                }
                
                Spacer(modifier = Modifier.width(8.dp))
                
                Button(
                    onClick = { viewModel.controlWorker(worker.worker_id, "stop") },
                    enabled = worker.status == "running"
                ) {
                    Text("Stop")
                }
            }
        }
    }
}

fun formatHashRate(hashRate: Long): String {
    return when {
        hashRate >= 1_000_000_000 -> "${hashRate / 1_000_000_000} GH/s"
        hashRate >= 1_000_000 -> "${hashRate / 1_000_000} MH/s"
        hashRate >= 1_000 -> "${hashRate / 1_000} KH/s"
        else -> "$hashRate H/s"
    }
}

class MainViewModel : ViewModel() {
    
    private val repository = BitCrackRepository()
    private val _workers = MutableStateFlow<List<Worker>>(emptyList())
    val workers: StateFlow<List<Worker>> = _workers
    
    private val _isLoading = MutableStateFlow(false)
    val isLoading: StateFlow<Boolean> = _isLoading
    
    private var token: String = "" // Load from secure storage in production
    
    fun loadWorkers() {
        viewModelScope.launch {
            _isLoading.value = true
            
            while (true) {
                val result = repository.getWorkers(token)
                result.onSuccess { workers ->
                    _workers.value = workers
                }
                
                delay(5000) // Refresh every 5 seconds
            }
        }
    }
    
    fun controlWorker(workerId: String, action: String) {
        viewModelScope.launch {
            repository.controlWorker(token, workerId, action)
            // Reload workers after action
            delay(1000)
            val result = repository.getWorkers(token)
            result.onSuccess { workers ->
                _workers.value = workers
            }
        }
    }
}

@Composable
fun BitCrackTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = darkColorScheme(
            primary = Color(0xFFF7931A), // Bitcoin Orange
            secondary = Color(0xFF4A4A4A)
        ),
        content = content
    )
}
