import SwiftUI

struct ContentView: View {
    @StateObject private var viewModel = BitCrackViewModel()
    
    var body: some View {
        if viewModel.isLoggedIn {
            WorkerListView(viewModel: viewModel)
        } else {
            LoginView(viewModel: viewModel)
        }
    }
}

struct LoginView: View {
    @ObservedObject var viewModel: BitCrackViewModel
    @State private var username = ""
    @State private var password = ""
    @State private var isLoading = false
    @State private var errorMessage: String?
    
    var body: some View {
        VStack(spacing: 20) {
            Text("BitCrack Randomiser")
                .font(.largeTitle)
                .foregroundColor(Color(red: 0.97, green: 0.58, blue: 0.10)) // Bitcoin Orange
            
            TextField("Username", text: $username)
                .textFieldStyle(RoundedBorderTextFieldStyle())
                .autocapitalization(.none)
            
            SecureField("Password", text: $password)
                .textFieldStyle(RoundedBorderTextFieldStyle())
            
            Button(action: {
                Task {
                    isLoading = true
                    errorMessage = nil
                    
                    do {
                        try await viewModel.login(username: username, password: password)
                    } catch {
                        errorMessage = error.localizedDescription
                    }
                    
                    isLoading = false
                }
            }) {
                if isLoading {
                    ProgressView()
                        .progressViewStyle(CircularProgressViewStyle(tint: .white))
                } else {
                    Text("Login")
                        .foregroundColor(.white)
                }
            }
            .frame(maxWidth: .infinity)
            .padding()
            .background(Color(red: 0.97, green: 0.58, blue: 0.10))
            .cornerRadius(10)
            .disabled(isLoading || username.isEmpty || password.isEmpty)
            
            if let error = errorMessage {
                Text(error)
                    .foregroundColor(.red)
                    .font(.caption)
            }
        }
        .padding()
    }
}

struct WorkerListView: View {
    @ObservedObject var viewModel: BitCrackViewModel
    
    var body: some View {
        NavigationView {
            List(viewModel.workers) { worker in
                WorkerRow(worker: worker, viewModel: viewModel)
            }
            .navigationTitle("Workers")
            .refreshable {
                await viewModel.loadWorkers()
            }
        }
        .task {
            await viewModel.loadWorkers()
            viewModel.startRealtimeUpdates()
        }
    }
}

struct WorkerRow: View {
    let worker: Worker
    @ObservedObject var viewModel: BitCrackViewModel
    
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(worker.worker_name)
                .font(.headline)
            
            HStack {
                Text("Status:")
                    .foregroundColor(.secondary)
                Text(worker.status)
                    .foregroundColor(statusColor(worker.status))
            }
            
            Text("Puzzle: #\(worker.puzzle_number)")
                .font(.caption)
                .foregroundColor(.secondary)
            
            Text("Hash Rate: \(formatHashRate(worker.hash_rate))")
                .font(.caption)
                .foregroundColor(.secondary)
            
            ProgressView(value: worker.progress, total: 100)
                .progressViewStyle(LinearProgressViewStyle(tint: Color(red: 0.97, green: 0.58, blue: 0.10)))
            
            HStack {
                Button(action: {
                    Task {
                        await viewModel.controlWorker(workerId: worker.worker_id, action: "start")
                    }
                }) {
                    Text("Start")
                        .font(.caption)
                }
                .buttonStyle(.bordered)
                .disabled(worker.status == "running")
                
                Button(action: {
                    Task {
                        await viewModel.controlWorker(workerId: worker.worker_id, action: "stop")
                    }
                }) {
                    Text("Stop")
                        .font(.caption)
                }
                .buttonStyle(.bordered)
                .disabled(worker.status != "running")
                
                Button(action: {
                    Task {
                        await viewModel.controlWorker(workerId: worker.worker_id, action: "pause")
                    }
                }) {
                    Text("Pause")
                        .font(.caption)
                }
                .buttonStyle(.bordered)
                .disabled(worker.status != "running")
            }
        }
        .padding(.vertical, 8)
    }
    
    func statusColor(_ status: String) -> Color {
        switch status {
        case "running": return .green
        case "paused": return .orange
        case "stopped": return .red
        default: return .gray
        }
    }
    
    func formatHashRate(_ hashRate: Int64) -> String {
        if hashRate >= 1_000_000_000 {
            return "\(hashRate / 1_000_000_000) GH/s"
        } else if hashRate >= 1_000_000 {
            return "\(hashRate / 1_000_000) MH/s"
        } else if hashRate >= 1_000 {
            return "\(hashRate / 1_000) KH/s"
        } else {
            return "\(hashRate) H/s"
        }
    }
}

@MainActor
class BitCrackViewModel: ObservableObject {
    @Published var workers: [Worker] = []
    @Published var isLoggedIn = false
    
    private var token: String = ""
    private var webSocketTask: URLSessionWebSocketTask?
    
    private let api = BitCrackAPIService.shared
    
    func login(username: String, password: String) async throws {
        let response = try await api.login(username: username, password: password)
        
        if response.success {
            self.token = response.token
            // Save token securely (use Keychain in production)
            self.isLoggedIn = true
        }
    }
    
    func loadWorkers() async {
        do {
            let fetchedWorkers = try await api.getWorkers(token: token)
            self.workers = fetchedWorkers
        } catch {
            print("Error loading workers: \(error)")
        }
    }
    
    func controlWorker(workerId: String, action: String) async {
        do {
            _ = try await api.controlWorker(token: token, workerId: workerId, action: action)
            await loadWorkers()
        } catch {
            print("Error controlling worker: \(error)")
        }
    }
    
    func startRealtimeUpdates() {
        webSocketTask = api.connectWebSocket(token: token) { [weak self] workers in
            DispatchQueue.main.async {
                self?.workers = workers
            }
        }
    }
    
    deinit {
        webSocketTask?.cancel()
    }
}
