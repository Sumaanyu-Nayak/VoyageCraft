import React, { useState } from 'react';
import {
  MapPin,
  Calendar,
  DollarSign,
  Plane,
  Hotel,
  Activity,
  Star,
  TrendingUp,
  Bell,
  Settings,
  LogOut
} from 'lucide-react';
import { Button } from './Button';

interface DashboardProps {
  user: User;
  trips: Trip[];
  bookings: Booking[];
  recommendations: Recommendation[];
  onLogout: () => void;
  onViewTrip: (tripId: string) => void;
  onNewTrip: () => void;
}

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

export const Dashboard: React.FC<DashboardProps> = ({
  user,
  trips = [],
  bookings = [],
  recommendations = [],
  onLogout,
  onViewTrip,
  onNewTrip
}) => {
  const [activeTab, setActiveTab] = useState<'overview' | 'trips' | 'bookings' | 'recommendations'>('overview');

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'confirmed':
      case 'booked':
      case 'completed':
        return 'text-green-600 bg-green-100';
      case 'pending':
      case 'planning':
        return 'text-yellow-600 bg-yellow-100';
      case 'ongoing':
        return 'text-blue-600 bg-blue-100';
      case 'cancelled':
        return 'text-red-600 bg-red-100';
      default:
        return 'text-gray-600 bg-gray-100';
    }
  };

  const getBookingIcon = (type: string) => {
    switch (type) {
      case 'flight':
        return <Plane className="h-5 w-5" />;
      case 'hotel':
        return <Hotel className="h-5 w-5" />;
      case 'activity':
        return <Activity className="h-5 w-5" />;
      default:
        return <MapPin className="h-5 w-5" />;
    }
  };

  const upcomingTrips = trips.filter(trip => 
    new Date(trip.startDate) > new Date() && trip.status !== 'cancelled'
  );

  const recentBookings = bookings.slice(0, 5);
  
  const totalSpent = bookings
    .filter(booking => booking.status === 'confirmed')
    .reduce((sum, booking) => sum + booking.amount, 0);

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-4">
              <h1 className="text-2xl font-bold text-gray-900">VoyageCraft</h1>
            </div>
            
            <div className="flex items-center space-x-4">
              <Button variant="ghost" size="icon">
                <Bell className="h-5 w-5" />
              </Button>
              <Button variant="ghost" size="icon">
                <Settings className="h-5 w-5" />
              </Button>
              
              <div className="flex items-center space-x-3">
                {user.avatar ? (
                  <img
                    src={user.avatar}
                    alt={`${user.firstName} ${user.lastName}`}
                    className="h-8 w-8 rounded-full"
                  />
                ) : (
                  <div className="h-8 w-8 bg-blue-600 rounded-full flex items-center justify-center text-white text-sm font-medium">
                    {user.firstName[0]}{user.lastName[0]}
                  </div>
                )}
                <div className="hidden md:block">
                  <div className="text-sm font-medium text-gray-900">
                    {user.firstName} {user.lastName}
                  </div>
                  <div className="text-xs text-gray-500">
                    Member since {new Date(user.memberSince).getFullYear()}
                  </div>
                </div>
              </div>
              
              <Button variant="ghost" onClick={onLogout}>
                <LogOut className="h-5 w-5" />
              </Button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-gray-900 mb-2">
            Welcome back, {user.firstName}!
          </h2>
          <p className="text-gray-600">
            Ready to plan your next adventure?
          </p>
        </div>

        {/* Navigation Tabs */}
        <div className="border-b border-gray-200 mb-8">
          <nav className="-mb-px flex space-x-8">
            {[
              { id: 'overview', label: 'Overview' },
              { id: 'trips', label: 'My Trips' },
              { id: 'bookings', label: 'Bookings' },
              { id: 'recommendations', label: 'For You' }
            ].map((tab) => (
              <button
                key={tab.id}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === tab.id
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
                onClick={() => setActiveTab(tab.id as any)}
              >
                {tab.label}
              </button>
            ))}
          </nav>
        </div>

        {/* Overview Tab */}
        {activeTab === 'overview' && (
          <div className="space-y-8">
            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <div className="bg-white rounded-lg shadow p-6">
                <div className="flex items-center">
                  <div className="flex-shrink-0">
                    <MapPin className="h-8 w-8 text-blue-600" />
                  </div>
                  <div className="ml-4">
                    <p className="text-sm font-medium text-gray-500">Total Trips</p>
                    <p className="text-2xl font-semibold text-gray-900">{trips.length}</p>
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-lg shadow p-6">
                <div className="flex items-center">
                  <div className="flex-shrink-0">
                    <Calendar className="h-8 w-8 text-green-600" />
                  </div>
                  <div className="ml-4">
                    <p className="text-sm font-medium text-gray-500">Upcoming</p>
                    <p className="text-2xl font-semibold text-gray-900">{upcomingTrips.length}</p>
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-lg shadow p-6">
                <div className="flex items-center">
                  <div className="flex-shrink-0">
                    <DollarSign className="h-8 w-8 text-yellow-600" />
                  </div>
                  <div className="ml-4">
                    <p className="text-sm font-medium text-gray-500">Total Spent</p>
                    <p className="text-2xl font-semibold text-gray-900">
                      ${totalSpent.toLocaleString()}
                    </p>
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-lg shadow p-6">
                <div className="flex items-center">
                  <div className="flex-shrink-0">
                    <TrendingUp className="h-8 w-8 text-purple-600" />
                  </div>
                  <div className="ml-4">
                    <p className="text-sm font-medium text-gray-500">Countries Visited</p>
                    <p className="text-2xl font-semibold text-gray-900">
                      {new Set(trips.map(trip => trip.destination.split(',')[1]?.trim())).size}
                    </p>
                  </div>
                </div>
              </div>
            </div>

            {/* Quick Actions */}
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <Button onClick={onNewTrip} className="h-20 flex-col">
                  <MapPin className="h-6 w-6 mb-2" />
                  Plan New Trip
                </Button>
                <Button variant="outline" className="h-20 flex-col">
                  <Plane className="h-6 w-6 mb-2" />
                  Book Flight
                </Button>
                <Button variant="outline" className="h-20 flex-col">
                  <Hotel className="h-6 w-6 mb-2" />
                  Find Hotels
                </Button>
              </div>
            </div>

            {/* Upcoming Trips */}
            {upcomingTrips.length > 0 && (
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Upcoming Trips</h3>
                <div className="space-y-4">
                  {upcomingTrips.slice(0, 3).map((trip) => (
                    <div
                      key={trip.id}
                      className="flex items-center justify-between p-4 border border-gray-200 rounded-lg cursor-pointer hover:bg-gray-50"
                      onClick={() => onViewTrip(trip.id)}
                    >
                      <div className="flex items-center space-x-4">
                        {trip.image ? (
                          <img
                            src={trip.image}
                            alt={trip.name}
                            className="h-12 w-12 object-cover rounded-lg"
                          />
                        ) : (
                          <div className="h-12 w-12 bg-blue-100 rounded-lg flex items-center justify-center">
                            <MapPin className="h-6 w-6 text-blue-600" />
                          </div>
                        )}
                        <div>
                          <h4 className="font-medium text-gray-900">{trip.name}</h4>
                          <p className="text-sm text-gray-500">{trip.destination}</p>
                          <p className="text-sm text-gray-500">
                            {new Date(trip.startDate).toLocaleDateString()} - {new Date(trip.endDate).toLocaleDateString()}
                          </p>
                        </div>
                      </div>
                      <div className="text-right">
                        <div className={`inline-flex px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(trip.status)}`}>
                          {trip.status}
                        </div>
                        <p className="text-sm text-gray-500 mt-1">
                          {trip.currency} {trip.totalCost.toLocaleString()}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Trips Tab */}
        {activeTab === 'trips' && (
          <div className="space-y-6">
            <div className="flex justify-between items-center">
              <h3 className="text-xl font-semibold text-gray-900">My Trips</h3>
              <Button onClick={onNewTrip}>
                <MapPin className="h-4 w-4 mr-2" />
                New Trip
              </Button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {trips.map((trip) => (
                <div
                  key={trip.id}
                  className="bg-white rounded-lg shadow overflow-hidden cursor-pointer hover:shadow-lg transition-shadow"
                  onClick={() => onViewTrip(trip.id)}
                >
                  {trip.image ? (
                    <img
                      src={trip.image}
                      alt={trip.name}
                      className="h-48 w-full object-cover"
                    />
                  ) : (
                    <div className="h-48 bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                      <MapPin className="h-12 w-12 text-white" />
                    </div>
                  )}
                  
                  <div className="p-6">
                    <div className="flex justify-between items-start mb-2">
                      <h4 className="font-semibold text-gray-900">{trip.name}</h4>
                      <div className={`inline-flex px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(trip.status)}`}>
                        {trip.status}
                      </div>
                    </div>
                    
                    <p className="text-gray-600 mb-2">{trip.destination}</p>
                    
                    <div className="flex items-center text-sm text-gray-500 mb-2">
                      <Calendar className="h-4 w-4 mr-1" />
                      {new Date(trip.startDate).toLocaleDateString()} - {new Date(trip.endDate).toLocaleDateString()}
                    </div>
                    
                    <div className="flex items-center text-sm text-gray-500">
                      <DollarSign className="h-4 w-4 mr-1" />
                      {trip.currency} {trip.totalCost.toLocaleString()}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Bookings Tab */}
        {activeTab === 'bookings' && (
          <div className="space-y-6">
            <h3 className="text-xl font-semibold text-gray-900">Recent Bookings</h3>
            
            <div className="bg-white rounded-lg shadow overflow-hidden">
              <div className="divide-y divide-gray-200">
                {recentBookings.map((booking) => (
                  <div key={booking.id} className="p-6 flex items-center justify-between">
                    <div className="flex items-center space-x-4">
                      <div className="flex-shrink-0">
                        {getBookingIcon(booking.type)}
                      </div>
                      <div>
                        <h4 className="font-medium text-gray-900">{booking.name}</h4>
                        <p className="text-sm text-gray-500">{booking.destination}</p>
                        <p className="text-xs text-gray-400">Ref: {booking.reference}</p>
                      </div>
                    </div>
                    
                    <div className="text-right">
                      <div className={`inline-flex px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(booking.status)}`}>
                        {booking.status}
                      </div>
                      <p className="text-sm text-gray-500 mt-1">
                        {booking.currency} {booking.amount.toLocaleString()}
                      </p>
                      <p className="text-xs text-gray-400">
                        {new Date(booking.date).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Recommendations Tab */}
        {activeTab === 'recommendations' && (
          <div className="space-y-6">
            <h3 className="text-xl font-semibold text-gray-900">Recommended for You</h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {recommendations.map((rec) => (
                <div key={rec.id} className="bg-white rounded-lg shadow overflow-hidden">
                  {rec.image && (
                    <img
                      src={rec.image}
                      alt={rec.title}
                      className="h-48 w-full object-cover"
                    />
                  )}
                  
                  <div className="p-6">
                    <h4 className="font-semibold text-gray-900 mb-2">{rec.title}</h4>
                    <p className="text-gray-600 text-sm mb-3">{rec.description}</p>
                    
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-1">
                        <Star className="h-4 w-4 text-yellow-400 fill-current" />
                        <span className="text-sm font-medium">{rec.rating}</span>
                      </div>
                      
                      {rec.price && (
                        <div className="text-sm font-medium text-gray-900">
                          {rec.currency} {rec.price}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};