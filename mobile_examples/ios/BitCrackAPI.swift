import Foundation

// MARK: - Models

struct LoginRequest: Codable {
    let username: String
    let password: String
}

struct RegisterRequest: Codable {
    let username: String
    let email: String
    let password: String
}

struct AuthResponse: Codable {
    let success: Bool
    let token: String
    let username: String?
    let user: User?
}

struct User: Codable {
    let id: Int
    let username: String
    let email: String
}

struct WorkerCreate: Codable {
    let worker_name: String
    let puzzle_number: Int
    let gpu_index: Int
    let custom_range: String?
}

struct WorkerControl: Codable {
    let worker_id: String
    let action: String // start, stop, pause, resume
}

struct Worker: Codable, Identifiable {
    let id = UUID()
    let worker_id: String
    let worker_name: String
    let status: String
    let puzzle_number: Int
    let hash_rate: Int64
    let progress: Double
    let keys_checked: Int64
    
    enum CodingKeys: String, CodingKey {
        case worker_id, worker_name, status, puzzle_number, hash_rate, progress, keys_checked
    }
}

struct WorkersResponse: Codable {
    let success: Bool
    let workers: [Worker]
}

struct WorkerResponse: Codable {
    let success: Bool
    let worker_id: String
    let status: String
}

struct VanitySearch: Codable {
    let prefix: String
    let puzzle_number: Int?
    let case_sensitive: Bool
}

// MARK: - API Service

class BitCrackAPIService {
    
    static let shared = BitCrackAPIService()
    
    private let baseURL = "https://your-domain.com/api"
    private let session: URLSession
    
    private init() {
        let config = URLSessionConfiguration.default
        config.timeoutIntervalForRequest = 30
        config.timeoutIntervalForResource = 30
        session = URLSession(configuration: config)
    }
    
    // MARK: - Authentication
    
    func login(username: String, password: String) async throws -> AuthResponse {
        let url = URL(string: "\(baseURL)/auth/login")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        let body = LoginRequest(username: username, password: password)
        request.httpBody = try JSONEncoder().encode(body)
        
        let (data, response) = try await session.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse,
              httpResponse.statusCode == 200 else {
            throw APIError.invalidResponse
        }
        
        return try JSONDecoder().decode(AuthResponse.self, from: data)
    }
    
    func register(username: String, email: String, password: String) async throws -> AuthResponse {
        let url = URL(string: "\(baseURL)/auth/register")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        let body = RegisterRequest(username: username, email: email, password: password)
        request.httpBody = try JSONEncoder().encode(body)
        
        let (data, response) = try await session.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse,
              httpResponse.statusCode == 200 else {
            throw APIError.invalidResponse
        }
        
        return try JSONDecoder().decode(AuthResponse.self, from: data)
    }
    
    // MARK: - Workers
    
    func getWorkers(token: String) async throws -> [Worker] {
        let url = URL(string: "\(baseURL)/workers/list")!
        var request = URLRequest(url: url)
        request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        
        let (data, response) = try await session.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse,
              httpResponse.statusCode == 200 else {
            throw APIError.invalidResponse
        }
        
        let workersResponse = try JSONDecoder().decode(WorkersResponse.self, from: data)
        return workersResponse.workers
    }
    
    func createWorker(token: String, workerName: String, puzzleNumber: Int, gpuIndex: Int) async throws -> WorkerResponse {
        let url = URL(string: "\(baseURL)/workers/create")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        let body = WorkerCreate(
            worker_name: workerName,
            puzzle_number: puzzleNumber,
            gpu_index: gpuIndex,
            custom_range: nil
        )
        request.httpBody = try JSONEncoder().encode(body)
        
        let (data, response) = try await session.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse,
              httpResponse.statusCode == 200 else {
            throw APIError.invalidResponse
        }
        
        return try JSONDecoder().decode(WorkerResponse.self, from: data)
    }
    
    func controlWorker(token: String, workerId: String, action: String) async throws -> WorkerResponse {
        let url = URL(string: "\(baseURL)/workers/control")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        let body = WorkerControl(worker_id: workerId, action: action)
        request.httpBody = try JSONEncoder().encode(body)
        
        let (data, response) = try await session.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse,
              httpResponse.statusCode == 200 else {
            throw APIError.invalidResponse
        }
        
        return try JSONDecoder().decode(WorkerResponse.self, from: data)
    }
    
    // MARK: - WebSocket
    
    func connectWebSocket(token: String, onUpdate: @escaping ([Worker]) -> Void) -> URLSessionWebSocketTask {
        let url = URL(string: "wss://your-domain.com/ws/updates/\(token)")!
        let task = session.webSocketTask(with: url)
        
        task.resume()
        
        func receiveMessage() {
            task.receive { result in
                switch result {
                case .success(let message):
                    if case .string(let text) = message {
                        if let data = text.data(using: .utf8),
                           let response = try? JSONDecoder().decode(WorkersResponse.self, from: data) {
                            onUpdate(response.workers)
                        }
                    }
                    receiveMessage()
                case .failure(let error):
                    print("WebSocket error: \(error)")
                }
            }
        }
        
        receiveMessage()
        
        return task
    }
}

// MARK: - Errors

enum APIError: Error {
    case invalidResponse
    case networkError
    case decodingError
}
