
import React, { useState, useEffect } from 'react';
import type { Endpoint } from '../types';

interface EditParameterModalProps {
    appId: string;
    endpoint: Endpoint;
    originalParameters: { [key: string]: string };
    onClose: () => void;
    onSave: (appId: string, endpointId: string, newParams: { [key: string]: string }) => void;
}

interface Param {
    id: string;
    key: string;
    value: string;
    isCustom: boolean;
}

const EditParameterModal: React.FC<EditParameterModalProps> = ({ appId, endpoint, originalParameters, onClose, onSave }) => {
    const [params, setParams] = useState<Param[]>([]);

    useEffect(() => {
        const defaultParamKeys = Object.keys(originalParameters);
        const currentParams = endpoint.parameters || {};
        const initialParams: Param[] = [];

        defaultParamKeys.forEach((key) => {
            initialParams.push({
                id: `default-${key}`,
                key: key,
                value: currentParams[key] ?? originalParameters[key],
                isCustom: false,
            });
        });

        Object.entries(currentParams).forEach(([key, value]) => {
            if (!defaultParamKeys.includes(key)) {
                initialParams.push({
                    id: `custom-${key}-${Math.random()}`,
                    key: key,
                    value: value,
                    isCustom: true,
                });
            }
        });
        
        setParams(initialParams);
    }, [endpoint, originalParameters]);

    const handleParamChange = (id: string, field: 'key' | 'value', value: string) => {
        setParams(prev => prev.map(p => p.id === id ? { ...p, [field]: value } : p));
    };
    
    const handleAddParam = () => {
        const newParam: Param = {
            id: `custom-new-${Date.now()}`,
            key: '',
            value: '',
            isCustom: true,
        };
        setParams(prev => [...prev, newParam]);
    };

    const handleRemoveParam = (id: string) => {
        setParams(prev => prev.filter(p => p.id !== id));
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        const newParamsObject = params.reduce((acc, param) => {
            if (param.key.trim()) {
                acc[param.key.trim()] = param.value;
            }
            return acc;
        }, {} as { [key: string]: string });
        onSave(appId, endpoint.id, newParamsObject);
    };

    return (
        <div className="fixed inset-0 bg-black bg-opacity-60 flex items-center justify-center z-50 transition-opacity duration-300">
            <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl w-full max-w-2xl mx-4 p-8 transform transition-all duration-300">
                <div className="flex justify-between items-start mb-6">
                    <div>
                        <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Edit Parameters</h2>
                        <p className="text-gray-500 dark:text-gray-400 mt-1 font-mono text-sm">{endpoint.name}</p>
                    </div>
                    <button onClick={onClose} className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200">
                        <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </button>
                </div>
                <form onSubmit={handleSubmit}>
                    <div className="space-y-3 max-h-[50vh] overflow-y-auto pr-2 pb-4">
                        {params.length > 0 ? (
                            params.map((param) => (
                                <div key={param.id} className="flex items-center space-x-2 animate-fade-in-fast">
                                    <div className="flex-1">
                                        {param.isCustom ? (
                                            <input
                                                type="text"
                                                placeholder="Parameter Name"
                                                value={param.key}
                                                onChange={(e) => handleParamChange(param.id, 'key', e.target.value)}
                                                className="w-full px-3 py-2 bg-gray-50 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-1 focus:ring-yellow-400 focus:border-yellow-400 transition"
                                            />
                                        ) : (
                                            <div className="w-full px-3 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 capitalize truncate">
                                                {param.key.replace(/([A-Z])/g, ' $1')}
                                            </div>
                                        )}
                                    </div>
                                    <div className="flex-1">
                                         <input
                                            type="text"
                                            id={param.id}
                                            placeholder="Parameter Value"
                                            value={param.value}
                                            onChange={(e) => handleParamChange(param.id, 'value', e.target.value)}
                                            className="w-full px-3 py-2 bg-gray-50 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-1 focus:ring-yellow-400 focus:border-yellow-400 transition"
                                        />
                                    </div>
                                    <div className="w-10 flex-shrink-0 text-center">
                                        {param.isCustom && (
                                            <button type="button" onClick={() => handleRemoveParam(param.id)} className="text-gray-400 hover:text-red-500 p-1" aria-label="Remove Parameter">
                                                <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                                                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                                                </svg>
                                            </button>
                                        )}
                                    </div>
                                </div>
                            ))
                        ) : (
                            <p className="text-center text-gray-500 dark:text-gray-400 py-4">No parameters configured. Add one below.</p>
                        )}
                         <button
                            type="button"
                            onClick={handleAddParam}
                            className="mt-4 flex items-center space-x-2 text-sm font-medium text-yellow-500 dark:text-yellow-400 hover:text-yellow-600 dark:hover:text-yellow-300 transition-colors"
                        >
                            <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                                <path fillRule="evenodd" d="M10 3a1 1 0 011 1v5h5a1 1 0 110 2h-5v5a1 1 0 11-2 0v-5H4a1 1 0 110-2h5V4a1 1 0 011-1z" clipRule="evenodd" />
                            </svg>
                            <span>Add Custom Parameter</span>
                        </button>
                    </div>
                    <div className="flex justify-end space-x-4 mt-8 pt-6 border-t border-gray-200 dark:border-gray-700">
                        <button type="button" onClick={onClose} className="px-6 py-2 text-gray-700 dark:text-gray-300 bg-gray-200 dark:bg-gray-600 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-500 transition-colors">
                            Cancel
                        </button>
                        <button 
                            type="submit"
                            className="px-6 py-2 bg-yellow-400 text-gray-900 font-bold rounded-lg hover:bg-yellow-500 transition-colors"
                        >
                            Save Changes
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

const style = document.createElement('style');
style.textContent = `
    @keyframes fade-in-fast {
        from { opacity: 0; transform: translateY(-5px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .animate-fade-in-fast {
        animation: fade-in-fast 0.2s ease-out forwards;
    }
`;
document.head.append(style);

export default EditParameterModal;
