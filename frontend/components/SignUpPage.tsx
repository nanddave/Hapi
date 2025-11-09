import React, { useState } from 'react';
import type { User } from '../types';
import { authService } from '../services/auth';

interface SignUpPageProps {
  onSignUp: (user: User) => void;
  onNavigate: (view: 'landing') => void;
}

type SignUpStep = 'selection' | 'individual' | 'organization';

const SignUpPage: React.FC<SignUpPageProps> = ({ onSignUp, onNavigate }) => {
    const [step, setStep] = useState<SignUpStep>('selection');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string>('');

    const handleFormSubmit = async (e: React.FormEvent<HTMLFormElement>, accountType: 'individual' | 'organization') => {
        e.preventDefault();
        setLoading(true);
        setError('');

        const formData = new FormData(e.currentTarget);
        const name = formData.get('name') as string;
        const email = formData.get('email') as string;
        const password = formData.get('password') as string;
        const organizationName = formData.get('organizationName') as string | undefined;

        try {
            // Call backend registration API
            const response = await authService.register(email, password);

            // Create user object with backend data
            const newUser: User = {
                id: response.user.id,
                name: name,
                email: response.user.email,
                accountType,
                organizationName
            };

            // Store user info
            localStorage.setItem('user_name', name);
            if (organizationName) {
                localStorage.setItem('organization_name', organizationName);
            }

            onSignUp(newUser);
        } catch (err: any) {
            console.error('Registration error:', err);
            const errorMessage = err.response?.data?.detail || 'Registration failed. Please try again.';
            setError(errorMessage);
        } finally {
            setLoading(false);
        }
    };

    const renderSelection = () => (
        <div className="grid md:grid-cols-2 gap-8 animate-fade-in">
            <div 
                className="p-8 bg-white dark:bg-gray-800 rounded-xl shadow-lg text-center cursor-pointer border-2 border-transparent hover:border-yellow-400 transform hover:-translate-y-1 transition-all duration-300"
                onClick={() => setStep('individual')}
            >
                <h3 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">For Individuals</h3>
                <p className="text-gray-500 dark:text-gray-400">Get a single API key to streamline your personal projects and workflows.</p>
            </div>
            <div 
                className="p-8 bg-white dark:bg-gray-800 rounded-xl shadow-lg text-center cursor-pointer border-2 border-transparent hover:border-yellow-400 transform hover:-translate-y-1 transition-all duration-300"
                onClick={() => setStep('organization')}
            >
                <h3 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">For Organizations</h3>
                <p className="text-gray-500 dark:text-gray-400">Unify APIs for your whole team, with access controls and member management.</p>
            </div>
        </div>
    );

    const renderForm = (type: 'individual' | 'organization') => (
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-8 animate-fade-in">
            <button onClick={() => setStep('selection')} className="text-sm text-yellow-500 dark:text-yellow-400 hover:underline mb-6">&larr; Back to selection</button>
            <h2 className="text-3xl font-bold text-gray-900 dark:text-white mb-6 text-center">Create Your {type === 'individual' ? 'Individual' : 'Organization'} Account</h2>
            
            {error && (
                <div className="mb-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
                    <p className="text-sm text-red-600 dark:text-red-400">{error}</p>
                </div>
            )}

            <form className="space-y-4" onSubmit={(e) => handleFormSubmit(e, type)}>
                 <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1" htmlFor="name">Full Name</label>
                    <input className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-yellow-400 focus:border-yellow-400" type="text" name="name" id="name" required disabled={loading} />
                </div>
                {type === 'organization' && (
                     <div>
                        <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1" htmlFor="organizationName">Organization Name</label>
                        <input className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-yellow-400 focus:border-yellow-400" type="text" name="organizationName" id="organizationName" required disabled={loading} />
                    </div>
                )}
                <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1" htmlFor="email">Email Address</label>
                    <input className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-yellow-400 focus:border-yellow-400" type="email" name="email" id="email" required disabled={loading} />
                </div>
                <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1" htmlFor="password">Password</label>
                    <input className="w-full px-4 py-2 bg-gray-50 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-yellow-400 focus:border-yellow-400" type="password" name="password" id="password" required disabled={loading} minLength={8} />
                    <p className="mt-1 text-xs text-gray-500 dark:text-gray-400">Min 8 characters, 1 uppercase, 1 number, 1 special character</p>
                </div>
                <div className="pt-4">
                    <button 
                        type="submit" 
                        className="w-full py-3 bg-yellow-400 text-gray-900 font-bold rounded-lg hover:bg-yellow-500 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                        disabled={loading}
                    >
                        {loading ? 'Creating Account...' : 'Create Account'}
                    </button>
                </div>
            </form>
        </div>
    );


    return (
        <div className="max-w-2xl mx-auto">
             <button 
                onClick={() => onNavigate('landing')}
                className="mb-6 text-sm text-yellow-500 dark:text-yellow-400 hover:underline flex items-center space-x-1"
            >
                 <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M12.707 5.293a1 1 0 010 1.414L9.414 10l3.293 3.293a1 1 0 01-1.414 1.414l-4-4a1 1 0 010-1.414l4-4a1 1 0 011.414 0z" clipRule="evenodd" />
                </svg>
                <span>Back to Home</span>
            </button>
             <div className="text-center mb-12">
                <h1 className="text-4xl sm:text-5xl font-extrabold text-gray-900 dark:text-white tracking-tight">
                    Join API Unifier
                </h1>
                <p className="mt-4 max-w-2xl mx-auto text-lg text-gray-500 dark:text-gray-400">
                   Start unifying your APIs in seconds. Choose the plan that's right for you.
                </p>
            </div>
            {step === 'selection' && renderSelection()}
            {step === 'individual' && renderForm('individual')}
            {step === 'organization' && renderForm('organization')}
        </div>
    );
};

export default SignUpPage;