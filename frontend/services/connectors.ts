/**
 * Connector Service
 * Handles connector management and OAuth flows
 */

import { apiClient, apiClientWithKey, API_BASE } from '../api/client';

export interface Connector {
  id: string;
  connector_type: string;
  status: string;
  connected_at: string;
  last_checked: string | null;
}

export interface ConnectorListResponse {
  success: boolean;
  count: number;
  connectors: Connector[];
}

export interface OAuthInitiateResponse {
  authorization_url: string;
  state: string;
}

export const connectorService = {
  /**
   * Initiate OAuth flow for a connector
   */
  async initiateOAuth(connectorType: string): Promise<OAuthInitiateResponse> {
    const response = await apiClient.post<OAuthInitiateResponse>('/oauth/initiate', {
      connector_type: connectorType,
    });
    return response.data;
  },

  /**
   * List all user's connectors
   */
  async listConnectors(): Promise<ConnectorListResponse> {
    const response = await apiClientWithKey.get<ConnectorListResponse>('/connectors');
    return response.data;
  },

  /**
   * Get specific connector
   */
  async getConnector(connectorId: string): Promise<Connector> {
    const response = await apiClientWithKey.get<Connector>(`/connectors/${connectorId}`);
    return response.data;
  },

  /**
   * Test connector connection
   */
  async testConnection(connectorId: string): Promise<{success: boolean; is_valid: boolean; error: string | null}> {
    const response = await apiClientWithKey.post(`/connectors/${connectorId}/test`);
    return response.data;
  },

  /**
   * Delete connector
   */
  async deleteConnector(connectorId: string): Promise<{success: boolean; message: string}> {
    const response = await apiClientWithKey.delete(`/connectors/${connectorId}`);
    return response.data;
  },

  /**
   * Get available actions for a connector
   */
  async getAvailableActions(connectorId: string): Promise<any> {
    const response = await apiClientWithKey.get(`/connectors/${connectorId}/available-actions`);
    return response.data;
  },

  /**
   * Get connector actions (enabled/disabled status)
   */
  async getConnectorActions(connectorId: string): Promise<any> {
    const response = await apiClientWithKey.get(`/connectors/${connectorId}/actions`);
    return response.data;
  },

  /**
   * Enable an action
   */
  async enableAction(connectorId: string, actionName: string): Promise<{success: boolean; message: string}> {
    const response = await apiClientWithKey.post(`/connectors/${connectorId}/actions/enable`, {
      action_name: actionName,
    });
    return response.data;
  },

  /**
   * Disable an action
   */
  async disableAction(connectorId: string, actionName: string): Promise<{success: boolean; message: string}> {
    const response = await apiClientWithKey.post(`/connectors/${connectorId}/actions/disable`, {
      action_name: actionName,
    });
    return response.data;
  },
};

