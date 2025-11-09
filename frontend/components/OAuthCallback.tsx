/**
 * OAuth Callback Handler
 * Handles the OAuth redirect and displays success/error messages
 */

import React, { useEffect, useState } from 'react';

interface OAuthCallbackProps {
  onSuccess: () => void;
  onNavigate: (view: 'landing' | 'dashboard') => void;
}

const OAuthCallback: React.FC<OAuthCallbackProps> = ({ onSuccess, onNavigate }) => {
  const [status, setStatus] = useState<'processing' | 'success' | 'error'>('processing');
  const [message, setMessage] = useState('Processing OAuth callback...');
  const [connectorName, setConnectorName] = useState('');

  useEffect(() => {
    const handleCallback = async () => {
      try {
        // Get URL parameters
        const params = new URLSearchParams(window.location.search);
        const code = params.get('code');
        const state = params.get('state');
        const error = params.get('error');

        // Check for OAuth error
        if (error) {
          setStatus('error');
          setMessage(`OAuth error: ${error}`);
          return;
        }

        // Validate we have code and state
        if (!code || !state) {
          setStatus('error');
          setMessage('Invalid OAuth callback: missing code or state');
          return;
        }

        // Get stored state and app info
        const storedState = localStorage.getItem('oauth_state');
        const connectingApp = localStorage.getItem('connecting_app');

        if (storedState !== state) {
          setStatus('error');
          setMessage('OAuth state mismatch. Please try again.');
          return;
        }

        // Set connector name
        setConnectorName(connectingApp || 'application');

        // The backend handles the actual callback at /api/v1/oauth/callback
        // It will automatically create the connector in the database
        // The backend endpoint was already called by the redirect
        
        // Just show success and redirect
        setStatus('success');
        setMessage(`Successfully connected ${connectingApp}! Redirecting to dashboard...`);

        // Clean up localStorage
        localStorage.removeItem('oauth_state');
        localStorage.removeItem('connecting_app');

        // Call success callback
        onSuccess();

        // Redirect to dashboard after 2 seconds
        setTimeout(() => {
          onNavigate('dashboard');
        }, 2000);

      } catch (err: any) {
        console.error('OAuth callback error:', err);
        setStatus('error');
        setMessage(err.message || 'Failed to process OAuth callback');
      }
    };

    handleCallback();
  }, [onSuccess, onNavigate]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900">
      <div className="max-w-md w-full mx-4">
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-8 text-center">
          {status === 'processing' && (
            <>
              <div className="flex justify-center mb-6">
                <svg 
                  className="animate-spin h-12 w-12 text-yellow-400" 
                  xmlns="http://www.w3.org/2000/svg" 
                  fill="none" 
                  viewBox="0 0 24 24"
                >
                  <circle 
                    className="opacity-25" 
                    cx="12" 
                    cy="12" 
                    r="10" 
                    stroke="currentColor" 
                    strokeWidth="4"
                  ></circle>
                  <path 
                    className="opacity-75" 
                    fill="currentColor" 
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  ></path>
                </svg>
              </div>
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
                Connecting...
              </h2>
              <p className="text-gray-600 dark:text-gray-400">
                {message}
              </p>
            </>
          )}

          {status === 'success' && (
            <>
              <div className="flex justify-center mb-6">
                <svg 
                  className="h-16 w-16 text-green-500" 
                  xmlns="http://www.w3.org/2000/svg" 
                  fill="none" 
                  viewBox="0 0 24 24" 
                  stroke="currentColor"
                >
                  <path 
                    strokeLinecap="round" 
                    strokeLinejoin="round" 
                    strokeWidth={2} 
                    d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" 
                  />
                </svg>
              </div>
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
                Success!
              </h2>
              <p className="text-gray-600 dark:text-gray-400">
                {message}
              </p>
              <p className="mt-4 text-sm text-gray-500 dark:text-gray-400">
                {connectorName && `${connectorName.toUpperCase()} has been connected to your account.`}
              </p>
            </>
          )}

          {status === 'error' && (
            <>
              <div className="flex justify-center mb-6">
                <svg 
                  className="h-16 w-16 text-red-500" 
                  xmlns="http://www.w3.org/2000/svg" 
                  fill="none" 
                  viewBox="0 0 24 24" 
                  stroke="currentColor"
                >
                  <path 
                    strokeLinecap="round" 
                    strokeLinejoin="round" 
                    strokeWidth={2} 
                    d="M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z" 
                  />
                </svg>
              </div>
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
                Connection Failed
              </h2>
              <p className="text-gray-600 dark:text-gray-400 mb-6">
                {message}
              </p>
              <button
                onClick={() => onNavigate('landing')}
                className="px-6 py-3 bg-yellow-400 text-gray-900 font-bold rounded-lg hover:bg-yellow-500 transition-colors"
              >
                Back to Home
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default OAuthCallback;

