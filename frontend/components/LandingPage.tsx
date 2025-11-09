import React, { useState, useCallback, useMemo } from 'react';
import type { Application, ConnectedApplication, User } from '../types';

interface LandingPageProps {
    user: User | null;
    applications: Application[];
    onGetApiKey: (connectedApps: ConnectedApplication[]) => void;
}

interface CustomField {
    id: string;
    key: string;
    value: string;
}

interface Connector {
    id:string;
    name: string;
    apiKey: string;
    status: 'pending' | 'connected';
    customFields: CustomField[];
}

const LandingPage: React.FC<LandingPageProps> = ({ user, applications, onGetApiKey }) => {
    const [selectedAppIds, setSelectedAppIds] = useState<Set<string>>(new Set());
    const [connectors, setConnectors] = useState<{ [appId: string]: Connector[] }>({});

    const handleToggle = useCallback((appId: string) => {
        setSelectedAppIds(prev => {
            const newSet = new Set(prev);
            if (newSet.has(appId)) {
                newSet.delete(appId);
                setConnectors(currentConnectors => {
                    const newConnectors = { ...currentConnectors };
                    delete newConnectors[appId];
                    return newConnectors;
                });
            } else {
                newSet.add(appId);
                setConnectors(currentConnectors => ({
                    ...currentConnectors,
                    [appId]: [
                        { id: `${appId}-${Date.now()}`, name: 'Connection #1', apiKey: '', status: 'pending', customFields: [] },
                    ]
                }));
            }
            return newSet;
        });
    }, []);

    const handleFieldChange = useCallback((appId: string, connectorId: string, field: 'name' | 'apiKey', value: string) => {
        setConnectors(prev => {
            const appConnectors = (prev[appId] || []).map(c => {
                if (c.id === connectorId) {
                    const updatedConnector = { ...c, [field]: value };
                    // Reset status if key is changed after being connected
                    if (field === 'apiKey' && c.status === 'connected') {
                        updatedConnector.status = 'pending';
                    }
                    return updatedConnector;
                }
                return c;
            });
            return { ...prev, [appId]: appConnectors };
        });
    }, []);
    
    const handleConnect = useCallback((appId: string, connectorId: string) => {
        setConnectors(prev => {
            const appConnectors = (prev[appId] || []).map(c => {
                if (c.id === connectorId && c.apiKey) {
                    // Fix: Explicitly type the new object as Connector to prevent type widening issues.
                    const updatedConnector: Connector = { ...c, status: 'connected' };
                    return updatedConnector;
                }
                return c;
            });
            return { ...prev, [appId]: appConnectors };
        });
    }, []);

    const handleAddConnector = useCallback((appId: string) => {
        setConnectors(prev => {
            const appConnectors = prev[appId] || [];
            const newConnector: Connector = {
                id: `${appId}-${Date.now()}`,
                name: `Connection #${appConnectors.length + 1}`,
                apiKey: '',
                status: 'pending',
                customFields: []
            };
            return { ...prev, [appId]: [...appConnectors, newConnector] };
        });
    }, []);

    const handleRemoveConnector = useCallback((appId: string, connectorId: string) => {
        setConnectors(prev => {
            const newConnectorsState = { ...prev };
            const appConnectors = (newConnectorsState[appId] || []).filter(c => c.id !== connectorId);

            if (appConnectors.length === 0) {
                // If last connector is removed, toggle off the app
                delete newConnectorsState[appId];
                setSelectedAppIds(currentSelected => {
                    const newSet = new Set(currentSelected);
                    newSet.delete(appId);
                    return newSet;
                });
            } else {
                newConnectorsState[appId] = appConnectors;
            }
            return newConnectorsState;
        });
    }, []);

    const handleAddCustomField = useCallback((appId: string, connectorId: string) => {
        setConnectors(prev => {
            const appConnectors = (prev[appId] || []).map(c => {
                if (c.id === connectorId) {
                    const newField: CustomField = { id: `cf-${Date.now()}`, key: '', value: '' };
                    return { ...c, customFields: [...c.customFields, newField] };
                }
                return c;
            });
            return { ...prev, [appId]: appConnectors };
        });
    }, []);

    const handleCustomFieldChange = useCallback((appId: string, connectorId: string, fieldId: string, field: 'key' | 'value', value: string) => {
        setConnectors(prev => {
            const appConnectors = (prev[appId] || []).map(c => {
                if (c.id === connectorId) {
                    const updatedCustomFields = c.customFields.map(cf => {
                        if (cf.id === fieldId) {
                            return { ...cf, [field]: value };
                        }
                        return cf;
                    });
                    return { ...c, customFields: updatedCustomFields };
                }
                return c;
            });
            return { ...prev, [appId]: appConnectors };
        });
    }, []);

    const handleRemoveCustomField = useCallback((appId: string, connectorId: string, fieldId: string) => {
        setConnectors(prev => {
            const appConnectors = (prev[appId] || []).map(c => {
                if (c.id === connectorId) {
                    return { ...c, customFields: c.customFields.filter(cf => cf.id !== fieldId) };
                }
                return c;
            });
            return { ...prev, [appId]: appConnectors };
        });
    }, []);


    const handleGetApiKeyClick = useCallback(() => {
        const appsToConnect: ConnectedApplication[] = [];
        Object.keys(connectors).forEach(appId => {
            const appDefinition = applications.find(app => app.id === appId);
            if (!appDefinition) return;
    
            const connectedInstances = connectors[appId].filter(c => c.status === 'connected' && c.apiKey);
            
            connectedInstances.forEach(connector => {
                const customFieldsObject = connector.customFields.reduce((acc, field) => {
                    if (field.key) { // only add if key is not empty
                        acc[field.key] = field.value;
                    }
                    return acc;
                }, {} as { [key: string]: string });

                appsToConnect.push({
                    ...appDefinition,
                    originalId: appDefinition.id,
                    id: connector.id, // Use the unique connector ID
                    name: connector.name || appDefinition.name, // Use custom name or fallback
                    apiKey: connector.apiKey,
                    customFields: customFieldsObject,
                    selectedEndpointIds: new Set<string>(),
                });
            });
        });
        onGetApiKey(appsToConnect);
    }, [applications, connectors, onGetApiKey]);

    const connectedCount = useMemo(() => {
        return Object.values(connectors).flat().filter(c => c.status === 'connected').length;
    }, [connectors]);

    return (
        <div className="max-w-3xl mx-auto">
            <div className="text-center mb-12">
                 {user && <p className="text-lg text-gray-600 dark:text-gray-300 mb-4">Welcome back, {user.name}!</p>}
                <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold text-gray-900 dark:text-white tracking-tight">
                    One API Key to <span className="text-yellow-400">Rule Them All</span>
                </h1>
                <p className="mt-4 max-w-2xl mx-auto text-lg sm:text-xl text-gray-500 dark:text-gray-400">
                    Unify your application stack with a single secure API—just select, authenticate, and integrate.
                </p>
            </div>
            
            <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6 space-y-4">
                 <h2 className="text-2xl font-bold text-gray-800 dark:text-gray-200 border-b dark:border-gray-700 pb-4">Select applications to connect:</h2>
                {applications.map(app => (
                    <AppListItem
                        key={app.id}
                        app={app}
                        isSelected={selectedAppIds.has(app.id)}
                        connectors={connectors[app.id] || []}
                        onToggle={() => handleToggle(app.id)}
                        onFieldChange={(connectorId, field, value) => handleFieldChange(app.id, connectorId, field, value)}
                        onConnect={(connectorId) => handleConnect(app.id, connectorId)}
                        onAddConnector={() => handleAddConnector(app.id)}
                        onRemoveConnector={(connectorId) => handleRemoveConnector(app.id, connectorId)}
                        onAddCustomField={(connectorId) => handleAddCustomField(app.id, connectorId)}
                        onCustomFieldChange={(connectorId, fieldId, field, value) => handleCustomFieldChange(app.id, connectorId, fieldId, field, value)}
                        onRemoveCustomField={(connectorId, fieldId) => handleRemoveCustomField(app.id, connectorId, fieldId)}
                    />
                ))}
            </div>

            <div className="mt-12 text-center sticky bottom-4">
                <button
                    onClick={handleGetApiKeyClick}
                    disabled={connectedCount === 0}
                    className="px-12 py-4 bg-yellow-400 text-gray-900 font-bold text-lg rounded-full shadow-lg hover:bg-yellow-500 disabled:bg-gray-400 disabled:cursor-not-allowed transform hover:scale-105 transition-all duration-300 focus:outline-none focus:ring-4 focus:ring-yellow-300 dark:focus:ring-yellow-800"
                >
                    Get API Key ({connectedCount})
                </button>
            </div>
        </div>
    );
};

interface AppListItemProps {
    app: Application;
    isSelected: boolean;
    connectors: Connector[];
    onToggle: () => void;
    onFieldChange: (connectorId: string, field: 'name' | 'apiKey', value: string) => void;
    onConnect: (connectorId: string) => void;
    onAddConnector: () => void;
    onRemoveConnector: (connectorId: string) => void;
    onAddCustomField: (connectorId: string) => void;
    onCustomFieldChange: (connectorId: string, fieldId: string, field: 'key' | 'value', value: string) => void;
    onRemoveCustomField: (connectorId: string, fieldId: string) => void;
}

const AppListItem: React.FC<AppListItemProps> = ({ 
    app, isSelected, connectors, onToggle, onFieldChange, onConnect, 
    onAddConnector, onRemoveConnector, onAddCustomField, onCustomFieldChange, onRemoveCustomField 
}) => {
    return (
        <div className="p-4 rounded-lg transition-colors duration-200 border border-transparent hover:bg-gray-50 dark:hover:bg-gray-700/50">
            <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4">
                    <div className="w-10 h-10">{app.logo}</div>
                    <span className="font-semibold text-lg text-gray-800 dark:text-white">{app.name}</span>
                </div>
                <ToggleSwitch checked={isSelected} onChange={onToggle} />
            </div>
            {isSelected && (
                <div className="mt-4 pl-14 animate-fade-in space-y-4">
                    {connectors.map((connector) => (
                         <ConnectorFormItem
                            key={connector.id}
                            connector={connector}
                            canRemove={connectors.length > 1}
                            onFieldChange={(field, value) => onFieldChange(connector.id, field, value)}
                            onConnect={() => onConnect(connector.id)}
                            onRemove={() => onRemoveConnector(connector.id)}
                            onAddCustomField={() => onAddCustomField(connector.id)}
                            onCustomFieldChange={(fieldId, field, value) => onCustomFieldChange(connector.id, fieldId, field, value)}
                            onRemoveCustomField={(fieldId) => onRemoveCustomField(connector.id, fieldId)}
                         />
                    ))}
                    <div className="pt-2">
                        <button onClick={onAddConnector} className="flex items-center space-x-2 text-yellow-500 dark:text-yellow-400 hover:text-yellow-600 dark:hover:text-yellow-300 font-medium text-sm transition-colors">
                             <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                                <path fillRule="evenodd" d="M10 3a1 1 0 011 1v5h5a1 1 0 110 2h-5v5a1 1 0 11-2 0v-5H4a1 1 0 110-2h5V4a1 1 0 011-1z" clipRule="evenodd" />
                            </svg>
                            <span>Add Connection</span>
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
};


interface ConnectorFormItemProps {
    connector: Connector;
    canRemove: boolean;
    onFieldChange: (field: 'name' | 'apiKey', value: string) => void;
    onConnect: () => void;
    onRemove: () => void;
    onAddCustomField: () => void;
    onCustomFieldChange: (fieldId: string, field: 'key' | 'value', value: string) => void;
    onRemoveCustomField: (fieldId: string) => void;
}

const ConnectorFormItem: React.FC<ConnectorFormItemProps> = ({ 
    connector, canRemove, onFieldChange, onConnect, onRemove, 
    onAddCustomField, onCustomFieldChange, onRemoveCustomField 
}) => {
    const [isKeyVisible, setIsKeyVisible] = useState(false);

    return (
        <div className="p-4 bg-gray-50 dark:bg-gray-900/50 rounded-lg border border-gray-200 dark:border-gray-700 space-y-3">
            <div className="flex justify-between items-start">
                <div className="flex-grow">
                     <label htmlFor={`${connector.id}-name`} className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                        Connection Name
                    </label>
                    <input
                        type="text"
                        id={`${connector.id}-name`}
                        value={connector.name}
                        onChange={(e) => onFieldChange('name', e.target.value)}
                        className="w-full px-3 py-2 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-1 focus:ring-yellow-400 focus:border-yellow-400 transition"
                        placeholder="e.g., Personal Account"
                        disabled={connector.status === 'connected'}
                    />
                </div>
                {canRemove && (
                     <button onClick={onRemove} className="ml-4 mt-7 text-gray-400 hover:text-red-500" aria-label="Remove Connection">
                        <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                          <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM7 9a1 1 0 000 2h6a1 1 0 100-2H7z" clipRule="evenodd" />
                        </svg>
                     </button>
                )}
            </div>
            <div className="flex items-end space-x-2">
                <div className="flex-grow space-y-3">
                    <div>
                        <div className="flex justify-between items-center mb-1">
                            <label htmlFor={connector.id} className="block text-sm font-medium text-gray-700 dark:text-gray-300">
                                Token / Key
                            </label>
                            <button 
                                type="button" 
                                onClick={onAddCustomField} 
                                className="flex items-center space-x-1 text-xs text-yellow-500 dark:text-yellow-400 font-medium hover:text-yellow-600 dark:hover:text-yellow-300 disabled:opacity-50 transition-colors"
                                disabled={connector.status === 'connected'}
                            >
                                <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor"><path fillRule="evenodd" d="M10 3a1 1 0 011 1v5h5a1 1 0 110 2h-5v5a1 1 0 11-2 0v-5H4a1 1 0 110-2h5V4a1 1 0 011-1z" clipRule="evenodd" /></svg>
                                <span>Add Custom Field</span>
                            </button>
                        </div>
                        <div className="relative">
                            <input
                                type={isKeyVisible ? 'text' : 'password'}
                                id={connector.id}
                                value={connector.apiKey}
                                onChange={(e) => onFieldChange('apiKey', e.target.value)}
                                className="w-full px-3 py-2 pr-10 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-1 focus:ring-yellow-400 focus:border-yellow-400 transition"
                                placeholder="Enter your Token / Key"
                                disabled={connector.status === 'connected'}
                            />
                            <button
                                type="button"
                                onClick={() => setIsKeyVisible(prev => !prev)}
                                className="absolute inset-y-0 right-0 flex items-center pr-3 text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 disabled:cursor-not-allowed"
                                aria-label={isKeyVisible ? "Hide key" : "Show key"}
                                disabled={connector.status === 'connected'}
                            >
                                {isKeyVisible ? (
                                    <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                                      <path fillRule="evenodd" d="M3.707 2.293a1 1 0 00-1.414 1.414l14 14a1 1 0 001.414-1.414l-1.473-1.473A10.014 10.014 0 0019.542 10C18.268 5.943 14.478 3 10 3a9.958 9.958 0 00-4.512 1.074l-1.78-1.781zM10 12a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd" />
                                      <path d="M2.999 10.002a9.958 9.958 0 012.252-4.512l1.473 1.473A4.002 4.002 0 0010 14a4.002 4.002 0 004.275-2.998l1.473 1.473A9.958 9.958 0 0110 17c-4.478 0-8.268-2.943-9.542-7 .384-1.223 1.15-2.316 2.1-3.228l1.44 1.44A9.923 9.923 0 002.999 10z" />
                                    </svg>
                                ) : (
                                    <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                                      <path d="M10 12a2 2 0 100-4 2 2 0 000 4z" />
                                      <path fillRule="evenodd" d="M.458 10C1.732 5.943 5.522 3 10 3s8.268 2.943 9.542 7c-1.274 4.057-5.022 7-9.542 7S1.732 14.057.458 10zM14 10a4 4 0 11-8 0 4 4 0 018 0z" clipRule="evenodd" />
                                    </svg>
                                )}
                            </button>
                        </div>
                    </div>
                     {connector.customFields.length > 0 && (
                        <div className="space-y-2 pt-3 border-t border-gray-200 dark:border-gray-600">
                            {connector.customFields.map((field) => (
                                <div key={field.id} className="flex items-center space-x-2 animate-fade-in">
                                    <input
                                        type="text"
                                        placeholder="Field Name"
                                        value={field.key}
                                        onChange={(e) => onCustomFieldChange(field.id, 'key', e.target.value)}
                                        className="w-1/3 px-3 py-2 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-1 focus:ring-yellow-400 focus:border-yellow-400 transition"
                                        disabled={connector.status === 'connected'}
                                    />
                                    <input
                                        type="text"
                                        placeholder="Field Value"
                                        value={field.value}
                                        onChange={(e) => onCustomFieldChange(field.id, 'value', e.target.value)}
                                        className="flex-grow px-3 py-2 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-1 focus:ring-yellow-400 focus:border-yellow-400 transition"
                                        disabled={connector.status === 'connected'}
                                    />
                                    <button 
                                        onClick={() => onRemoveCustomField(field.id)} 
                                        className="text-gray-400 hover:text-red-500 disabled:opacity-50"
                                        aria-label="Remove Custom Field"
                                        disabled={connector.status === 'connected'}
                                     >
                                        <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                                            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                                        </svg>
                                    </button>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
                <button 
                    onClick={onConnect}
                    disabled={!connector.apiKey || connector.status === 'connected'}
                    className="px-4 py-2 bg-yellow-400 text-gray-900 font-bold rounded-md hover:bg-yellow-500 disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center justify-center whitespace-nowrap self-end transition-colors"
                >
                    {connector.status === 'connected' ? 'Connected' : 'Connect'}
                </button>
            </div>
        </div>
    );
};


interface ToggleSwitchProps {
    checked: boolean;
    onChange: () => void;
}

const ToggleSwitch: React.FC<ToggleSwitchProps> = ({ checked, onChange }) => {
    return (
        <button
            type="button"
            role="switch"
            aria-checked={checked}
            onClick={onChange}
            className={`${checked ? 'bg-yellow-400' : 'bg-gray-200 dark:bg-gray-600'} relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-yellow-500 focus:ring-offset-2 dark:ring-offset-gray-800`}
        >
            <span
                aria-hidden="true"
                className={`${checked ? 'translate-x-5' : 'translate-x-0'} pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out`}
            />
        </button>
    );
};

// Add some simple CSS for the fade-in animation
const style = document.createElement('style');
style.textContent = `
    @keyframes fade-in {
        from { opacity: 0; transform: translateY(-10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .animate-fade-in {
        animation: fade-in 0.3s ease-out forwards;
    }
`;
document.head.append(style);


export default LandingPage;