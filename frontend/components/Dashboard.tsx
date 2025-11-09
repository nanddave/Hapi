
import React, { useState, useEffect, useCallback } from 'react';
import type { ConnectedApplication, Endpoint } from '../types';
import { authService } from '../services/auth';

interface DashboardProps {
    connectedApps: ConnectedApplication[];
    onDisconnect: (appId: string) => void;
    onEditEndpoint: (appId: string, endpoint: Endpoint) => void;
    onConfigureEndpoints: (appId: string) => void;
    onNavigate: (view: 'landing') => void;
}

const Dashboard: React.FC<DashboardProps> = ({ connectedApps, onDisconnect, onEditEndpoint, onConfigureEndpoints, onNavigate }) => {
    const [apiKey, setApiKey] = useState('');
    const [copied, setCopied] = useState(false);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        // Fetch real API key from backend or generate demo key
        const fetchApiKey = async () => {
            try {
                setLoading(true);
                
                // Check if user is authenticated
                const isAuthenticated = authService.isAuthenticated();
                
                if (isAuthenticated) {
                    // Try to fetch real API key from backend
                    const response = await authService.getApiKey();
                    setApiKey(response.api_key);
                } else {
                    // Generate demo API key for guest users
                    const demoKey = `uapi_demo_${[...Array(32)].map(() => Math.random().toString(36)[2]).join('')}`;
                    setApiKey(demoKey);
                    console.log('Using demo API key (not connected to backend)');
                }
            } catch (err: any) {
                console.error('Failed to fetch API key:', err);
                // Fallback to generating a demo key
                const demoKey = `uapi_demo_${[...Array(32)].map(() => Math.random().toString(36)[2]).join('')}`;
                setApiKey(demoKey);
                setError('Using demo API key (backend not connected)');
            } finally {
                setLoading(false);
            }
        };
        
        fetchApiKey();
    }, []);

    const handleCopy = useCallback(() => {
        navigator.clipboard.writeText(apiKey).then(() => {
            setCopied(true);
            setTimeout(() => setCopied(false), 2000);
        });
    }, [apiKey]);
    
    const [copiedEndpoint, setCopiedEndpoint] = useState(false);
    const sharedEndpoint = "http://localhost:8000/api/v1/execute";

    const handleCopyEndpoint = useCallback(() => {
        navigator.clipboard.writeText(sharedEndpoint).then(() => {
            setCopiedEndpoint(true);
            setTimeout(() => setCopiedEndpoint(false), 2000);
        });
    }, [sharedEndpoint]);

    return (
        <div className="max-w-5xl mx-auto">
            <button 
                onClick={() => onNavigate('landing')}
                className="mb-6 text-sm text-yellow-500 dark:text-yellow-400 hover:underline flex items-center space-x-1"
            >
                 <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M12.707 5.293a1 1 0 010 1.414L9.414 10l3.293 3.293a1 1 0 01-1.414 1.414l-4-4a1 1 0 010-1.414l4-4a1 1 0 011.414 0z" clipRule="evenodd" />
                </svg>
                <span>Back to Home</span>
            </button>
            <h1 className="text-3xl sm:text-4xl font-extrabold text-gray-900 dark:text-white mb-2">Your Unified API Credentials</h1>
            <p className="text-gray-500 dark:text-gray-400 mb-8">Use these credentials to access all your connected services through a single API.</p>

            {/* Unified Endpoint Section */}
            <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6 mb-6">
                <label className="block text-sm font-medium text-gray-500 dark:text-gray-400 mb-2">Unified API Endpoint</label>
                <div className="flex items-center space-x-4">
                    <input 
                        type="text" 
                        readOnly 
                        value={sharedEndpoint} 
                        className="flex-grow bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 font-mono p-3 rounded-lg border border-gray-200 dark:border-gray-600"
                    />
                    <button onClick={handleCopyEndpoint} className="px-4 py-3 bg-blue-500 text-white font-bold rounded-lg hover:bg-blue-600 transition-colors flex items-center space-x-2">
                        {copiedEndpoint ? (
                             <>
                                <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" /></svg>
                                <span>Copied!</span>
                            </>
                        ) : (
                             <>
                                <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" /></svg>
                                <span>Copy</span>
                            </>
                        )}
                    </button>
                </div>
                <p className="mt-2 text-xs text-gray-500 dark:text-gray-400">
                    Use this single endpoint for all your API calls. Just change the action in your request!
                </p>
            </div>

            {/* API Key Section */}
            <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6 mb-12">
                <label className="block text-sm font-medium text-gray-500 dark:text-gray-400 mb-2">Your API Key</label>
                <div className="flex items-center space-x-4">
                    <input 
                        type="text" 
                        readOnly 
                        value={apiKey} 
                        className="flex-grow bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 font-mono p-3 rounded-lg border border-gray-200 dark:border-gray-600"
                    />
                    <button onClick={handleCopy} className="px-4 py-3 bg-yellow-400 text-gray-900 font-bold rounded-lg hover:bg-yellow-500 transition-colors flex items-center space-x-2">
                        {copied ? (
                             <>
                                <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" /></svg>
                                <span>Copied!</span>
                            </>
                        ) : (
                             <>
                                <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" /></svg>
                                <span>Copy</span>
                            </>
                        )}
                    </button>
                </div>
                <p className="mt-2 text-xs text-gray-500 dark:text-gray-400">
                    Include this as <code className="bg-gray-200 dark:bg-gray-700 px-1 rounded">X-API-Key</code> header in all your requests
                </p>
            </div>

            <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-6">Connected Applications</h2>
            <div className="space-y-4">
                {connectedApps.map(app => (
                    <ConnectedAppCard 
                        key={app.id} 
                        app={app} 
                        onDisconnect={onDisconnect} 
                        onEditEndpoint={onEditEndpoint}
                        onConfigureEndpoints={onConfigureEndpoints}
                    />
                ))}
            </div>
        </div>
    );
};

interface ConnectedAppCardProps {
    app: ConnectedApplication;
    onDisconnect: (appId: string) => void;
    onEditEndpoint: (appId: string, endpoint: Endpoint) => void;
    onConfigureEndpoints: (appId: string) => void;
}

const ConnectedAppCard: React.FC<ConnectedAppCardProps> = ({ app, onDisconnect, onEditEndpoint, onConfigureEndpoints }) => {
    const [isOpen, setIsOpen] = useState(false);
    
    const selectedEndpoints = app.endpoints.filter(ep => app.selectedEndpointIds.has(ep.id));
    
    return (
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-md overflow-hidden transition-all duration-300">
            <div className="p-4 sm:p-6 flex justify-between items-center cursor-pointer" onClick={() => setIsOpen(!isOpen)}>
                <div className="flex items-center space-x-4">
                    <div className="w-10 h-10">{app.logo}</div>
                    <span className="text-xl font-semibold text-gray-800 dark:text-white">{app.name}</span>
                </div>
                <div className="flex items-center space-x-4">
                    <button 
                        onClick={(e) => { e.stopPropagation(); onConfigureEndpoints(app.id); }} 
                        className="text-yellow-500 dark:text-yellow-400 hover:text-yellow-600 dark:hover:text-yellow-300 text-sm font-medium transition-colors"
                    >
                        Configure Endpoints
                    </button>
                    <button onClick={(e) => { e.stopPropagation(); onDisconnect(app.id); }} className="text-red-500 hover:text-red-700 text-sm font-medium">Disconnect</button>
                    <svg xmlns="http://www.w3.org/2000/svg" className={`h-6 w-6 text-gray-500 transform transition-transform duration-300 ${isOpen ? 'rotate-180' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                    </svg>
                </div>
            </div>
            {isOpen && (
                <div className="bg-gray-50 dark:bg-gray-800/50 p-4 sm:p-6 border-t border-gray-200 dark:border-gray-700">
                    <h4 className="font-semibold mb-3 text-gray-700 dark:text-gray-300">Enabled Endpoints:</h4>
                    <ul className="space-y-2">
                        {selectedEndpoints.length > 0 ? (
                            selectedEndpoints.map(endpoint => (
                                <li key={endpoint.id} className="group relative flex justify-between items-center bg-white dark:bg-gray-700 p-3 rounded-lg">
                                    <span className="font-mono text-sm text-gray-600 dark:text-gray-300">{endpoint.name}</span>
                                    <div className="absolute left-1/2 -translate-x-1/2 bottom-full mb-2 w-max max-w-xs px-3 py-2 text-xs font-medium text-white bg-gray-900 rounded-lg shadow-sm opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none z-10">
                                        {endpoint.description}
                                        <div className="absolute top-full left-1/2 -translate-x-1/2 w-0 h-0 border-x-4 border-x-transparent border-t-4 border-t-gray-900"></div>
                                    </div>
                                    <button onClick={() => onEditEndpoint(app.id, endpoint)} className="text-gray-400 hover:text-yellow-500 p-1 rounded-full transition-colors">
                                        <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                                            <path d="M13.586 3.586a2 2 0 112.828 2.828l-.793.793-2.828-2.828.793-.793zM11.379 5.793L3 14.172V17h2.828l8.38-8.379-2.83-2.828z" />
                                        </svg>
                                    </button>
                                </li>
                            ))
                        ) : (
                            <li className="text-center text-gray-500 dark:text-gray-400 py-3">
                                No endpoints enabled. Click "Configure Endpoints" to select them.
                            </li>
                        )}
                    </ul>
                </div>
            )}
        </div>
    );
};

export default Dashboard;