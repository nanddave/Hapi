/**
 * Authentication Service
 * Handles user registration, login, and API key management
 */

import { apiClient } from '../api/client';

export interface RegisterRequest {
  email: string;
  password: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: {
    id: string;
    email: string;
    email_verified: boolean;
    created_at: string;
  };
}

export interface ApiKeyResponse {
  api_key: string;
  created_at: string;
}

export interface User {
  id: string;
  email: string;
  email_verified: boolean;
  created_at: string;
  updated_at: string;
  last_login: string | null;
}

export const authService = {
  /**
   * Register a new user
   */
  async register(email: string, password: string): Promise<AuthResponse> {
    const response = await apiClient.post<AuthResponse>('/auth/register', {
      email,
      password,
    });
    
    // Store tokens
    if (response.data.access_token) {
      localStorage.setItem('jwt_token', response.data.access_token);
      localStorage.setItem('user', JSON.stringify(response.data.user));
    }
    
    return response.data;
  },

  /**
   * Login existing user
   */
  async login(email: string, password: string): Promise<AuthResponse> {
    const response = await apiClient.post<AuthResponse>('/auth/login', {
      email,
      password,
    });
    
    // Store tokens
    if (response.data.access_token) {
      localStorage.setItem('jwt_token', response.data.access_token);
      localStorage.setItem('user', JSON.stringify(response.data.user));
    }
    
    return response.data;
  },

  /**
   * Get current user info
   */
  async getCurrentUser(): Promise<User> {
    const response = await apiClient.get<User>('/auth/me');
    return response.data;
  },

  /**
   * Get user's API key
   */
  async getApiKey(): Promise<ApiKeyResponse> {
    const response = await apiClient.get<ApiKeyResponse>('/auth/api-key');
    
    // Store API key
    if (response.data.api_key) {
      localStorage.setItem('api_key', response.data.api_key);
    }
    
    return response.data;
  },

  /**
   * Regenerate API key
   */
  async regenerateApiKey(): Promise<ApiKeyResponse> {
    const response = await apiClient.post<ApiKeyResponse>('/auth/api-key/regenerate');
    
    // Update stored API key
    if (response.data.api_key) {
      localStorage.setItem('api_key', response.data.api_key);
    }
    
    return response.data;
  },

  /**
   * Logout user
   */
  logout() {
    localStorage.removeItem('jwt_token');
    localStorage.removeItem('api_key');
    localStorage.removeItem('user');
  },

  /**
   * Check if user is authenticated
   */
  isAuthenticated(): boolean {
    return !!localStorage.getItem('jwt_token');
  },

  /**
   * Get stored user
   */
  getStoredUser(): User | null {
    const userStr = localStorage.getItem('user');
    if (userStr) {
      try {
        return JSON.parse(userStr);
      } catch {
        return null;
      }
    }
    return null;
  },
};

