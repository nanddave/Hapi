/**
 * Logs Service
 * Handles API logs and usage statistics
 */

import { apiClient } from '../api/client';

export interface APILog {
  id: string;
  connector_type: string;
  action_name: string;
  status_code: number;
  execution_time_ms: number;
  created_at: string;
  request_params?: any;
  response_data?: any;
  error_code?: string | null;
}

export interface LogsListResponse {
  success: boolean;
  count: number;
  total: number;
  page: number;
  page_size: number;
  logs: APILog[];
}

export interface StatsResponse {
  success: boolean;
  total_requests: number;
  successful_requests: number;
  failed_requests: number;
  avg_execution_time_ms: number;
  requests_by_connector: Record<string, number>;
  requests_by_action: Record<string, number>;
}

export const logsService = {
  /**
   * Get API logs with pagination and filters
   */
  async getLogs(
    page: number = 1,
    pageSize: number = 50,
    filters?: {
      connector_type?: string;
      action_name?: string;
      status_code?: number;
    }
  ): Promise<LogsListResponse> {
    const params = {
      page,
      page_size: pageSize,
      ...filters,
    };
    
    const response = await apiClient.get<LogsListResponse>('/logs', { params });
    return response.data;
  },

  /**
   * Get specific log by ID
   */
  async getLog(logId: string): Promise<APILog> {
    const response = await apiClient.get<APILog>(`/logs/${logId}`);
    return response.data;
  },

  /**
   * Get API usage statistics
   */
  async getStats(connectorType?: string): Promise<StatsResponse> {
    const params = connectorType ? { connector_type: connectorType } : {};
    const response = await apiClient.get<StatsResponse>('/logs/stats', { params });
    return response.data;
  },

  /**
   * Delete specific log
   */
  async deleteLog(logId: string): Promise<{success: boolean; message: string}> {
    const response = await apiClient.delete(`/logs/${logId}`);
    return response.data;
  },

  /**
   * Delete all logs (optionally filtered by connector)
   */
  async deleteAllLogs(connectorType?: string): Promise<{success: boolean; message: string; deleted_count: number}> {
    const params = connectorType ? { connector_type: connectorType } : {};
    const response = await apiClient.delete('/logs', { params });
    return response.data;
  },
};

