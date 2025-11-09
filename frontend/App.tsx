import React, { useState, useCallback, useEffect } from 'react';
import type { ConnectedApplication, Endpoint, User, TeamMember } from './types';
import { APPLICATIONS } from './constants';
import Header from './components/Header';
import Dashboard from './components/Dashboard';
import EditParameterModal from './components/EditParameterModal';
import LandingPage from './components/LandingPage';
import SelectEndpointsModal from './components/SelectEndpointsModal';
import SignUpPage from './components/SignUpPage';
import TeamManagementPage from './components/TeamManagementPage';
import OAuthCallback from './components/OAuthCallback';
import { authService } from './services/auth';

const App: React.FC = () => {
    const [view, setView] = useState<'landing' | 'dashboard' | 'signup' | 'team' | 'oauth-callback'>('landing');
    const [user, setUser] = useState<User | null>(null);
    const [teamMembers, setTeamMembers] = useState<TeamMember[]>([]);
    const [connectedApps, setConnectedApps] = useState<ConnectedApplication[]>([]);

    // Check if we're on OAuth callback
    useEffect(() => {
        const params = new URLSearchParams(window.location.search);
        const code = params.get('code');
        const state = params.get('state');
        
        if (code && state) {
            // We're handling an OAuth callback
            setView('oauth-callback');
        } else {
            // Check if user is logged in
            const storedUser = authService.getStoredUser();
            if (storedUser) {
                const userName = localStorage.getItem('user_name') || 'User';
                const orgName = localStorage.getItem('organization_name');
                setUser({
                    id: storedUser.id,
                    name: userName,
                    email: storedUser.email,
                    accountType: orgName ? 'organization' : 'individual',
                    organizationName: orgName || undefined,
                });
            }
        }
    }, []);
    
    const [editingEndpoint, setEditingEndpoint] = useState<{appId: string, endpoint: Endpoint, originalParameters: { [key: string]: string }} | null>(null);
    const [isEditModalOpen, setEditModalOpen] = useState(false);

    const [isEndpointSelectModalOpen, setEndpointSelectModalOpen] = useState(false);
    const [appToConfigure, setAppToConfigure] = useState<ConnectedApplication | null>(null);
    
    const handleNavigate = useCallback((newView: 'landing' | 'dashboard' | 'signup' | 'team') => {
        setView(newView);
    }, []);

    const handleSignUp = useCallback((newUser: User) => {
        setUser(newUser);
        if (newUser.accountType === 'organization') {
            setTeamMembers([
                {
                    id: `member-${Date.now()}`,
                    name: newUser.name,
                    email: newUser.email,
                    role: 'Admin',
                    permissions: new Set(APPLICATIONS.map(app => app.id)), 
                }
            ]);
            setView('team');
        } else {
            setView('landing');
        }
    }, []);

    const handleSignOut = useCallback(() => {
        authService.logout();
        setUser(null);
        setTeamMembers([]);
        setConnectedApps([]);
        setView('landing');
    }, []);

    const handleOAuthSuccess = useCallback(() => {
        console.log('OAuth connection successful!');
        // Optionally refresh connected apps list here
    }, []);

    const handleGenerateKey = useCallback((appsToConnect: ConnectedApplication[]) => {
        // Allow API key generation without login for testing
        // TODO: Re-enable authentication check for production
        
        if (appsToConnect.length > 0) {
            setConnectedApps(appsToConnect);
            
            // If no user, create a temporary guest user
            if (!user) {
                const guestUser: User = {
                    id: `guest-${Date.now()}`,
                    name: 'Guest User',
                    email: 'guest@example.com',
                    accountType: 'individual'
                };
                setUser(guestUser);
            }
            
            setView('dashboard');
        } else {
            alert("Please connect at least one application first.");
        }
    }, [user]);

    const handleDisconnect = useCallback((appId: string) => {
        setConnectedApps(prev => prev.filter(app => app.id !== appId));
    }, []);

    const handleEditEndpoint = useCallback((appId: string, endpoint: Endpoint) => {
        const connectedApp = connectedApps.find(app => app.id === appId);
        if (!connectedApp) return;

        const originalApp = APPLICATIONS.find(app => app.id === connectedApp.originalId);
        const originalEndpoint = originalApp?.endpoints.find(ep => ep.id === endpoint.id);
        
        setEditingEndpoint({ 
            appId, 
            endpoint,
            originalParameters: originalEndpoint?.parameters || {}
        });
        setEditModalOpen(true);
    }, [connectedApps]);

    const handleSaveParameters = useCallback((appId: string, endpointId: string, newParams: { [key: string]: string }) => {
        setConnectedApps(prev => prev.map(app => {
            if (app.id === appId) {
                return {
                    ...app,
                    endpoints: app.endpoints.map(ep => {
                        if (ep.id === endpointId) {
                            return { ...ep, parameters: newParams };
                        }
                        return ep;
                    })
                };
            }
            return app;
        }));
        setEditModalOpen(false);
        setEditingEndpoint(null);
    }, []);

    const handleConfigureEndpoints = useCallback((appId: string) => {
        const app = connectedApps.find(a => a.id === appId);
        if (app) {
            setAppToConfigure(app);
            setEndpointSelectModalOpen(true);
        }
    }, [connectedApps]);

    const handleSaveEndpointSelection = useCallback((appId: string, selectedIds: Set<string>) => {
        setConnectedApps(prev => prev.map(app => 
            app.id === appId 
                ? { ...app, selectedEndpointIds: selectedIds } 
                : app
        ));
        setEndpointSelectModalOpen(false);
        setAppToConfigure(null);
    }, []);
    
    const renderContent = () => {
        switch (view) {
            case 'oauth-callback':
                return <OAuthCallback 
                    onSuccess={handleOAuthSuccess}
                    onNavigate={handleNavigate}
                />;
            case 'signup':
                return <SignUpPage onSignUp={handleSignUp} onNavigate={handleNavigate} />;
            case 'dashboard':
                 if (!user) { setView('landing'); return null; }
                return <Dashboard 
                    connectedApps={connectedApps} 
                    onDisconnect={handleDisconnect}
                    onEditEndpoint={handleEditEndpoint}
                    onConfigureEndpoints={handleConfigureEndpoints}
                    onNavigate={handleNavigate}
                />;
            case 'team':
                if (!user || user.accountType !== 'organization') { setView('landing'); return null; }
                return <TeamManagementPage
                    user={user}
                    teamMembers={teamMembers}
                    setTeamMembers={setTeamMembers}
                    applications={APPLICATIONS}
                    onNavigate={handleNavigate}
                />
            case 'landing':
            default:
                return <LandingPage 
                    user={user}
                    applications={APPLICATIONS}
                    onGetApiKey={handleGenerateKey}
                />;
        }
    }
    
    return (
        <div className="min-h-screen bg-gray-100 dark:bg-gray-900 text-gray-800 dark:text-gray-200 transition-colors duration-300">
            <Header user={user} onNavigate={handleNavigate} onSignOut={handleSignOut} />
            <main className="container mx-auto px-4 sm:px-6 lg:px-8 py-12">
                {renderContent()}
            </main>
            {isEditModalOpen && editingEndpoint && (
                <EditParameterModal
                    appId={editingEndpoint.appId}
                    endpoint={editingEndpoint.endpoint}
                    originalParameters={editingEndpoint.originalParameters}
                    onClose={() => setEditModalOpen(false)}
                    onSave={handleSaveParameters}
                />
            )}
            {isEndpointSelectModalOpen && appToConfigure && (
                <SelectEndpointsModal
                    app={appToConfigure}
                    allEndpoints={APPLICATIONS.find(app => app.id === appToConfigure.originalId)?.endpoints || []}
                    onClose={() => {
                        setEndpointSelectModalOpen(false);
                        setAppToConfigure(null);
                    }}
                    onSave={(selectedIds) => handleSaveEndpointSelection(appToConfigure.id, selectedIds)}
                />
            )}
        </div>
    );
};

export default App;