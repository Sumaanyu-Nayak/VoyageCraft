import React, { useState } from 'react';
import {
  User,
  Mail,
  Phone,
  MapPin,
  Calendar,
  Camera,
  Edit,
  Save,
  X,
  Lock,
  Bell,
  Shield,
  Heart,
  DollarSign
} from 'lucide-react';
import { Button } from './Button';
import { Input } from './Input';

interface UserProfileProps {
  user: UserProfile;
  onUpdateProfile: (updates: Partial<UserProfile>) => Promise<void>;
  onChangePassword: (currentPassword: string, newPassword: string) => Promise<void>;
  onUpdatePreferences: (preferences: UserPreferences) => Promise<void>;
}

interface UserProfile {
  id: string;
  firstName: string;
  lastName: string;
  email: string;
  phone?: string;
  dateOfBirth?: string;
  location?: string;
  bio?: string;
  avatar?: string;
  memberSince: string;
  lastActive: string;
  emailVerified: boolean;
  phoneVerified: boolean;
  twoFactorEnabled: boolean;
}

interface UserPreferences {
  currency: string;
  language: string;
  timezone: string;
  emailNotifications: boolean;
  pushNotifications: boolean;
  smsNotifications: boolean;
  marketingEmails: boolean;
  travelInterests: string[];
  budgetRange: {
    min: number;
    max: number;
  };
  accommodationType: string[];
  travelStyle: string;
}

export const UserProfile: React.FC<UserProfileProps> = ({
  user,
  onUpdateProfile,
  onChangePassword,
  onUpdatePreferences
}) => {
  const [activeTab, setActiveTab] = useState<'profile' | 'security' | 'preferences' | 'privacy'>('profile');
  const [isEditing, setIsEditing] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  
  // Profile form state
  const [profileForm, setProfileForm] = useState({
    firstName: user.firstName,
    lastName: user.lastName,
    email: user.email,
    phone: user.phone || '',
    dateOfBirth: user.dateOfBirth || '',
    location: user.location || '',
    bio: user.bio || ''
  });

  // Password form state
  const [passwordForm, setPasswordForm] = useState({
    currentPassword: '',
    newPassword: '',
    confirmPassword: ''
  });

  // Preferences state
  const [preferences, setPreferences] = useState<UserPreferences>({
    currency: 'USD',
    language: 'en',
    timezone: 'UTC',
    emailNotifications: true,
    pushNotifications: true,
    smsNotifications: false,
    marketingEmails: false,
    travelInterests: ['culture', 'food', 'adventure'],
    budgetRange: { min: 1000, max: 5000 },
    accommodationType: ['hotel', 'apartment'],
    travelStyle: 'balanced'
  });

  const handleSaveProfile = async () => {
    setIsLoading(true);
    try {
      await onUpdateProfile(profileForm);
      setIsEditing(false);
    } catch (error) {
      console.error('Failed to update profile:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleChangePassword = async () => {
    if (passwordForm.newPassword !== passwordForm.confirmPassword) {
      alert('New passwords do not match');
      return;
    }

    setIsLoading(true);
    try {
      await onChangePassword(passwordForm.currentPassword, passwordForm.newPassword);
      setPasswordForm({ currentPassword: '', newPassword: '', confirmPassword: '' });
      alert('Password changed successfully');
    } catch (error) {
      console.error('Failed to change password:', error);
      alert('Failed to change password');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSavePreferences = async () => {
    setIsLoading(true);
    try {
      await onUpdatePreferences(preferences);
      alert('Preferences updated successfully');
    } catch (error) {
      console.error('Failed to update preferences:', error);
      alert('Failed to update preferences');
    } finally {
      setIsLoading(false);
    }
  };

  const travelInterestOptions = [
    'culture', 'food', 'adventure', 'relaxation', 'nature', 'nightlife',
    'shopping', 'history', 'art', 'sports', 'wellness', 'family'
  ];

  const accommodationOptions = [
    'hotel', 'apartment', 'hostel', 'resort', 'villa', 'bed-and-breakfast'
  ];

  const travelStyleOptions = [
    { value: 'budget', label: 'Budget Traveler' },
    { value: 'balanced', label: 'Balanced' },
    { value: 'luxury', label: 'Luxury' },
    { value: 'adventure', label: 'Adventure Seeker' },
    { value: 'comfort', label: 'Comfort First' }
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="bg-white rounded-lg shadow mb-8">
          <div className="px-6 py-8">
            <div className="flex items-center space-x-6">
              <div className="relative">
                {user.avatar ? (
                  <img
                    src={user.avatar}
                    alt={`${user.firstName} ${user.lastName}`}
                    className="h-24 w-24 rounded-full object-cover"
                  />
                ) : (
                  <div className="h-24 w-24 bg-blue-600 rounded-full flex items-center justify-center text-white text-2xl font-bold">
                    {user.firstName[0]}{user.lastName[0]}
                  </div>
                )}
                <button className="absolute bottom-0 right-0 bg-white rounded-full p-2 shadow-md border">
                  <Camera className="h-4 w-4 text-gray-600" />
                </button>
              </div>
              
              <div className="flex-1">
                <h1 className="text-2xl font-bold text-gray-900">
                  {user.firstName} {user.lastName}
                </h1>
                <p className="text-gray-600">{user.email}</p>
                <div className="flex items-center space-x-4 mt-2 text-sm text-gray-500">
                  <span>Member since {new Date(user.memberSince).getFullYear()}</span>
                  <span>•</span>
                  <span>Last active {new Date(user.lastActive).toLocaleDateString()}</span>
                </div>
                
                {/* Verification Status */}
                <div className="flex items-center space-x-4 mt-3">
                  <div className={`flex items-center space-x-1 text-xs px-2 py-1 rounded-full ${
                    user.emailVerified ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
                  }`}>
                    <Mail className="h-3 w-3" />
                    <span>{user.emailVerified ? 'Verified' : 'Unverified'}</span>
                  </div>
                  
                  {user.phone && (
                    <div className={`flex items-center space-x-1 text-xs px-2 py-1 rounded-full ${
                      user.phoneVerified ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
                    }`}>
                      <Phone className="h-3 w-3" />
                      <span>{user.phoneVerified ? 'Verified' : 'Unverified'}</span>
                    </div>
                  )}
                  
                  <div className={`flex items-center space-x-1 text-xs px-2 py-1 rounded-full ${
                    user.twoFactorEnabled ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                  }`}>
                    <Shield className="h-3 w-3" />
                    <span>{user.twoFactorEnabled ? '2FA Enabled' : '2FA Disabled'}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Navigation Tabs */}
        <div className="border-b border-gray-200 mb-8">
          <nav className="-mb-px flex space-x-8">
            {[
              { id: 'profile', label: 'Profile Information', icon: User },
              { id: 'security', label: 'Security', icon: Lock },
              { id: 'preferences', label: 'Travel Preferences', icon: Heart },
              { id: 'privacy', label: 'Privacy & Notifications', icon: Bell }
            ].map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  className={`py-3 px-1 border-b-2 font-medium text-sm flex items-center space-x-2 ${
                    activeTab === tab.id
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                  onClick={() => setActiveTab(tab.id as any)}
                >
                  <Icon className="h-4 w-4" />
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </nav>
        </div>

        {/* Profile Tab */}
        {activeTab === 'profile' && (
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-xl font-semibold text-gray-900">Profile Information</h2>
              {!isEditing ? (
                <Button onClick={() => setIsEditing(true)}>
                  <Edit className="h-4 w-4 mr-2" />
                  Edit
                </Button>
              ) : (
                <div className="flex space-x-2">
                  <Button
                    onClick={handleSaveProfile}
                    disabled={isLoading}
                    className="flex items-center"
                  >
                    <Save className="h-4 w-4 mr-2" />
                    Save
                  </Button>
                  <Button
                    variant="outline"
                    onClick={() => {
                      setIsEditing(false);
                      setProfileForm({
                        firstName: user.firstName,
                        lastName: user.lastName,
                        email: user.email,
                        phone: user.phone || '',
                        dateOfBirth: user.dateOfBirth || '',
                        location: user.location || '',
                        bio: user.bio || ''
                      });
                    }}
                  >
                    <X className="h-4 w-4 mr-2" />
                    Cancel
                  </Button>
                </div>
              )}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">First Name</label>
                <Input
                  value={profileForm.firstName}
                  onChange={(e) => setProfileForm({ ...profileForm, firstName: e.target.value })}
                  disabled={!isEditing}
                  icon={<User className="h-4 w-4" />}
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Last Name</label>
                <Input
                  value={profileForm.lastName}
                  onChange={(e) => setProfileForm({ ...profileForm, lastName: e.target.value })}
                  disabled={!isEditing}
                  icon={<User className="h-4 w-4" />}
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Email</label>
                <Input
                  type="email"
                  value={profileForm.email}
                  onChange={(e) => setProfileForm({ ...profileForm, email: e.target.value })}
                  disabled={!isEditing}
                  icon={<Mail className="h-4 w-4" />}
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Phone Number</label>
                <Input
                  value={profileForm.phone}
                  onChange={(e) => setProfileForm({ ...profileForm, phone: e.target.value })}
                  disabled={!isEditing}
                  icon={<Phone className="h-4 w-4" />}
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Date of Birth</label>
                <Input
                  type="date"
                  value={profileForm.dateOfBirth}
                  onChange={(e) => setProfileForm({ ...profileForm, dateOfBirth: e.target.value })}
                  disabled={!isEditing}
                  icon={<Calendar className="h-4 w-4" />}
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Location</label>
                <Input
                  value={profileForm.location}
                  onChange={(e) => setProfileForm({ ...profileForm, location: e.target.value })}
                  disabled={!isEditing}
                  icon={<MapPin className="h-4 w-4" />}
                />
              </div>
            </div>

            <div className="mt-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">Bio</label>
              <textarea
                value={profileForm.bio}
                onChange={(e) => setProfileForm({ ...profileForm, bio: e.target.value })}
                disabled={!isEditing}
                rows={4}
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 disabled:bg-gray-50 disabled:text-gray-500"
                placeholder="Tell us a bit about yourself..."
              />
            </div>
          </div>
        )}

        {/* Security Tab */}
        {activeTab === 'security' && (
          <div className="space-y-6">
            {/* Change Password */}
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-6">Change Password</h2>
              
              <div className="space-y-4 max-w-md">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Current Password</label>
                  <Input
                    type="password"
                    value={passwordForm.currentPassword}
                    onChange={(e) => setPasswordForm({ ...passwordForm, currentPassword: e.target.value })}
                    icon={<Lock className="h-4 w-4" />}
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">New Password</label>
                  <Input
                    type="password"
                    value={passwordForm.newPassword}
                    onChange={(e) => setPasswordForm({ ...passwordForm, newPassword: e.target.value })}
                    icon={<Lock className="h-4 w-4" />}
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Confirm New Password</label>
                  <Input
                    type="password"
                    value={passwordForm.confirmPassword}
                    onChange={(e) => setPasswordForm({ ...passwordForm, confirmPassword: e.target.value })}
                    icon={<Lock className="h-4 w-4" />}
                  />
                </div>
                
                <Button
                  onClick={handleChangePassword}
                  disabled={isLoading || !passwordForm.currentPassword || !passwordForm.newPassword}
                >
                  Change Password
                </Button>
              </div>
            </div>

            {/* Two-Factor Authentication */}
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-6">Two-Factor Authentication</h2>
              
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-base font-medium text-gray-900">
                    Two-Factor Authentication
                  </h3>
                  <p className="text-sm text-gray-500 mt-1">
                    Add an extra layer of security to your account
                  </p>
                </div>
                
                <Button
                  variant={user.twoFactorEnabled ? "destructive" : "default"}
                  onClick={() => {
                    // Handle 2FA toggle
                  }}
                >
                  {user.twoFactorEnabled ? 'Disable' : 'Enable'}
                </Button>
              </div>
            </div>
          </div>
        )}

        {/* Preferences Tab */}
        {activeTab === 'preferences' && (
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-xl font-semibold text-gray-900">Travel Preferences</h2>
              <Button onClick={handleSavePreferences} disabled={isLoading}>
                <Save className="h-4 w-4 mr-2" />
                Save Preferences
              </Button>
            </div>

            <div className="space-y-8">
              {/* Basic Preferences */}
              <div>
                <h3 className="text-lg font-medium text-gray-900 mb-4">Basic Preferences</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Currency</label>
                    <select
                      value={preferences.currency}
                      onChange={(e) => setPreferences({ ...preferences, currency: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                    >
                      <option value="USD">USD ($)</option>
                      <option value="EUR">EUR (€)</option>
                      <option value="GBP">GBP (£)</option>
                      <option value="JPY">JPY (¥)</option>
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Language</label>
                    <select
                      value={preferences.language}
                      onChange={(e) => setPreferences({ ...preferences, language: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                    >
                      <option value="en">English</option>
                      <option value="es">Spanish</option>
                      <option value="fr">French</option>
                      <option value="de">German</option>
                    </select>
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Timezone</label>
                    <select
                      value={preferences.timezone}
                      onChange={(e) => setPreferences({ ...preferences, timezone: e.target.value })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                    >
                      <option value="UTC">UTC</option>
                      <option value="America/New_York">Eastern Time</option>
                      <option value="America/Los_Angeles">Pacific Time</option>
                      <option value="Europe/London">London</option>
                    </select>
                  </div>
                </div>
              </div>

              {/* Travel Interests */}
              <div>
                <h3 className="text-lg font-medium text-gray-900 mb-4">Travel Interests</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                  {travelInterestOptions.map((interest) => (
                    <label key={interest} className="flex items-center space-x-2">
                      <input
                        type="checkbox"
                        checked={preferences.travelInterests.includes(interest)}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setPreferences({
                              ...preferences,
                              travelInterests: [...preferences.travelInterests, interest]
                            });
                          } else {
                            setPreferences({
                              ...preferences,
                              travelInterests: preferences.travelInterests.filter(i => i !== interest)
                            });
                          }
                        }}
                        className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                      />
                      <span className="text-sm text-gray-700 capitalize">{interest}</span>
                    </label>
                  ))}
                </div>
              </div>

              {/* Budget Range */}
              <div>
                <h3 className="text-lg font-medium text-gray-900 mb-4">Budget Range (per trip)</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Minimum Budget</label>
                    <Input
                      type="number"
                      value={preferences.budgetRange.min}
                      onChange={(e) => setPreferences({
                        ...preferences,
                        budgetRange: { ...preferences.budgetRange, min: Number(e.target.value) }
                      })}
                      icon={<DollarSign className="h-4 w-4" />}
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Maximum Budget</label>
                    <Input
                      type="number"
                      value={preferences.budgetRange.max}
                      onChange={(e) => setPreferences({
                        ...preferences,
                        budgetRange: { ...preferences.budgetRange, max: Number(e.target.value) }
                      })}
                      icon={<DollarSign className="h-4 w-4" />}
                    />
                  </div>
                </div>
              </div>

              {/* Accommodation Type */}
              <div>
                <h3 className="text-lg font-medium text-gray-900 mb-4">Preferred Accommodation</h3>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                  {accommodationOptions.map((type) => (
                    <label key={type} className="flex items-center space-x-2">
                      <input
                        type="checkbox"
                        checked={preferences.accommodationType.includes(type)}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setPreferences({
                              ...preferences,
                              accommodationType: [...preferences.accommodationType, type]
                            });
                          } else {
                            setPreferences({
                              ...preferences,
                              accommodationType: preferences.accommodationType.filter(t => t !== type)
                            });
                          }
                        }}
                        className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                      />
                      <span className="text-sm text-gray-700 capitalize">{type.replace('-', ' ')}</span>
                    </label>
                  ))}
                </div>
              </div>

              {/* Travel Style */}
              <div>
                <h3 className="text-lg font-medium text-gray-900 mb-4">Travel Style</h3>
                <div className="space-y-2">
                  {travelStyleOptions.map((style) => (
                    <label key={style.value} className="flex items-center space-x-3">
                      <input
                        type="radio"
                        name="travelStyle"
                        value={style.value}
                        checked={preferences.travelStyle === style.value}
                        onChange={(e) => setPreferences({ ...preferences, travelStyle: e.target.value })}
                        className="text-blue-600 focus:ring-blue-500"
                      />
                      <div>
                        <div className="text-sm font-medium text-gray-900">{style.label}</div>
                      </div>
                    </label>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Privacy Tab */}
        {activeTab === 'privacy' && (
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-xl font-semibold text-gray-900">Privacy & Notifications</h2>
              <Button onClick={handleSavePreferences} disabled={isLoading}>
                <Save className="h-4 w-4 mr-2" />
                Save Settings
              </Button>
            </div>

            <div className="space-y-6">
              {/* Notification Settings */}
              <div>
                <h3 className="text-lg font-medium text-gray-900 mb-4">Notification Preferences</h3>
                <div className="space-y-4">
                  {[
                    {
                      key: 'emailNotifications',
                      title: 'Email Notifications',
                      description: 'Receive important updates via email',
                      icon: <Mail className="h-5 w-5" />
                    },
                    {
                      key: 'pushNotifications',
                      title: 'Push Notifications',
                      description: 'Get notified on your devices',
                      icon: <Bell className="h-5 w-5" />
                    },
                    {
                      key: 'smsNotifications',
                      title: 'SMS Notifications',
                      description: 'Receive text messages for urgent updates',
                      icon: <Phone className="h-5 w-5" />
                    },
                    {
                      key: 'marketingEmails',
                      title: 'Marketing Emails',
                      description: 'Receive promotional offers and travel deals',
                      icon: <Mail className="h-5 w-5" />
                    }
                  ].map((setting) => (
                    <div key={setting.key} className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                      <div className="flex items-center space-x-3">
                        <div className="text-gray-400">
                          {setting.icon}
                        </div>
                        <div>
                          <h4 className="text-sm font-medium text-gray-900">{setting.title}</h4>
                          <p className="text-sm text-gray-500">{setting.description}</p>
                        </div>
                      </div>
                      
                      <label className="relative inline-flex items-center cursor-pointer">
                        <input
                          type="checkbox"
                          checked={preferences[setting.key as keyof UserPreferences] as boolean}
                          onChange={(e) => setPreferences({
                            ...preferences,
                            [setting.key]: e.target.checked
                          })}
                          className="sr-only peer"
                        />
                        <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
                      </label>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};