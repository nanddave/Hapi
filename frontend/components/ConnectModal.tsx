
import React, { useState } from 'react';
import type { Application } from '../types';
import { connectorService } from '../services/connectors';

interface ConnectModalProps {
    app: Application;
    onClose: () => void;
    onConnect: (apiKey: string) => void;
}

const ConnectModal: React.FC<ConnectModalProps> = ({ app, onClose, onConnect }) => {
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState('');

    const handleOAuthConnect = async () => {
        setIsLoading(true);
        setError('');
        
        try {
            // Initiate OAuth flow
            const response = await connectorService.initiateOAuth(app.id);
            
            // Store state for callback verification
            localStorage.setItem('oauth_state', response.state);
            localStorage.setItem('connecting_app', app.id);
            
            // Redirect to OAuth authorization URL
            window.location.href = response.authorization_url;
        } catch (err: any) {
            console.error('OAuth initiation failed:', err);
            setError(err.response?.data?.detail || 'Failed to initiate OAuth. Please try again.');
            setIsLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 bg-black bg-opacity-60 flex items-center justify-center z-50 transition-opacity duration-300">
            <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl w-full max-w-md mx-4 p-8 transform transition-all duration-300 scale-95 hover:scale-100">
                <div className="flex justify-between items-center mb-6">
                    <div className="flex items-center space-x-4">
                        <div className="w-12 h-12 flex items-center justify-center">{app.logo}</div>
                        <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Connect {app.name}</h2>
                    </div>
                    <button onClick={onClose} className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200">
                        <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>

                <div className="mb-6">
                    <p className="text-gray-600 dark:text-gray-300 text-center mb-4">
                        Click the button below to authorize {app.name} via OAuth.
                    </p>
                    <p className="text-sm text-gray-500 dark:text-gray-400 text-center">
                        You'll be redirected to {app.name}'s authorization page to grant permissions.
                    </p>
                </div>

                {error && (
                    <div className="mb-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
                        <p className="text-sm text-red-600 dark:text-red-400">{error}</p>
                    </div>
                )}

                <div className="flex justify-end space-x-4">
                    <button 
                        type="button" 
                        onClick={onClose} 
                        className="px-6 py-2 text-gray-700 dark:text-gray-300 bg-gray-100 dark:bg-gray-600 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-500 transition"
                        disabled={isLoading}
                    >
                        Cancel
                    </button>
                    <button 
                        type="button"
                        onClick={handleOAuthConnect}
                        disabled={isLoading}
                        className="px-6 py-3 bg-yellow-400 text-gray-900 font-bold rounded-lg hover:bg-yellow-500 disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center justify-center space-x-2 transition"
                    >
                        {isLoading ? (
                            <>
                                <svg className="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                                </svg>
                                <span>Redirecting...</span>
                            </>
                        ) : (
                            <>
                                <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-8.707l-3-3a1 1 0 00-1.414 1.414L10.586 9H7a1 1 0 100 2h3.586l-1.293 1.293a1 1 0 101.414 1.414l3-3a1 1 0 000-1.414z" clipRule="evenodd" />
                                </svg>
                                <span>Connect with {app.name}</span>
                            </>
                        )}
                    </button>
                </div>
            </div>
        </div>
    );
};

export default ConnectModal;
