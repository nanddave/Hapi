/**
 * Execute Service
 * Handles API action execution and response configuration
 */

import { apiClientWithKey } from '../api/client';

export interface ExecuteResponse {
  success: boolean;
  data: any;
  error?: string;
  execution_time_ms: number;
}

export interface ResponseConfig {
  connector_type: string;
  action_name?: string;
  field_selections?: string[];
  field_renames?: Record<string, string>;
  transformations?: Array<{
    field: string;
    type: string;
    [key: string]: any;
  }>;
}

export const executeService = {
  /**
   * Execute action using Method 1: Body-based
   */
  async executeBody(
    connectorType: string,
    actionName: string,
    parameters: Record<string, any>
  ): Promise<ExecuteResponse> {
    const response = await apiClientWithKey.post<ExecuteResponse>('/execute', {
      connector_type: connectorType,
      action_name: actionName,
      parameters,
    });
    return response.data;
  },

  /**
   * Execute action using Method 2: Path-based (Recommended)
   */
  async executePath(
    connectorType: string,
    actionName: string,
    parameters: Record<string, any>
  ): Promise<ExecuteResponse> {
    const response = await apiClientWithKey.post<ExecuteResponse>(
      `/execute/${connectorType}/${actionName}`,
      parameters
    );
    return response.data;
  },

  /**
   * Execute action using Method 3: Action string
   */
  async executeString(
    actionString: string,
    parameters: Record<string, any>
  ): Promise<ExecuteResponse> {
    const response = await apiClientWithKey.post<ExecuteResponse>(
      `/execute/${actionString}`,
      parameters
    );
    return response.data;
  },

  /**
   * Configure response transformation
   */
  async configureResponse(config: ResponseConfig): Promise<any> {
    const response = await apiClientWithKey.post('/execute/config', config);
    return response.data;
  },

  /**
   * Get response configuration
   */
  async getResponseConfig(
    connectorType: string,
    actionName?: string
  ): Promise<any> {
    const params = actionName ? { action_name: actionName } : {};
    const response = await apiClientWithKey.get(
      `/execute/config/${connectorType}`,
      { params }
    );
    return response.data;
  },

  /**
   * Delete response configuration
   */
  async deleteResponseConfig(
    connectorType: string,
    actionName?: string
  ): Promise<any> {
    const params = actionName ? { action_name: actionName } : {};
    const response = await apiClientWithKey.delete(
      `/execute/config/${connectorType}`,
      { params }
    );
    return response.data;
  },
};

