import React, { useState, useRef, useEffect } from 'react';
import type { User } from '../types';

interface HeaderProps {
    user: User | null;
    onNavigate: (view: 'landing' | 'dashboard' | 'signup' | 'team') => void;
    onSignOut: () => void;
}

const Header: React.FC<HeaderProps> = ({ user, onNavigate, onSignOut }) => {
    const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
    const [isProfileMenuOpen, setIsProfileMenuOpen] = useState(false);
    const profileMenuRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (profileMenuRef.current && !profileMenuRef.current.contains(event.target as Node)) {
                setIsProfileMenuOpen(false);
            }
        };
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    const getInitials = (name: string) => {
        const names = name.split(' ');
        return names.length > 1 ? `${names[0][0]}${names[1][0]}` : names[0].substring(0, 2);
    };

    const renderAuthControls = () => {
        if (user) {
            return (
                <div className="relative" ref={profileMenuRef}>
                    <button onClick={() => setIsProfileMenuOpen(!isProfileMenuOpen)} className="flex items-center justify-center h-10 w-10 bg-yellow-400 text-gray-900 rounded-full font-bold text-sm focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-yellow-500 dark:focus:ring-offset-gray-800">
                        {getInitials(user.name)}
                    </button>
                    {isProfileMenuOpen && (
                        <div className="origin-top-right absolute right-0 mt-2 w-48 rounded-md shadow-lg py-1 bg-white dark:bg-gray-700 ring-1 ring-black ring-opacity-5 focus:outline-none z-50">
                            <div className="px-4 py-3 border-b border-gray-200 dark:border-gray-600">
                                <p className="text-sm text-gray-900 dark:text-white font-semibold truncate">{user.name}</p>
                                <p className="text-sm text-gray-500 dark:text-gray-400 truncate">{user.email}</p>
                            </div>
                            <a href="#" onClick={(e) => { e.preventDefault(); onNavigate('landing'); setIsProfileMenuOpen(false); }} className="block px-4 py-2 text-sm text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-600">Connect Apps</a>
                            <a href="#" onClick={(e) => { e.preventDefault(); onNavigate('dashboard'); setIsProfileMenuOpen(false); }} className="block px-4 py-2 text-sm text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-600">Dashboard</a>
                            {user.accountType === 'organization' && (
                                <a href="#" onClick={(e) => { e.preventDefault(); onNavigate('team'); setIsProfileMenuOpen(false); }} className="block px-4 py-2 text-sm text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-600">Manage Team</a>
                            )}
                            <div className="border-t border-gray-200 dark:border-gray-600 my-1"></div>
                            <a href="#" onClick={(e) => { e.preventDefault(); onSignOut(); setIsProfileMenuOpen(false); }} className="block px-4 py-2 text-sm text-red-600 dark:text-red-400 hover:bg-gray-100 dark:hover:bg-gray-600">Sign Out</a>
                        </div>
                    )}
                </div>
            );
        }
        return (
            <>
                <button onClick={() => alert('Sign in is coming soon!')} className="text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white text-sm font-medium transition-colors">Sign In</button>
                <button onClick={() => onNavigate('signup')} className="bg-yellow-400 text-gray-900 px-4 py-2 rounded-md text-sm font-bold hover:bg-yellow-500 transition-colors">Sign Up</button>
            </>
        );
    };

    return (
        <header className="bg-white/70 dark:bg-gray-800/70 backdrop-blur-lg sticky top-0 z-50 border-b border-gray-200 dark:border-gray-700">
            <div className="container mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex items-center justify-between h-16">
                    <div className="flex-shrink-0">
                        <a href="#" onClick={(e) => { e.preventDefault(); onNavigate('landing'); }} className="flex items-center space-x-2">
                            <svg xmlns="http://www.w3.org/2000/svg" className="h-8 w-8 text-yellow-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                            </svg>
                            <span className="text-2xl font-bold text-gray-900 dark:text-white">API Unifier</span>
                        </a>
                    </div>

                    <nav className="hidden md:flex items-center space-x-8">
                        <a href="#" className="text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white text-sm font-medium transition-colors">Features</a>
                        <a href="#" className="text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white text-sm font-medium transition-colors">Docs</a>
                        <a href="#" className="text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white text-sm font-medium transition-colors">Pricing</a>
                    </nav>

                    <div className="hidden md:flex items-center space-x-4">
                        {renderAuthControls()}
                    </div>

                    <div className="md:hidden flex items-center">
                        <button
                            onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
                            type="button"
                            className="inline-flex items-center justify-center p-2 rounded-md text-gray-500 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-inset focus:ring-yellow-400"
                        >
                            {isMobileMenuOpen ? ( <svg className="block h-6 w-6" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" /></svg> ) : ( <svg className="block h-6 w-6" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 6h16M4 12h16M4 18h16" /></svg> )}
                        </button>
                    </div>
                </div>
            </div>

            {isMobileMenuOpen && (
                <div className="md:hidden" id="mobile-menu">
                    <div className="px-2 pt-2 pb-3 space-y-1 sm:px-3 bg-white dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700">
                        <a href="#" className="text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700 block px-3 py-2 rounded-md text-base font-medium">Features</a>
                        <a href="#" className="text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700 block px-3 py-2 rounded-md text-base font-medium">Docs</a>
                        <a href="#" className="text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700 block px-3 py-2 rounded-md text-base font-medium">Pricing</a>
                        <div className="border-t border-gray-200 dark:border-gray-700 my-2"></div>
                        {user ? (
                             <>
                                <a href="#" onClick={(e) => { e.preventDefault(); onNavigate('landing'); setIsMobileMenuOpen(false); }} className="text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700 block px-3 py-2 rounded-md text-base font-medium">Connect Apps</a>
                                <a href="#" onClick={(e) => { e.preventDefault(); onNavigate('dashboard'); setIsMobileMenuOpen(false); }} className="text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700 block px-3 py-2 rounded-md text-base font-medium">Dashboard</a>
                                {user.accountType === 'organization' && (
                                     <a href="#" onClick={(e) => { e.preventDefault(); onNavigate('team'); setIsMobileMenuOpen(false); }} className="text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700 block px-3 py-2 rounded-md text-base font-medium">Manage Team</a>
                                )}
                                <div className="border-t border-gray-200 dark:border-gray-700 my-2"></div>
                                <a href="#" onClick={(e) => { e.preventDefault(); onSignOut(); setIsMobileMenuOpen(false); }} className="text-red-600 dark:text-red-400 hover:bg-gray-100 dark:hover:bg-gray-700 block px-3 py-2 rounded-md text-base font-medium">Sign Out</a>
                            </>
                        ) : (
                            <>
                                <a href="#" onClick={() => alert('Sign in coming soon!')} className="text-gray-700 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700 block px-3 py-2 rounded-md text-base font-medium">Sign In</a>
                                <a href="#" onClick={() => { onNavigate('signup'); setIsMobileMenuOpen(false); }} className="bg-yellow-400 text-gray-900 block px-3 py-2 rounded-md text-base font-bold text-center hover:bg-yellow-500">Sign Up</a>
                            </>
                        )}
                    </div>
                </div>
            )}
        </header>
    );
};

export default Header;
