package com.bitcrack.randomiser.api

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.*
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import java.util.concurrent.TimeUnit

// Data Models
data class LoginRequest(
    val username: String,
    val password: String
)

data class RegisterRequest(
    val username: String,
    val email: String,
    val password: String
)

data class AuthResponse(
    val success: Boolean,
    val token: String,
    val username: String? = null,
    val user: User? = null
)

data class User(
    val id: Int,
    val username: String,
    val email: String
)

data class WorkerCreate(
    val worker_name: String,
    val puzzle_number: Int,
    val gpu_index: Int,
    val custom_range: String? = null
)

data class WorkerControl(
    val worker_id: String,
    val action: String // start, stop, pause, resume
)

data class Worker(
    val worker_id: String,
    val worker_name: String,
    val status: String,
    val puzzle_number: Int,
    val hash_rate: Long,
    val progress: Double,
    val keys_checked: Long
)

data class WorkersResponse(
    val success: Boolean,
    val workers: List<Worker>
)

data class WorkerResponse(
    val success: Boolean,
    val worker_id: String,
    val status: String
)

data class VanitySearch(
    val prefix: String,
    val puzzle_number: Int? = null,
    val case_sensitive: Boolean = false
)

data class VanityResult(
    val address: String,
    val private_key: String,
    val public_key: String,
    val found_at: String
)

data class VanityResponse(
    val success: Boolean,
    val search_id: String,
    val prefix: String,
    val status: String
)

data class PoolStats(
    val current_puzzle: Int,
    val total_ranges: Long,
    val scanned_ranges: Long,
    val active_workers: Int,
    val total_hash_rate: Long
)

// API Interface
interface BitCrackAPI {
    
    @POST("auth/register")
    suspend fun register(@Body request: RegisterRequest): AuthResponse
    
    @POST("auth/login")
    suspend fun login(@Body request: LoginRequest): AuthResponse
    
    @POST("workers/create")
    suspend fun createWorker(
        @Header("Authorization") token: String,
        @Body worker: WorkerCreate
    ): WorkerResponse
    
    @POST("workers/control")
    suspend fun controlWorker(
        @Header("Authorization") token: String,
        @Body control: WorkerControl
    ): WorkerResponse
    
    @GET("workers/list")
    suspend fun getWorkers(
        @Header("Authorization") token: String
    ): WorkersResponse
    
    @GET("workers/{worker_id}/status")
    suspend fun getWorkerStatus(
        @Header("Authorization") token: String,
        @Path("worker_id") workerId: String
    ): WorkerResponse
    
    @POST("vanity/search")
    suspend fun startVanitySearch(
        @Header("Authorization") token: String,
        @Body search: VanitySearch
    ): VanityResponse
    
    @GET("stats/pool")
    suspend fun getPoolStats(): Map<String, Any>
    
    @GET("stats/user")
    suspend fun getUserStats(
        @Header("Authorization") token: String
    ): Map<String, Any>
}

// API Client
object BitCrackAPIClient {
    
    private const val BASE_URL = "https://your-domain.com/api/"
    
    private val loggingInterceptor = HttpLoggingInterceptor().apply {
        level = HttpLoggingInterceptor.Level.BODY
    }
    
    private val client = OkHttpClient.Builder()
        .addInterceptor(loggingInterceptor)
        .connectTimeout(30, TimeUnit.SECONDS)
        .readTimeout(30, TimeUnit.SECONDS)
        .writeTimeout(30, TimeUnit.SECONDS)
        .build()
    
    private val retrofit = Retrofit.Builder()
        .baseUrl(BASE_URL)
        .client(client)
        .addConverterFactory(GsonConverterFactory.create())
        .build()
    
    val api: BitCrackAPI = retrofit.create(BitCrackAPI::class.java)
}

// Repository
class BitCrackRepository {
    
    private val api = BitCrackAPIClient.api
    
    suspend fun login(username: String, password: String): Result<AuthResponse> {
        return try {
            val response = api.login(LoginRequest(username, password))
            Result.success(response)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun register(username: String, email: String, password: String): Result<AuthResponse> {
        return try {
            val response = api.register(RegisterRequest(username, email, password))
            Result.success(response)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun getWorkers(token: String): Result<List<Worker>> {
        return try {
            val response = api.getWorkers("Bearer $token")
            Result.success(response.workers)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun createWorker(
        token: String,
        workerName: String,
        puzzleNumber: Int,
        gpuIndex: Int
    ): Result<WorkerResponse> {
        return try {
            val worker = WorkerCreate(workerName, puzzleNumber, gpuIndex)
            val response = api.createWorker("Bearer $token", worker)
            Result.success(response)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    suspend fun controlWorker(
        token: String,
        workerId: String,
        action: String
    ): Result<WorkerResponse> {
        return try {
            val control = WorkerControl(workerId, action)
            val response = api.controlWorker("Bearer $token", control)
            Result.success(response)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
}
