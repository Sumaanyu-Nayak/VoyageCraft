import React, { useState } from 'react';
import { Plane, Hotel, MapPin, Calendar, Users, DollarSign, Star, Clock, Wifi, Car, Coffee } from 'lucide-react';
import { Button } from './Button';
import { Input } from './Input';

interface BookingInterfaceProps {
  searchResults?: SearchResult[];
  onSearch: (searchParams: SearchParams) => void;
  onBook: (booking: BookingRequest) => void;
  onBack?: () => void;
  isLoading?: boolean;
  bookingType: 'flight' | 'hotel' | 'activity';
}

interface SearchParams {
  type: 'flight' | 'hotel' | 'activity';
  origin?: string;
  destination: string;
  checkIn: string;
  checkOut?: string;
  guests: number;
  rooms?: number;
}

interface SearchResult {
  id: string;
  type: 'flight' | 'hotel' | 'activity';
  name: string;
  description: string;
  price: number;
  currency: string;
  rating?: number;
  reviews?: number;
  images?: string[];
  amenities?: string[];
  details: any;
}

interface BookingRequest {
  resultId: string;
  guestInfo: any;
  paymentInfo: any;
}

const amenityIcons: { [key: string]: React.ReactNode } = {
  'wifi': <Wifi className="h-4 w-4" />,
  'parking': <Car className="h-4 w-4" />,
  'breakfast': <Coffee className="h-4 w-4" />,
  'pool': <MapPin className="h-4 w-4" />,
  'gym': <Users className="h-4 w-4" />
};

export const BookingInterface: React.FC<BookingInterfaceProps> = ({
  searchResults = [],
  onSearch,
  onBook,
  isLoading = false,
  bookingType
}) => {
  const [searchParams, setSearchParams] = useState<SearchParams>({
    type: bookingType,
    destination: '',
    checkIn: '',
    checkOut: '',
    guests: 1,
    rooms: 1
  });
  const [selectedResult, setSelectedResult] = useState<SearchResult | null>(null);
  const [showBookingForm, setShowBookingForm] = useState(false);

  const updateSearchParams = (field: keyof SearchParams, value: any) => {
    setSearchParams(prev => ({ ...prev, [field]: value }));
  };

  const handleSearch = () => {
    onSearch(searchParams);
  };

  const handleBookNow = (result: SearchResult) => {
    setSelectedResult(result);
    setShowBookingForm(true);
  };

  const getBookingTypeTitle = () => {
    switch (bookingType) {
      case 'flight': return 'Flight Search';
      case 'hotel': return 'Hotel Search';
      case 'activity': return 'Activity Search';
      default: return 'Search';
    }
  };

  const getBookingTypeIcon = () => {
    switch (bookingType) {
      case 'flight': return <Plane className="h-5 w-5" />;
      case 'hotel': return <Hotel className="h-5 w-5" />;
      case 'activity': return <MapPin className="h-5 w-5" />;
      default: return <MapPin className="h-5 w-5" />;
    }
  };

  return (
    <div className="max-w-6xl mx-auto">
      {!showBookingForm ? (
        <>
          {/* Search Form */}
          <div className="bg-white rounded-xl shadow-lg p-6 mb-8">
            <div className="flex items-center space-x-2 mb-6">
              {getBookingTypeIcon()}
              <h2 className="text-2xl font-bold text-gray-900">{getBookingTypeTitle()}</h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
              {bookingType === 'flight' && (
                <Input
                  type="text"
                  placeholder="From"
                  value={searchParams.origin || ''}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) => updateSearchParams('origin', e.target.value)}
                  icon={<Plane className="h-5 w-5" />}
                />
              )}

              <Input
                type="text"
                placeholder={bookingType === 'flight' ? 'To' : 'Destination'}
                value={searchParams.destination}
                onChange={(e: React.ChangeEvent<HTMLInputElement>) => updateSearchParams('destination', e.target.value)}
                icon={<MapPin className="h-5 w-5" />}
              />

              <Input
                type="date"
                placeholder="Check-in"
                value={searchParams.checkIn}
                onChange={(e: React.ChangeEvent<HTMLInputElement>) => updateSearchParams('checkIn', e.target.value)}
                icon={<Calendar className="h-5 w-5" />}
              />

              {bookingType !== 'activity' && (
                <Input
                  type="date"
                  placeholder="Check-out"
                  value={searchParams.checkOut || ''}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) => updateSearchParams('checkOut', e.target.value)}
                  icon={<Calendar className="h-5 w-5" />}
                  min={searchParams.checkIn}
                />
              )}

              <div className="flex space-x-2">
                <Input
                  type="number"
                  placeholder="Guests"
                  value={searchParams.guests}
                  onChange={(e: React.ChangeEvent<HTMLInputElement>) => updateSearchParams('guests', parseInt(e.target.value) || 1)}
                  icon={<Users className="h-5 w-5" />}
                  min={1}
                />

                {bookingType === 'hotel' && (
                  <Input
                    type="number"
                    placeholder="Rooms"
                    value={searchParams.rooms || 1}
                    onChange={(e: React.ChangeEvent<HTMLInputElement>) => updateSearchParams('rooms', parseInt(e.target.value) || 1)}
                    icon={<Hotel className="h-5 w-5" />}
                    min={1}
                  />
                )}
              </div>
            </div>

            <Button
              onClick={handleSearch}
              loading={isLoading}
              disabled={!searchParams.destination || !searchParams.checkIn}
              className="w-full md:w-auto"
            >
              Search {bookingType === 'flight' ? 'Flights' : bookingType === 'hotel' ? 'Hotels' : 'Activities'}
            </Button>
          </div>

          {/* Search Results */}
          {searchResults.length > 0 && (
            <div className="space-y-6">
              <h3 className="text-xl font-semibold text-gray-900">
                {searchResults.length} Results Found
              </h3>

              {searchResults.map((result) => (
                <div key={result.id} className="bg-white rounded-xl shadow-lg overflow-hidden">
                  <div className="md:flex">
                    {result.images && result.images.length > 0 && (
                      <div className="md:w-1/3">
                        <img
                          src={result.images[0]}
                          alt={result.name}
                          className="h-48 w-full object-cover md:h-full"
                        />
                      </div>
                    )}

                    <div className="p-6 md:w-2/3">
                      <div className="flex justify-between items-start mb-4">
                        <div>
                          <h4 className="text-xl font-semibold text-gray-900 mb-2">
                            {result.name}
                          </h4>
                          <p className="text-gray-600 mb-2">{result.description}</p>

                          {result.rating && (
                            <div className="flex items-center space-x-1 mb-2">
                              <Star className="h-4 w-4 text-yellow-400 fill-current" />
                              <span className="text-sm font-medium">{result.rating}</span>
                              {result.reviews && (
                                <span className="text-sm text-gray-500">({result.reviews} reviews)</span>
                              )}
                            </div>
                          )}

                          {result.amenities && result.amenities.length > 0 && (
                            <div className="flex flex-wrap gap-2 mb-4">
                              {result.amenities.slice(0, 4).map((amenity) => (
                                <div
                                  key={amenity}
                                  className="flex items-center space-x-1 bg-gray-100 px-2 py-1 rounded-md text-xs"
                                >
                                  {amenityIcons[amenity.toLowerCase()] || <MapPin className="h-4 w-4" />}
                                  <span>{amenity}</span>
                                </div>
                              ))}
                              {result.amenities.length > 4 && (
                                <span className="text-xs text-gray-500">
                                  +{result.amenities.length - 4} more
                                </span>
                              )}
                            </div>
                          )}
                        </div>

                        <div className="text-right">
                          <div className="text-2xl font-bold text-gray-900">
                            {result.currency} {result.price}
                          </div>
                          <div className="text-sm text-gray-500 mb-4">
                            {bookingType === 'hotel' ? 'per night' : bookingType === 'flight' ? 'per person' : 'per activity'}
                          </div>
                          <Button onClick={() => handleBookNow(result)}>
                            Book Now
                          </Button>
                        </div>
                      </div>

                      {/* Additional Details */}
                      {bookingType === 'flight' && result.details && (
                        <div className="border-t pt-4 text-sm text-gray-600">
                          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                            {result.details.departure_time && (
                              <div className="flex items-center space-x-1">
                                <Clock className="h-4 w-4" />
                                <span>Departs: {result.details.departure_time}</span>
                              </div>
                            )}
                            {result.details.arrival_time && (
                              <div className="flex items-center space-x-1">
                                <Clock className="h-4 w-4" />
                                <span>Arrives: {result.details.arrival_time}</span>
                              </div>
                            )}
                            {result.details.duration && (
                              <div className="flex items-center space-x-1">
                                <Clock className="h-4 w-4" />
                                <span>Duration: {result.details.duration}</span>
                              </div>
                            )}
                            {result.details.airline && (
                              <div className="flex items-center space-x-1">
                                <Plane className="h-4 w-4" />
                                <span>{result.details.airline}</span>
                              </div>
                            )}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </>
      ) : (
        // Booking Form
        <BookingForm
          result={selectedResult!}
          onBack={() => setShowBookingForm(false)}
          onSubmit={(bookingData) => {
            onBook({
              resultId: selectedResult!.id,
              guestInfo: bookingData.guestInfo,
              paymentInfo: bookingData.paymentInfo
            });
          }}
          isLoading={isLoading}
        />
      )}
    </div>
  );
};

interface BookingFormProps {
  result: SearchResult;
  onBack: () => void;
  onSubmit: (bookingData: any) => void;
  isLoading: boolean;
}

const BookingForm: React.FC<BookingFormProps> = ({
  result,
  onBack,
  onSubmit,
  isLoading
}) => {
  const [guestInfo, setGuestInfo] = useState({
    firstName: '',
    lastName: '',
    email: '',
    phone: ''
  });
  const [paymentInfo, setPaymentInfo] = useState({
    cardNumber: '',
    expiryDate: '',
    cvv: '',
    billingAddress: ''
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({ guestInfo, paymentInfo });
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-8">
      <div className="flex items-center justify-between mb-8">
        <h2 className="text-2xl font-bold text-gray-900">Complete Your Booking</h2>
        <Button variant="outline" onClick={onBack}>
          Back to Results
        </Button>
      </div>

      {/* Booking Summary */}
      <div className="bg-gray-50 rounded-lg p-6 mb-8">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Booking Summary</h3>
        <div className="flex justify-between items-start">
          <div>
            <h4 className="font-medium text-gray-900">{result.name}</h4>
            <p className="text-gray-600">{result.description}</p>
            {result.rating && (
              <div className="flex items-center space-x-1 mt-2">
                <Star className="h-4 w-4 text-yellow-400 fill-current" />
                <span className="text-sm">{result.rating}</span>
              </div>
            )}
          </div>
          <div className="text-right">
            <div className="text-xl font-bold text-gray-900">
              {result.currency} {result.price}
            </div>
          </div>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-8">
        {/* Guest Information */}
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Guest Information</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              type="text"
              placeholder="First Name"
              value={guestInfo.firstName}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                setGuestInfo(prev => ({ ...prev, firstName: e.target.value }))
              }
              required
            />
            <Input
              type="text"
              placeholder="Last Name"
              value={guestInfo.lastName}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                setGuestInfo(prev => ({ ...prev, lastName: e.target.value }))
              }
              required
            />
            <Input
              type="email"
              placeholder="Email"
              value={guestInfo.email}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                setGuestInfo(prev => ({ ...prev, email: e.target.value }))
              }
              required
            />
            <Input
              type="tel"
              placeholder="Phone"
              value={guestInfo.phone}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                setGuestInfo(prev => ({ ...prev, phone: e.target.value }))
              }
              required
            />
          </div>
        </div>

        {/* Payment Information */}
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Payment Information</h3>
          <div className="space-y-4">
            <Input
              type="text"
              placeholder="Card Number"
              value={paymentInfo.cardNumber}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                setPaymentInfo(prev => ({ ...prev, cardNumber: e.target.value }))
              }
              icon={<DollarSign className="h-5 w-5" />}
              required
            />
            <div className="grid grid-cols-2 gap-4">
              <Input
                type="text"
                placeholder="MM/YY"
                value={paymentInfo.expiryDate}
                onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                  setPaymentInfo(prev => ({ ...prev, expiryDate: e.target.value }))
                }
                required
              />
              <Input
                type="text"
                placeholder="CVV"
                value={paymentInfo.cvv}
                onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                  setPaymentInfo(prev => ({ ...prev, cvv: e.target.value }))
                }
                required
              />
            </div>
            <Input
              type="text"
              placeholder="Billing Address"
              value={paymentInfo.billingAddress}
              onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
                setPaymentInfo(prev => ({ ...prev, billingAddress: e.target.value }))
              }
              required
            />
          </div>
        </div>

        <Button
          type="submit"
          className="w-full"
          loading={isLoading}
        >
          Complete Booking - {result.currency} {result.price}
        </Button>
      </form>
    </div>
  );
};