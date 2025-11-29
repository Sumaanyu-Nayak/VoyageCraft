"""
Booking Service Schemas - Pydantic models for travel bookings
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any, Union
from decimal import Decimal
from datetime import datetime, date
from enum import Enum

# Enums
class BookingStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"
    REFUNDED = "refunded"

class BookingType(str, Enum):
    FLIGHT = "flight"
    HOTEL = "hotel"
    ACTIVITY = "activity"
    PACKAGE = "package"

class PaymentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

class TripStatus(str, Enum):
    PLANNING = "planning"
    BOOKED = "booked"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

# Flight-related schemas
class FlightSearchRequest(BaseModel):
    origin: str = Field(..., description="Origin airport code or city")
    destination: str = Field(..., description="Destination airport code or city")
    departure_date: date = Field(..., description="Departure date")
    return_date: Optional[date] = Field(default=None, description="Return date for round trip")
    passengers: int = Field(default=1, ge=1, le=9, description="Number of passengers")
    class_type: str = Field(default="economy", pattern="^(economy|premium|business|first)$")
    flexible_dates: bool = Field(default=False, description="Allow flexible date search")

class PassengerInfo(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    date_of_birth: date
    passport_number: Optional[str] = Field(default=None, max_length=20)
    nationality: Optional[str] = Field(default=None, max_length=50)

class FlightBookingRequest(BaseModel):
    flight_id: str = Field(..., description="Flight identifier from search results")
    passengers: List[PassengerInfo] = Field(..., min_items=1, max_items=9)
    contact_email: str = Field(..., description="Contact email for booking")
    contact_phone: str = Field(..., description="Contact phone number")
    special_requests: Optional[str] = Field(default=None, max_length=500)
    seat_preferences: Optional[List[str]] = Field(default=None, description="Preferred seat numbers")

class FlightDetails(BaseModel):
    flight_number: str
    airline: str
    aircraft_type: str
    departure_airport: str
    arrival_airport: str
    departure_time: datetime
    arrival_time: datetime
    duration: str
    price: Decimal
    booking_class: str
    available_seats: int

class FlightBookingResponse(BaseModel):
    booking_id: str
    booking_reference: str
    status: BookingStatus
    flight_details: FlightDetails
    passengers: List[PassengerInfo]
    total_amount: Decimal
    currency: str = "USD"
    booking_date: datetime
    payment_due_date: datetime
    cancellation_policy: str

# Hotel-related schemas
class HotelSearchRequest(BaseModel):
    destination: str = Field(..., description="City or hotel location")
    check_in_date: date = Field(..., description="Check-in date")
    check_out_date: date = Field(..., description="Check-out date")
    guests: int = Field(default=1, ge=1, le=10, description="Number of guests")
    rooms: int = Field(default=1, ge=1, le=5, description="Number of rooms")
    star_rating: Optional[int] = Field(default=None, ge=1, le=5, description="Minimum star rating")
    price_range: Optional[tuple[float, float]] = Field(default=None, description="Price range per night")

    @field_validator('check_out_date')
    @classmethod
    def validate_checkout_date(cls, v, info):
        if 'check_in_date' in info.data and v <= info.data['check_in_date']:
            raise ValueError('check_out_date must be after check_in_date')
        return v

class HotelBookingRequest(BaseModel):
    hotel_id: str = Field(..., description="Hotel identifier from search results")
    room_type: str = Field(..., description="Selected room type")
    check_in_date: date
    check_out_date: date
    guests: int = Field(..., ge=1, le=10)
    rooms: int = Field(..., ge=1, le=5)
    guest_name: str = Field(..., description="Primary guest name")
    contact_email: str
    contact_phone: str
    special_requests: Optional[str] = Field(default=None, max_length=500)

class HotelDetails(BaseModel):
    hotel_name: str
    address: str
    star_rating: int
    room_type: str
    check_in_date: date
    check_out_date: date
    nights: int
    price_per_night: Decimal
    total_price: Decimal
    amenities: List[str]
    cancellation_policy: str

class HotelBookingResponse(BaseModel):
    booking_id: str
    booking_reference: str
    status: BookingStatus
    hotel_details: HotelDetails
    guest_name: str
    guests: int
    rooms: int
    total_amount: Decimal
    currency: str = "USD"
    booking_date: datetime
    payment_due_date: datetime

# Activity-related schemas
class ActivityBookingRequest(BaseModel):
    activity_id: str = Field(..., description="Activity identifier")
    activity_date: date = Field(..., description="Date of activity")
    participants: int = Field(..., ge=1, le=20, description="Number of participants")
    time_slot: Optional[str] = Field(default=None, description="Preferred time slot")
    contact_name: str = Field(..., description="Contact person name")
    contact_email: str
    contact_phone: str
    special_requirements: Optional[str] = Field(default=None, max_length=500)

class ActivityDetails(BaseModel):
    activity_name: str
    description: str
    location: str
    date: date
    time: str
    duration: str
    participants: int
    price_per_person: Decimal
    total_price: Decimal
    included: List[str]
    requirements: List[str]

class ActivityBookingResponse(BaseModel):
    booking_id: str
    booking_reference: str
    status: BookingStatus
    activity_details: ActivityDetails
    contact_name: str
    participants: int
    total_amount: Decimal
    currency: str = "USD"
    booking_date: datetime
    meeting_point: str
    contact_info: str

# Payment schemas
class PaymentMethod(BaseModel):
    type: str = Field(..., pattern="^(credit_card|debit_card|paypal|bank_transfer)$")
    card_number: Optional[str] = Field(default=None, description="Last 4 digits for display")
    card_holder_name: Optional[str] = Field(default=None)
    expiry_month: Optional[int] = Field(default=None, ge=1, le=12)
    expiry_year: Optional[int] = Field(default=None, ge=2024)
    cvv: Optional[str] = Field(default=None, min_length=3, max_length=4)

class PaymentRequest(BaseModel):
    booking_id: str = Field(..., description="Booking to pay for")
    amount: Decimal = Field(..., gt=0, description="Payment amount")
    currency: str = Field(default="USD", max_length=3)
    payment_method: PaymentMethod
    billing_address: Dict[str, str] = Field(..., description="Billing address")

class PaymentResponse(BaseModel):
    payment_id: str
    booking_id: str
    amount: Decimal
    currency: str
    status: PaymentStatus
    transaction_id: str
    payment_date: datetime
    payment_method_type: str

# Booking management schemas
class BookingSummary(BaseModel):
    booking_id: str
    booking_type: BookingType
    status: BookingStatus
    title: str
    description: str
    booking_date: datetime
    travel_date: date
    total_amount: Decimal
    currency: str

class BookingListResponse(BaseModel):
    bookings: List[BookingSummary]
    total_count: int

class BookingDetailsResponse(BaseModel):
    booking_id: str
    booking_type: BookingType
    status: BookingStatus
    booking_reference: str
    booking_date: datetime
    total_amount: Decimal
    currency: str
    details: Union[FlightDetails, HotelDetails, ActivityDetails]
    payment_status: PaymentStatus
    cancellation_policy: str
    modification_policy: str

# Trip management schemas
class TripBooking(BaseModel):
    booking_id: str
    booking_type: BookingType
    status: BookingStatus
    title: str
    date: date
    amount: Decimal

class Trip(BaseModel):
    trip_id: str
    trip_name: str
    description: Optional[str]
    destination: str
    start_date: date
    end_date: date
    status: TripStatus
    total_amount: Decimal
    currency: str
    bookings: List[TripBooking]
    created_date: datetime
    last_modified: datetime

# Analytics schemas
class BookingTrend(BaseModel):
    period: str
    booking_count: int
    total_amount: Decimal
    average_amount: Decimal
    top_destinations: List[str]

class SpendingAnalytics(BaseModel):
    period: str
    total_spent: Decimal
    currency: str
    breakdown_by_type: Dict[str, Decimal]
    breakdown_by_month: Dict[str, Decimal]
    average_trip_cost: Decimal
    most_expensive_booking: Dict[str, Any]

# Integration status schemas
class ExternalAPIStatus(BaseModel):
    service_name: str
    status: str  # "connected", "disconnected", "error"
    last_check: datetime
    response_time: Optional[float]
    error_message: Optional[str]

class IntegrationStatus(BaseModel):
    flight_apis: List[ExternalAPIStatus]
    hotel_apis: List[ExternalAPIStatus]
    payment_gateways: List[ExternalAPIStatus]
    notification_services: List[ExternalAPIStatus]
    overall_status: str