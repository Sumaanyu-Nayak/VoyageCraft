import { useState, useEffect } from 'react';
import Auth from './components/Auth';
import { Dashboard } from './components/Dashboard';
import { TripPlanner } from './components/TripPlanner';
import { BookingInterface } from './components/BookingInterface';
import { UserProfile } from './components/UserProfile';

interface User {
  id: string;
  firstName: string;
  lastName: string;
  email: string;
  avatar?: string;
  memberSince: string;
}

interface Trip {
  id: string;
  name: string;
  destination: string;
  startDate: string;
  endDate: string;
  status: 'planning' | 'booked' | 'ongoing' | 'completed' | 'cancelled';
  image?: string;
  totalCost: number;
  currency: string;
}

interface Booking {
  id: string;
  type: 'flight' | 'hotel' | 'activity';
  name: string;
  destination: string;
  date: string;
  status: 'confirmed' | 'pending' | 'cancelled';
  amount: number;
  currency: string;
  reference: string;
}

interface Recommendation {
  id: string;
  type: 'destination' | 'activity' | 'restaurant';
  title: string;
  description: string;
  image?: string;
  rating: number;
  price?: number;
  currency?: string;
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

type AppView = 'auth' | 'dashboard' | 'trip-planner' | 'booking' | 'profile';

function App() {
  const [currentView, setCurrentView] = useState<AppView>('auth');
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState<User | null>(null);
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null);
  const [trips, setTrips] = useState<Trip[]>([]);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);

  // Mock data for development
  useEffect(() => {
    // Check if user is logged in (localStorage, token, etc.)
    const savedUser = localStorage.getItem('voyagecraft_user');
    if (savedUser) {
      const userData = JSON.parse(savedUser);
      setUser(userData);
      setIsAuthenticated(true);
      setCurrentView('dashboard');
      loadMockData();
    }
  }, []);

  const loadMockData = () => {
    // Mock user profile
    setUserProfile({
      id: '1',
      firstName: 'John',
      lastName: 'Doe',
      email: 'john.doe@example.com',
      phone: '+1 (555) 123-4567',
      dateOfBirth: '1990-05-15',
      location: 'San Francisco, CA',
      bio: 'Adventure seeker and culture enthusiast. Love exploring new places and trying local cuisines.',
      memberSince: '2022-01-15',
      lastActive: new Date().toISOString(),
      emailVerified: true,
      phoneVerified: true,
      twoFactorEnabled: false
    });

    // Mock trips
    setTrips([
      {
        id: '1',
        name: 'European Adventure',
        destination: 'Paris, France',
        startDate: '2024-06-15',
        endDate: '2024-06-25',
        status: 'planning',
        image: 'https://images.unsplash.com/photo-1502602898536-47ad22581b52?w=400',
        totalCost: 2500,
        currency: 'USD'
      },
      {
        id: '2',
        name: 'Tokyo Experience',
        destination: 'Tokyo, Japan',
        startDate: '2024-09-10',
        endDate: '2024-09-20',
        status: 'booked',
        image: 'https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=400',
        totalCost: 3200,
        currency: 'USD'
      },
      {
        id: '3',
        name: 'Bali Retreat',
        destination: 'Bali, Indonesia',
        startDate: '2024-03-01',
        endDate: '2024-03-10',
        status: 'completed',
        image: 'https://images.unsplash.com/photo-1537953773345-d172ccf13cf1?w=400',
        totalCost: 1800,
        currency: 'USD'
      }
    ]);

    // Mock bookings
    setBookings([
      {
        id: '1',
        type: 'flight',
        name: 'San Francisco to Paris',
        destination: 'Paris, France',
        date: '2024-06-15',
        status: 'confirmed',
        amount: 650,
        currency: 'USD',
        reference: 'AF123456'
      },
      {
        id: '2',
        type: 'hotel',
        name: 'Hotel Le Marais',
        destination: 'Paris, France',
        date: '2024-06-15',
        status: 'confirmed',
        amount: 1200,
        currency: 'USD',
        reference: 'HTL789012'
      },
      {
        id: '3',
        type: 'activity',
        name: 'Eiffel Tower Skip-the-Line Tour',
        destination: 'Paris, France',
        date: '2024-06-16',
        status: 'pending',
        amount: 45,
        currency: 'USD',
        reference: 'ACT345678'
      }
    ]);

    // Mock recommendations
    setRecommendations([
      {
        id: '1',
        type: 'destination',
        title: 'Santorini, Greece',
        description: 'Beautiful island paradise with stunning sunsets and white-washed buildings.',
        image: 'https://images.unsplash.com/photo-1570077188670-e3a8d69ac5ff?w=400',
        rating: 4.8,
        price: 1500,
        currency: 'USD'
      },
      {
        id: '2',
        type: 'activity',
        title: 'Wine Tasting in Tuscany',
        description: 'Experience the best wines in the heart of Italian wine country.',
        image: 'https://images.unsplash.com/photo-1474181487882-5abf3f0ba6c2?w=400',
        rating: 4.6,
        price: 120,
        currency: 'USD'
      },
      {
        id: '3',
        type: 'restaurant',
        title: 'Le Bernardin, NYC',
        description: 'Michelin-starred seafood restaurant with exceptional French cuisine.',
        image: 'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=400',
        rating: 4.9,
        price: 250,
        currency: 'USD'
      }
    ]);
  };

  const handleLogin = async (email: string, _password: string) => {
    // Mock login - in real app, this would call your authentication API
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      const mockUser = {
        id: '1',
        firstName: 'John',
        lastName: 'Doe',
        email: email,
        memberSince: '2022-01-15'
      };

      setUser(mockUser);
      setIsAuthenticated(true);
      localStorage.setItem('voyagecraft_user', JSON.stringify(mockUser));
      setCurrentView('dashboard');
      loadMockData();
    } catch (error) {
      console.error('Login failed:', error);
      throw new Error('Invalid credentials');
    }
  };

  const handleRegister = async (userData: {
    firstName: string;
    lastName: string;
    email: string;
    password: string;
  }) => {
    // Mock registration - in real app, this would call your registration API
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      const newUser = {
        id: '1',
        firstName: userData.firstName,
        lastName: userData.lastName,
        email: userData.email,
        memberSince: new Date().toISOString()
      };

      setUser(newUser);
      setIsAuthenticated(true);
      localStorage.setItem('voyagecraft_user', JSON.stringify(newUser));
      setCurrentView('dashboard');
      loadMockData();
    } catch (error) {
      console.error('Registration failed:', error);
      throw new Error('Registration failed');
    }
  };

  const handleLogout = () => {
    setUser(null);
    setUserProfile(null);
    setIsAuthenticated(false);
    localStorage.removeItem('voyagecraft_user');
    setCurrentView('auth');
    setTrips([]);
    setBookings([]);
    setRecommendations([]);
  };

  const handleViewTrip = (tripId: string) => {
    console.log('Viewing trip:', tripId);
    // Navigate to trip details view
  };

  const handleNewTrip = () => {
    setCurrentView('trip-planner');
  };

  const handleCreateTrip = (tripData: any) => {
    console.log('Creating trip:', tripData);
    // In real app, this would call your trip creation API
    const newTrip: Trip = {
      id: Date.now().toString(),
      name: `Trip to ${tripData.destination}`,
      destination: tripData.destination,
      startDate: tripData.startDate,
      endDate: tripData.endDate,
      status: 'planning',
      totalCost: tripData.budget || 0,
      currency: 'USD'
    };
    
    setTrips([...trips, newTrip]);
    setCurrentView('dashboard');
  };

  const handleUpdateProfile = async (updates: Partial<UserProfile>) => {
    if (userProfile) {
      setUserProfile({ ...userProfile, ...updates });
      // In real app, this would call your profile update API
      await new Promise(resolve => setTimeout(resolve, 500));
    }
  };

  const handleChangePassword = async (_currentPassword: string, _newPassword: string) => {
    // In real app, this would call your password change API
    await new Promise(resolve => setTimeout(resolve, 500));
    console.log('Password changed successfully');
  };

  const handleUpdatePreferences = async (preferences: UserPreferences) => {
    // In real app, this would call your preferences update API
    await new Promise(resolve => setTimeout(resolve, 500));
    console.log('Preferences updated:', preferences);
  };

  const renderCurrentView = () => {
    if (!isAuthenticated) {
      return (
        <Auth
          onLogin={handleLogin}
          onRegister={handleRegister}
        />
      );
    }

    switch (currentView) {
      case 'dashboard':
        return (
          <Dashboard
            user={user!}
            trips={trips}
            bookings={bookings}
            recommendations={recommendations}
            onLogout={handleLogout}
            onViewTrip={handleViewTrip}
            onNewTrip={handleNewTrip}
          />
        );
      case 'trip-planner':
        return (
          <TripPlanner
            onCreateTrip={handleCreateTrip}
            onBack={() => setCurrentView('dashboard')}
          />
        );
      case 'booking':
        return (
          <BookingInterface
            bookingType="flight"
            onSearch={(searchParams) => {
              console.log('Searching:', searchParams);
            }}
            onBook={(bookingData) => {
              console.log('Booking:', bookingData);
              setCurrentView('dashboard');
            }}
            onBack={() => setCurrentView('dashboard')}
          />
        );
      case 'profile':
        return userProfile ? (
          <UserProfile
            user={userProfile}
            onUpdateProfile={handleUpdateProfile}
            onChangePassword={handleChangePassword}
            onUpdatePreferences={handleUpdatePreferences}
          />
        ) : (
          <div>Loading profile...</div>
        );
      default:
        return (
          <Dashboard
            user={user!}
            trips={trips}
            bookings={bookings}
            recommendations={recommendations}
            onLogout={handleLogout}
            onViewTrip={handleViewTrip}
            onNewTrip={handleNewTrip}
          />
        );
    }
  };

  return (
    <div className="App">
      {renderCurrentView()}
      
      {/* Navigation Bar (when authenticated) */}
      {isAuthenticated && currentView !== 'auth' && (
        <nav className="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 px-4 py-2 md:hidden">
          <div className="flex justify-around">
            <button
              onClick={() => setCurrentView('dashboard')}
              className={`flex flex-col items-center space-y-1 px-3 py-2 rounded-lg ${
                currentView === 'dashboard' ? 'text-blue-600 bg-blue-50' : 'text-gray-600'
              }`}
            >
              <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                <path d="M3 4a1 1 0 011-1h12a1 1 0 011 1v2a1 1 0 01-1 1H4a1 1 0 01-1-1V4zM3 10a1 1 0 011-1h6a1 1 0 011 1v6a1 1 0 01-1 1H4a1 1 0 01-1-1v-6zM14 9a1 1 0 00-1 1v6a1 1 0 001 1h2a1 1 0 001-1v-6a1 1 0 00-1-1h-2z" />
              </svg>
              <span className="text-xs">Dashboard</span>
            </button>
            
            <button
              onClick={() => setCurrentView('trip-planner')}
              className={`flex flex-col items-center space-y-1 px-3 py-2 rounded-lg ${
                currentView === 'trip-planner' ? 'text-blue-600 bg-blue-50' : 'text-gray-600'
              }`}
            >
              <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd" />
              </svg>
              <span className="text-xs">Plan</span>
            </button>
            
            <button
              onClick={() => setCurrentView('booking')}
              className={`flex flex-col items-center space-y-1 px-3 py-2 rounded-lg ${
                currentView === 'booking' ? 'text-blue-600 bg-blue-50' : 'text-gray-600'
              }`}
            >
              <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                <path d="M8 16.5a1.5 1.5 0 11-3 0 1.5 1.5 0 013 0zM15 16.5a1.5 1.5 0 11-3 0 1.5 1.5 0 013 0z" />
                <path d="M3 4a1 1 0 00-1 1v10a1 1 0 001 1h1.05a2.5 2.5 0 014.9 0H10a1 1 0 001-1V5a1 1 0 00-1-1H3zM14 7a1 1 0 00-1 1v6.05A2.5 2.5 0 0115.95 16H17a1 1 0 001-1V8a1 1 0 00-1-1h-3z" />
              </svg>
              <span className="text-xs">Book</span>
            </button>
            
            <button
              onClick={() => setCurrentView('profile')}
              className={`flex flex-col items-center space-y-1 px-3 py-2 rounded-lg ${
                currentView === 'profile' ? 'text-blue-600 bg-blue-50' : 'text-gray-600'
              }`}
            >
              <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clipRule="evenodd" />
              </svg>
              <span className="text-xs">Profile</span>
            </button>
          </div>
        </nav>
      )}
    </div>
  );
}

export default App;
