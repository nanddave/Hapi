import React, { useState, useCallback } from 'react';
import type { User, TeamMember, Application, UserRole } from '../types';
import InviteMemberModal from './InviteMemberModal';
import PermissionsModal from './PermissionsModal';

interface TeamManagementPageProps {
    user: User;
    teamMembers: TeamMember[];
    setTeamMembers: React.Dispatch<React.SetStateAction<TeamMember[]>>;
    applications: Application[];
    onNavigate: (view: 'landing') => void;
}

const TeamManagementPage: React.FC<TeamManagementPageProps> = ({ user, teamMembers, setTeamMembers, applications, onNavigate }) => {
    const [isInviteModalOpen, setInviteModalOpen] = useState(false);
    const [editingMember, setEditingMember] = useState<TeamMember | null>(null);

    const handleInviteMember = useCallback((email: string, role: UserRole) => {
        // In a real app, you'd get the name after they accept the invite
        const name = email.split('@')[0];
        const newMember: TeamMember = {
            id: `member-${Date.now()}`,
            name: name.charAt(0).toUpperCase() + name.slice(1),
            email,
            role,
            permissions: new Set(),
        };
        setTeamMembers(prev => [...prev, newMember]);
    }, [setTeamMembers]);
    
    const handleSavePermissions = useCallback((memberId: string, permissions: Set<string>) => {
        setTeamMembers(prev => 
            prev.map(member => 
                member.id === memberId ? { ...member, permissions } : member
            )
        );
    }, [setTeamMembers]);

    return (
        <div className="max-w-4xl mx-auto">
            <button 
                onClick={() => onNavigate('landing')}
                className="mb-6 text-sm text-yellow-500 dark:text-yellow-400 hover:underline flex items-center space-x-1"
            >
                 <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M12.707 5.293a1 1 0 010 1.414L9.414 10l3.293 3.293a1 1 0 01-1.414 1.414l-4-4a1 1 0 010-1.414l4-4a1 1 0 011.414 0z" clipRule="evenodd" />
                </svg>
                <span>Back to Home</span>
            </button>
            <div className="flex justify-between items-center mb-8">
                <div>
                    <h1 className="text-3xl sm:text-4xl font-extrabold text-gray-900 dark:text-white">{user.organizationName}</h1>
                    <p className="text-gray-500 dark:text-gray-400 mt-1">Manage your team members and their permissions.</p>
                </div>
                <button 
                    onClick={() => setInviteModalOpen(true)}
                    className="px-4 py-2 bg-yellow-400 text-gray-900 font-bold rounded-lg hover:bg-yellow-500 transition-colors flex items-center space-x-2"
                >
                    <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor"><path d="M8 9a3 3 0 100-6 3 3 0 000 6zM8 11a6 6 0 016 6H2a6 6 0 016-6zM16 11a1 1 0 100-2h-1v-1a1 1 0 10-2 0v1h-1a1 1 0 100 2h1v1a1 1 0 102 0v-1h1z" /></svg>
                    <span>Invite Member</span>
                </button>
            </div>

            <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg overflow-hidden">
                <div className="overflow-x-auto">
                    <table className="w-full text-left">
                        <thead className="bg-gray-50 dark:bg-gray-700/50">
                            <tr>
                                <th className="p-4 font-semibold text-gray-600 dark:text-gray-300">Name</th>
                                <th className="p-4 font-semibold text-gray-600 dark:text-gray-300">Role</th>
                                <th className="p-4 font-semibold text-gray-600 dark:text-gray-300">App Access</th>
                                <th className="p-4 font-semibold text-gray-600 dark:text-gray-300"></th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
                            {teamMembers.map(member => (
                                <tr key={member.id} className="hover:bg-gray-50 dark:hover:bg-gray-700/50">
                                    <td className="p-4">
                                        <div className="font-medium text-gray-900 dark:text-white">{member.name}</div>
                                        <div className="text-sm text-gray-500 dark:text-gray-400">{member.email}</div>
                                    </td>
                                    <td className="p-4">
                                        <span className={`px-2 py-1 text-xs font-semibold rounded-full ${member.role === 'Admin' ? 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-300' : 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-300'}`}>
                                            {member.role}
                                        </span>
                                    </td>
                                    <td className="p-4 text-sm text-gray-600 dark:text-gray-300">
                                        {member.role === 'Admin' ? 'All' : `${member.permissions.size} of ${applications.length}`}
                                    </td>
                                    <td className="p-4 text-right">
                                        <button 
                                            onClick={() => setEditingMember(member)}
                                            className="text-yellow-500 dark:text-yellow-400 hover:text-yellow-600 dark:hover:text-yellow-300 font-medium"
                                        >
                                            Manage Permissions
                                        </button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>

            {isInviteModalOpen && (
                <InviteMemberModal 
                    onClose={() => setInviteModalOpen(false)}
                    onInvite={handleInviteMember}
                />
            )}
            {editingMember && (
                <PermissionsModal
                    member={editingMember}
                    applications={applications}
                    onClose={() => setEditingMember(null)}
                    onSave={handleSavePermissions}
                />
            )}
        </div>
    );
};

export default TeamManagementPage;