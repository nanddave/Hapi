import type { ReactNode } from 'react';

export interface Endpoint {
  id: string;
  name: string;
  description: string;
  parameters: { [key: string]: string };
}

export interface Application {
  id: string;
  name: string;
  // Fix: Cannot find namespace 'JSX'. Use ReactNode instead of JSX.Element.
  logo: ReactNode;
  endpoints: Endpoint[];
}

export interface ConnectedApplication extends Application {
  originalId: string;
  apiKey: string;
  customFields?: { [key: string]: string };
  selectedEndpointIds: Set<string>;
}

// New types for User Authentication and Team Management
export type UserRole = 'Admin' | 'Member';

export interface TeamMember {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  permissions: Set<string>; // Set of application IDs
}

export interface User {
  id: string;
  name: string;
  email: string;
  accountType: 'individual' | 'organization';
  organizationName?: string;
}
