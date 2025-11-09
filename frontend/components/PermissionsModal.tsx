import React, { useState, useCallback } from 'react';
import type { TeamMember, Application } from '../types';

interface PermissionsModalProps {
    member: TeamMember;
    applications: Application[];
    onClose: () => void;
    onSave: (memberId: string, permissions: Set<string>) => void;
}

const PermissionsModal: React.FC<PermissionsModalProps> = ({ member, applications, onClose, onSave }) => {
    const [permissions, setPermissions] = useState(() => new Set(member.permissions));

    const handleTogglePermission = useCallback((appId: string) => {
        setPermissions(prev => {
            const newSet = new Set(prev);
            if (newSet.has(appId)) {
                newSet.delete(appId);
            } else {
                newSet.add(appId);
            }
            return newSet;
        });
    }, []);

    const handleSave = () => {
        onSave(member.id, permissions);
        onClose();
    };
    
    const handleSelectAll = () => setPermissions(new Set(applications.map(app => app.id)));
    const handleDeselectAll = () => setPermissions(new Set());

    return (
        <div className="fixed inset-0 bg-black bg-opacity-60 flex items-center justify-center z-[60]">
            <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl w-full max-w-lg mx-4 p-8 transform transition-all duration-300 flex flex-col">
                <div className="flex justify-between items-start mb-6">
                    <div>
                        <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Manage Permissions</h2>
                        <p className="text-gray-500 dark:text-gray-400 mt-1">{member.name} ({member.email})</p>
                    </div>
                    <button onClick={onClose} className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200">
                        <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
                    </button>
                </div>
                
                 <div className="flex justify-between items-center mb-4 px-2">
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-400">Application Access:</p>
                    <div className="space-x-3">
                        <button onClick={handleSelectAll} className="text-xs font-medium text-yellow-500 dark:text-yellow-400 hover:underline">Select All</button>
                        <button onClick={handleDeselectAll} className="text-xs font-medium text-yellow-500 dark:text-yellow-400 hover:underline">Deselect All</button>
                    </div>
                </div>

                <div className="space-y-2 max-h-[50vh] overflow-y-auto pr-2 pb-4 border-t border-b border-gray-200 dark:border-gray-700 py-4">
                    {applications.map(app => (
                        <label key={app.id} htmlFor={`app-perm-${app.id}`} className="flex items-center space-x-4 p-3 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700/50 cursor-pointer transition-colors">
                            <input
                                type="checkbox"
                                id={`app-perm-${app.id}`}
                                checked={permissions.has(app.id)}
                                onChange={() => handleTogglePermission(app.id)}
                                disabled={member.role === 'Admin'}
                                className="h-5 w-5 rounded border-gray-300 text-yellow-500 focus:ring-yellow-400 disabled:opacity-50"
                            />
                             <div className="w-8 h-8">{app.logo}</div>
                            <span className={`font-medium text-gray-800 dark:text-gray-200 ${member.role === 'Admin' ? 'opacity-50' : ''}`}>{app.name}</span>
                        </label>
                    ))}
                     {member.role === 'Admin' && <p className="text-xs text-center text-gray-400 dark:text-gray-500 mt-2">Admins have access to all applications.</p>}
                </div>

                <div className="flex justify-end space-x-4 mt-8">
                    <button type="button" onClick={onClose} className="px-6 py-2 text-gray-700 dark:text-gray-300 bg-gray-200 dark:bg-gray-600 rounded-lg hover:bg-gray-300 dark:hover:bg-gray-500 transition-colors">Cancel</button>
                    <button type="button" onClick={handleSave} className="px-6 py-2 bg-yellow-400 text-gray-900 font-bold rounded-lg hover:bg-yellow-500 transition-colors">Save Permissions</button>
                </div>
            </div>
        </div>
    );
};

export default PermissionsModal;
