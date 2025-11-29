import React, { useState, useEffect } from 'react';
import { Calendar, MapPin, Users, DollarSign, Clock, Plus, X, Search } from 'lucide-react';
import { Button } from './Button';
import { Input } from './Input';

interface TripPlannerProps {
  onCreateTrip: (tripData: TripData) => void;
  onBack?: () => void;
  destinations?: Destination[];
  onSearchDestinations?: (query: string) => void;
  isLoading?: boolean;
}

interface TripData {
  name: string;
  destination: string;
  startDate: string;
  endDate: string;
  travelers: number;
  budget: number;
  currency: string;
  preferences: string[];
  description: string;
}

interface Destination {
  id: string;
  name: string;
  country: string;
  description: string;
  image_url?: string;
  average_temperature?: number;
  best_time_to_visit?: string;
}

const travelPreferences = [
  'Adventure',
  'Relaxation',
  'Culture',
  'Food & Dining',
  'Nightlife',
  'Nature',
  'History',
  'Photography',
  'Shopping',
  'Beach',
  'Mountains',
  'City Life',
  'Wildlife',
  'Art & Museums',
  'Music',
  'Sports'
];

export const TripPlanner: React.FC<TripPlannerProps> = ({
  onCreateTrip,
  onBack,
  destinations = [],
  onSearchDestinations,
  isLoading = false
}) => {
  const [step, setStep] = useState(1);
  const [tripData, setTripData] = useState<TripData>({
    name: '',
    destination: '',
    startDate: '',
    endDate: '',
    travelers: 1,
    budget: 1000,
    currency: 'USD',
    preferences: [],
    description: ''
  });
  const [searchQuery, setSearchQuery] = useState('');
  const [showDestinations, setShowDestinations] = useState(false);

  const updateTripData = (field: keyof TripData, value: any) => {
    setTripData(prev => ({ ...prev, [field]: value }));
  };

  const togglePreference = (preference: string) => {
    setTripData(prev => ({
      ...prev,
      preferences: prev.preferences.includes(preference)
        ? prev.preferences.filter(p => p !== preference)
        : [...prev.preferences, preference]
    }));
  };

  const handleDestinationSearch = (query: string) => {
    setSearchQuery(query);
    updateTripData('destination', query);
    if (onSearchDestinations) {
      onSearchDestinations(query);
    }
    setShowDestinations(query.length > 2);
  };

  const selectDestination = (destination: Destination) => {
    updateTripData('destination', `${destination.name}, ${destination.country}`);
    setSearchQuery(`${destination.name}, ${destination.country}`);
    setShowDestinations(false);
  };

  const nextStep = () => {
    if (step < 4) setStep(step + 1);
  };

  const prevStep = () => {
    if (step > 1) setStep(step - 1);
  };

  const handleSubmit = () => {
    onCreateTrip(tripData);
  };

  const isStepValid = () => {
    switch (step) {
      case 1:
        return tripData.name && tripData.destination;
      case 2:
        return tripData.startDate && tripData.endDate && tripData.travelers > 0;
      case 3:
        return tripData.budget > 0;
      case 4:
        return true;
      default:
        return false;
    }
  };

  return (
    <div className="max-w-4xl mx-auto bg-white rounded-xl shadow-lg">
      {/* Progress Indicator */}
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <h2 className="text-2xl font-bold text-gray-900">Plan Your Trip</h2>
          <div className="flex items-center space-x-2">
            {[1, 2, 3, 4].map((num) => (
              <div
                key={num}
                className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
                  num === step
                    ? 'bg-blue-600 text-white'
                    : num < step
                    ? 'bg-green-500 text-white'
                    : 'bg-gray-200 text-gray-600'
                }`}
              >
                {num}
              </div>
            ))}
          </div>
        </div>
        <div className="mt-2 text-sm text-gray-600">
          Step {step} of 4
        </div>
      </div>

      <div className="p-8">
        {/* Step 1: Basic Information */}
        {step === 1 && (
          <div className="space-y-6">
            <div className="text-center">
              <h3 className="text-xl font-semibold text-gray-900 mb-2">
                Let's start with the basics
              </h3>
              <p className="text-gray-600">
                Tell us about your trip and where you'd like to go
              </p>
            </div>

            <div className="space-y-4">
              <Input
                type="text"
                placeholder="Give your trip a name"
                value={tripData.name}
                onChange={(e: React.ChangeEvent<HTMLInputElement>) => updateTripData('name', e.target.value)}
                icon={<MapPin className="h-5 w-5" />}
              />

              <div className="relative">
                <Input
                  type="text"
                  placeholder="Where would you like to go?"
                  value={searchQuery}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) => handleDestinationSearch(e.target.value)}
                  icon={<Search className="h-5 w-5" />}
                />
                
                {showDestinations && destinations.length > 0 && (
                  <div className="absolute z-10 w-full mt-1 bg-white border border-gray-200 rounded-md shadow-lg max-h-60 overflow-y-auto">
                    {destinations.map((destination) => (
                      <button
                        key={destination.id}
                        className="w-full px-4 py-3 text-left hover:bg-gray-50 flex items-center space-x-3"
                        onClick={() => selectDestination(destination)}
                      >
                        {destination.image_url && (
                          <img
                            src={destination.image_url}
                            alt={destination.name}
                            className="w-12 h-12 object-cover rounded-md"
                          />
                        )}
                        <div>
                          <div className="font-medium text-gray-900">
                            {destination.name}, {destination.country}
                          </div>
                          <div className="text-sm text-gray-500">
                            {destination.description?.slice(0, 60)}...
                          </div>
                        </div>
                      </button>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Step 2: Dates and Travelers */}
        {step === 2 && (
          <div className="space-y-6">
            <div className="text-center">
              <h3 className="text-xl font-semibold text-gray-900 mb-2">
                When are you traveling?
              </h3>
              <p className="text-gray-600">
                Choose your dates and number of travelers
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Start Date</label>
                <Input
                  type="date"
                  value={tripData.startDate}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) => updateTripData('startDate', e.target.value)}
                  icon={<Calendar className="h-5 w-5" />}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">End Date</label>
                <Input
                  type="date"
                  value={tripData.endDate}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) => updateTripData('endDate', e.target.value)}
                  icon={<Calendar className="h-5 w-5" />}
                  min={tripData.startDate}
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Number of Travelers
              </label>
              <div className="flex items-center space-x-4">
                <Button
                  variant="outline"
                  size="icon"
                  onClick={() => updateTripData('travelers', Math.max(1, tripData.travelers - 1))}
                  disabled={tripData.travelers <= 1}
                >
                  -
                </Button>
                <span className="flex items-center space-x-2 min-w-[100px] justify-center">
                  <Users className="h-5 w-5 text-gray-400" />
                  <span className="text-lg font-medium">{tripData.travelers}</span>
                </span>
                <Button
                  variant="outline"
                  size="icon"
                  onClick={() => updateTripData('travelers', tripData.travelers + 1)}
                >
                  +
                </Button>
              </div>
            </div>
          </div>
        )}

        {/* Step 3: Budget */}
        {step === 3 && (
          <div className="space-y-6">
            <div className="text-center">
              <h3 className="text-xl font-semibold text-gray-900 mb-2">
                What's your budget?
              </h3>
              <p className="text-gray-600">
                Set your budget range for this trip
              </p>
            </div>

            <div className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="md:col-span-2">
                  <Input
                    type="number"
                    placeholder="Budget amount"
                    value={tripData.budget}
                    onChange={(e: React.ChangeEvent<HTMLInputElement>) => updateTripData('budget', parseInt(e.target.value) || 0)}
                    icon={<DollarSign className="h-5 w-5" />}
                    min={0}
                  />
                </div>
                <select
                  className="h-10 w-full rounded-md border border-gray-300 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  value={tripData.currency}
                  onChange={(e) => updateTripData('currency', e.target.value)}
                >
                  <option value="USD">USD</option>
                  <option value="EUR">EUR</option>
                  <option value="GBP">GBP</option>
                  <option value="CAD">CAD</option>
                  <option value="AUD">AUD</option>
                  <option value="JPY">JPY</option>
                </select>
              </div>

              <div className="bg-gray-50 p-4 rounded-lg">
                <h4 className="font-medium text-gray-900 mb-2">Budget Breakdown Estimate</h4>
                <div className="space-y-2 text-sm text-gray-600">
                  <div className="flex justify-between">
                    <span>Accommodation (40%)</span>
                    <span>{tripData.currency} {Math.round(tripData.budget * 0.4)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Transportation (25%)</span>
                    <span>{tripData.currency} {Math.round(tripData.budget * 0.25)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Food & Dining (20%)</span>
                    <span>{tripData.currency} {Math.round(tripData.budget * 0.2)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Activities (15%)</span>
                    <span>{tripData.currency} {Math.round(tripData.budget * 0.15)}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Step 4: Preferences */}
        {step === 4 && (
          <div className="space-y-6">
            <div className="text-center">
              <h3 className="text-xl font-semibold text-gray-900 mb-2">
                What interests you?
              </h3>
              <p className="text-gray-600">
                Select your travel preferences to get personalized recommendations
              </p>
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {travelPreferences.map((preference) => (
                <button
                  key={preference}
                  className={`p-3 rounded-lg border text-sm font-medium transition-colors ${
                    tripData.preferences.includes(preference)
                      ? 'bg-blue-600 text-white border-blue-600'
                      : 'bg-white text-gray-700 border-gray-300 hover:border-blue-300'
                  }`}
                  onClick={() => togglePreference(preference)}
                >
                  {preference}
                </button>
              ))}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Additional Details (Optional)
              </label>
              <textarea
                className="w-full h-24 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Tell us more about your ideal trip..."
                value={tripData.description}
                onChange={(e) => updateTripData('description', e.target.value)}
              />
            </div>
          </div>
        )}

        {/* Navigation Buttons */}
        <div className="flex justify-between pt-8">
          <Button
            variant="outline"
            onClick={prevStep}
            disabled={step === 1}
          >
            Previous
          </Button>

          {step < 4 ? (
            <Button
              onClick={nextStep}
              disabled={!isStepValid()}
            >
              Next
            </Button>
          ) : (
            <Button
              onClick={handleSubmit}
              loading={isLoading}
              disabled={!isStepValid()}
            >
              Create Trip
            </Button>
          )}
        </div>
      </div>
    </div>
  );
};