"""
Business logic layer for Booking Service
Handles booking operations, external API integrations, and payment processing
"""

import asyncio
import aiohttp
import httpx
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta, date
from decimal import Decimal
import uuid
import hashlib
import hmac
from dataclasses import dataclass
from repositories import BookingRepository

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class BookingResult:
    """Result of booking operation"""
    success: bool
    booking_id: Optional[str] = None
    booking_reference: Optional[str] = None
    message: Optional[str] = None
    external_reference: Optional[str] = None
    confirmation_details: Optional[Dict[str, Any]] = None

@dataclass
class PaymentResult:
    """Result of payment operation"""
    success: bool
    payment_id: Optional[str] = None
    transaction_id: Optional[str] = None
    status: str = 'failed'
    message: Optional[str] = None

class ExternalAPIIntegration:
    """Base class for external API integrations"""
    
    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url
        self.session: Optional[httpx.AsyncClient] = None
    
    async def __aenter__(self):
        self.session = httpx.AsyncClient(timeout=30.0)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.aclose()
    
    def _get_headers(self) -> Dict[str, str]:
        """Get common headers for API requests"""
        return {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
            'User-Agent': 'VoyageCraft/1.0'
        }

class FlightBookingAPI(ExternalAPIIntegration):
    """Integration with flight booking API (e.g., Amadeus, Skyscanner)"""
    
    async def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: date,
        return_date: Optional[date] = None,
        passengers: int = 1,
        cabin_class: str = 'economy'
    ) -> List[Dict[str, Any]]:
        """Search for available flights"""
        
        search_params = {
            'origin': origin,
            'destination': destination,
            'departureDate': departure_date.isoformat(),
            'passengers': passengers,
            'cabinClass': cabin_class
        }
        
        if return_date:
            search_params['returnDate'] = return_date.isoformat()
        
        try:
            response = await self.session.get(
                f"{self.base_url}/flights/search",
                params=search_params,
                headers=self._get_headers()
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('flights', [])
            else:
                logger.error(f"Flight search failed: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Flight search error: {e}")
            return []
    
    async def book_flight(
        self,
        flight_id: str,
        passenger_info: List[Dict[str, Any]],
        payment_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Book a flight"""
        
        booking_payload = {
            'flightId': flight_id,
            'passengers': passenger_info,
            'payment': payment_info
        }
        
        try:
            response = await self.session.post(
                f"{self.base_url}/flights/book",
                json=booking_payload,
                headers=self._get_headers()
            )
            
            data = response.json()
            
            if response.status_code == 201:
                return {
                    'success': True,
                    'booking_reference': data.get('bookingReference'),
                    'confirmation': data.get('confirmation'),
                    'tickets': data.get('tickets', [])
                }
            else:
                return {
                    'success': False,
                    'error': data.get('error', 'Booking failed')
                }
                
        except Exception as e:
            logger.error(f"Flight booking error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    async def cancel_booking(self, booking_reference: str) -> Dict[str, Any]:
        """Cancel a flight booking"""
        
        try:
            response = await self.session.delete(
                f"{self.base_url}/flights/bookings/{booking_reference}",
                headers=self._get_headers()
            )
            
            if response.status_code == 200:
                return {'success': True, 'refund_info': response.json()}
            else:
                return {'success': False, 'error': 'Cancellation failed'}
                
        except Exception as e:
            logger.error(f"Flight cancellation error: {e}")
            return {'success': False, 'error': str(e)}

class HotelBookingAPI(ExternalAPIIntegration):
    """Integration with hotel booking API (e.g., Booking.com, Expedia)"""
    
    async def search_hotels(
        self,
        destination: str,
        check_in: date,
        check_out: date,
        guests: int = 1,
        rooms: int = 1
    ) -> List[Dict[str, Any]]:
        """Search for available hotels"""
        
        search_params = {
            'destination': destination,
            'checkIn': check_in.isoformat(),
            'checkOut': check_out.isoformat(),
            'guests': guests,
            'rooms': rooms
        }
        
        try:
            response = await self.session.get(
                f"{self.base_url}/hotels/search",
                params=search_params,
                headers=self._get_headers()
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('hotels', [])
            else:
                logger.error(f"Hotel search failed: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Hotel search error: {e}")
            return []
    
    async def book_hotel(
        self,
        hotel_id: str,
        room_id: str,
        guest_info: Dict[str, Any],
        payment_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Book a hotel room"""
        
        booking_payload = {
            'hotelId': hotel_id,
            'roomId': room_id,
            'guestInfo': guest_info,
            'payment': payment_info
        }
        
        try:
            response = await self.session.post(
                f"{self.base_url}/hotels/book",
                json=booking_payload,
                headers=self._get_headers()
            )
            
            data = response.json()
            
            if response.status_code == 201:
                return {
                    'success': True,
                    'booking_reference': data.get('bookingReference'),
                    'confirmation': data.get('confirmation'),
                    'voucher': data.get('voucher')
                }
            else:
                return {
                    'success': False,
                    'error': data.get('error', 'Booking failed')
                }
                
        except Exception as e:
            logger.error(f"Hotel booking error: {e}")
            return {
                'success': False,
                'error': str(e)
            }

class ActivityBookingAPI(ExternalAPIIntegration):
    """Integration with activity booking API (e.g., Viator, GetYourGuide)"""
    
    async def search_activities(
        self,
        destination: str,
        date: Optional[date] = None,
        category: Optional[str] = None,
        participants: int = 1
    ) -> List[Dict[str, Any]]:
        """Search for available activities"""
        
        search_params = {
            'destination': destination,
            'participants': participants
        }
        
        if date:
            search_params['date'] = date.isoformat()
        
        if category:
            search_params['category'] = category
        
        try:
            response = await self.session.get(
                f"{self.base_url}/activities/search",
                params=search_params,
                headers=self._get_headers()
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('activities', [])
            else:
                logger.error(f"Activity search failed: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Activity search error: {e}")
            return []
    
    async def book_activity(
        self,
        activity_id: str,
        date: date,
        time_slot: str,
        participant_info: List[Dict[str, Any]],
        payment_info: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Book an activity"""
        
        booking_payload = {
            'activityId': activity_id,
            'date': date.isoformat(),
            'timeSlot': time_slot,
            'participants': participant_info,
            'payment': payment_info
        }
        
        try:
            response = await self.session.post(
                f"{self.base_url}/activities/book",
                json=booking_payload,
                headers=self._get_headers()
            )
            
            data = response.json()
            
            if response.status_code == 201:
                return {
                    'success': True,
                    'booking_reference': data.get('bookingReference'),
                    'confirmation': data.get('confirmation'),
                    'tickets': data.get('tickets', [])
                }
            else:
                return {
                    'success': False,
                    'error': data.get('error', 'Booking failed')
                }
                
        except Exception as e:
            logger.error(f"Activity booking error: {e}")
            return {
                'success': False,
                'error': str(e)
            }

class PaymentProcessor:
    """Payment processing service"""
    
    def __init__(self, stripe_key: str, paypal_client_id: str):
        self.stripe_key = stripe_key
        self.paypal_client_id = paypal_client_id
    
    async def process_card_payment(
        self,
        amount: float,
        currency: str,
        card_info: Dict[str, Any],
        customer_info: Dict[str, Any]
    ) -> PaymentResult:
        """Process credit card payment using Stripe"""
        
        try:
            # Simulate Stripe payment processing
            payment_intent = {
                'amount': int(amount * 100),  # Stripe uses cents
                'currency': currency.lower(),
                'payment_method': {
                    'type': 'card',
                    'card': card_info
                },
                'customer': customer_info
            }
            
            # In real implementation, you would use Stripe SDK
            # stripe.PaymentIntent.create(**payment_intent)
            
            # Simulate successful payment
            transaction_id = f"txn_{uuid.uuid4().hex[:16]}"
            
            return PaymentResult(
                success=True,
                transaction_id=transaction_id,
                status='completed',
                message='Payment processed successfully'
            )
            
        except Exception as e:
            logger.error(f"Card payment error: {e}")
            return PaymentResult(
                success=False,
                status='failed',
                message=str(e)
            )
    
    async def process_paypal_payment(
        self,
        amount: float,
        currency: str,
        paypal_info: Dict[str, Any]
    ) -> PaymentResult:
        """Process PayPal payment"""
        
        try:
            # Simulate PayPal payment processing
            transaction_id = f"pp_{uuid.uuid4().hex[:16]}"
            
            return PaymentResult(
                success=True,
                transaction_id=transaction_id,
                status='completed',
                message='PayPal payment processed successfully'
            )
            
        except Exception as e:
            logger.error(f"PayPal payment error: {e}")
            return PaymentResult(
                success=False,
                status='failed',
                message=str(e)
            )
    
    async def refund_payment(
        self,
        transaction_id: str,
        amount: Optional[float] = None
    ) -> PaymentResult:
        """Process refund"""
        
        try:
            # Simulate refund processing
            refund_id = f"ref_{uuid.uuid4().hex[:16]}"
            
            return PaymentResult(
                success=True,
                transaction_id=refund_id,
                status='refunded',
                message='Refund processed successfully'
            )
            
        except Exception as e:
            logger.error(f"Refund error: {e}")
            return PaymentResult(
                success=False,
                status='failed',
                message=str(e)
            )

class BookingService:
    """Main booking service class"""
    
    def __init__(
        self,
        repository: BookingRepository,
        flight_api_key: str,
        hotel_api_key: str,
        activity_api_key: str,
        stripe_key: str,
        paypal_client_id: str
    ):
        self.repository = repository
        self.flight_api_key = flight_api_key
        self.hotel_api_key = hotel_api_key
        self.activity_api_key = activity_api_key
        
        self.payment_processor = PaymentProcessor(stripe_key, paypal_client_id)
    
    # Flight booking operations
    
    async def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: date,
        return_date: Optional[date] = None,
        passengers: int = 1,
        cabin_class: str = 'economy'
    ) -> List[Dict[str, Any]]:
        """Search for flights"""
        
        async with FlightBookingAPI(self.flight_api_key, "https://api.flight-booking.com") as flight_api:
            return await flight_api.search_flights(
                origin, destination, departure_date, return_date, passengers, cabin_class
            )
    
    async def book_flight(
        self,
        user_id: str,
        flight_details: Dict[str, Any],
        passengers: List[Dict[str, Any]],
        payment_info: Dict[str, Any]
    ) -> BookingResult:
        """Book a flight with payment processing"""
        
        try:
            # First, process payment
            payment_result = await self._process_payment(
                payment_info['amount'],
                payment_info['currency'],
                payment_info['method'],
                payment_info.get('details', {})
            )
            
            if not payment_result.success:
                return BookingResult(
                    success=False,
                    message=f"Payment failed: {payment_result.message}"
                )
            
            # Save payment record
            payment_id = await self.repository.save_payment(
                user_id=user_id,
                booking_id="",  # Will update after booking creation
                payment_data={
                    'amount': payment_info['amount'],
                    'currency': payment_info['currency'],
                    'payment_method': payment_info['method'],
                    'transaction_id': payment_result.transaction_id,
                    'status': payment_result.status
                }
            )
            
            # Book flight through external API
            async with FlightBookingAPI(self.flight_api_key, "https://api.flight-booking.com") as flight_api:
                external_booking = await flight_api.book_flight(
                    flight_details['flight_id'],
                    passengers,
                    {'transaction_id': payment_result.transaction_id}
                )
            
            if not external_booking['success']:
                # Refund payment if booking fails
                await self.payment_processor.refund_payment(payment_result.transaction_id)
                return BookingResult(
                    success=False,
                    message=f"Flight booking failed: {external_booking['error']}"
                )
            
            # Save booking to database
            booking_data = {
                'flight_details': flight_details,
                'passengers': passengers,
                'total_amount': payment_info['amount'],
                'currency': payment_info['currency'],
                'departure_date': flight_details.get('departure_date')
            }
            
            booking_id = await self.repository.save_flight_booking(user_id, booking_data)
            
            if booking_id:
                # Update payment with booking ID
                # In a real implementation, you'd have an update method
                
                return BookingResult(
                    success=True,
                    booking_id=booking_id,
                    booking_reference=external_booking['booking_reference'],
                    message="Flight booked successfully",
                    external_reference=external_booking['booking_reference'],
                    confirmation_details=external_booking['confirmation']
                )
            else:
                return BookingResult(
                    success=False,
                    message="Failed to save booking"
                )
                
        except Exception as e:
            logger.error(f"Flight booking error: {e}")
            return BookingResult(
                success=False,
                message=str(e)
            )
    
    # Hotel booking operations
    
    async def search_hotels(
        self,
        destination: str,
        check_in: date,
        check_out: date,
        guests: int = 1,
        rooms: int = 1
    ) -> List[Dict[str, Any]]:
        """Search for hotels"""
        
        async with HotelBookingAPI(self.hotel_api_key, "https://api.hotel-booking.com") as hotel_api:
            return await hotel_api.search_hotels(destination, check_in, check_out, guests, rooms)
    
    async def book_hotel(
        self,
        user_id: str,
        hotel_details: Dict[str, Any],
        guest_info: Dict[str, Any],
        payment_info: Dict[str, Any]
    ) -> BookingResult:
        """Book a hotel with payment processing"""
        
        try:
            # Process payment
            payment_result = await self._process_payment(
                payment_info['amount'],
                payment_info['currency'],
                payment_info['method'],
                payment_info.get('details', {})
            )
            
            if not payment_result.success:
                return BookingResult(
                    success=False,
                    message=f"Payment failed: {payment_result.message}"
                )
            
            # Book hotel through external API
            async with HotelBookingAPI(self.hotel_api_key, "https://api.hotel-booking.com") as hotel_api:
                external_booking = await hotel_api.book_hotel(
                    hotel_details['hotel_id'],
                    hotel_details['room_id'],
                    guest_info,
                    {'transaction_id': payment_result.transaction_id}
                )
            
            if not external_booking['success']:
                await self.payment_processor.refund_payment(payment_result.transaction_id)
                return BookingResult(
                    success=False,
                    message=f"Hotel booking failed: {external_booking['error']}"
                )
            
            # Save booking to database
            booking_data = {
                'hotel_details': hotel_details,
                'guest_info': guest_info,
                'total_amount': payment_info['amount'],
                'currency': payment_info['currency'],
                'check_in_date': hotel_details.get('check_in_date'),
                'check_out_date': hotel_details.get('check_out_date')
            }
            
            booking_id = await self.repository.save_hotel_booking(user_id, booking_data)
            
            if booking_id:
                return BookingResult(
                    success=True,
                    booking_id=booking_id,
                    booking_reference=external_booking['booking_reference'],
                    message="Hotel booked successfully",
                    external_reference=external_booking['booking_reference'],
                    confirmation_details=external_booking['confirmation']
                )
            else:
                return BookingResult(
                    success=False,
                    message="Failed to save booking"
                )
                
        except Exception as e:
            logger.error(f"Hotel booking error: {e}")
            return BookingResult(
                success=False,
                message=str(e)
            )
    
    # Activity booking operations
    
    async def search_activities(
        self,
        destination: str,
        date: Optional[date] = None,
        category: Optional[str] = None,
        participants: int = 1
    ) -> List[Dict[str, Any]]:
        """Search for activities"""
        
        async with ActivityBookingAPI(self.activity_api_key, "https://api.activity-booking.com") as activity_api:
            return await activity_api.search_activities(destination, date, category, participants)
    
    async def book_activity(
        self,
        user_id: str,
        activity_details: Dict[str, Any],
        participant_info: List[Dict[str, Any]],
        payment_info: Dict[str, Any]
    ) -> BookingResult:
        """Book an activity with payment processing"""
        
        try:
            # Process payment
            payment_result = await self._process_payment(
                payment_info['amount'],
                payment_info['currency'],
                payment_info['method'],
                payment_info.get('details', {})
            )
            
            if not payment_result.success:
                return BookingResult(
                    success=False,
                    message=f"Payment failed: {payment_result.message}"
                )
            
            # Book activity through external API
            async with ActivityBookingAPI(self.activity_api_key, "https://api.activity-booking.com") as activity_api:
                external_booking = await activity_api.book_activity(
                    activity_details['activity_id'],
                    activity_details['date'],
                    activity_details['time_slot'],
                    participant_info,
                    {'transaction_id': payment_result.transaction_id}
                )
            
            if not external_booking['success']:
                await self.payment_processor.refund_payment(payment_result.transaction_id)
                return BookingResult(
                    success=False,
                    message=f"Activity booking failed: {external_booking['error']}"
                )
            
            # Save booking to database
            booking_data = {
                'activity_details': activity_details,
                'participant_info': participant_info,
                'total_amount': payment_info['amount'],
                'currency': payment_info['currency'],
                'activity_date': activity_details.get('date')
            }
            
            booking_id = await self.repository.save_activity_booking(user_id, booking_data)
            
            if booking_id:
                return BookingResult(
                    success=True,
                    booking_id=booking_id,
                    booking_reference=external_booking['booking_reference'],
                    message="Activity booked successfully",
                    external_reference=external_booking['booking_reference'],
                    confirmation_details=external_booking['confirmation']
                )
            else:
                return BookingResult(
                    success=False,
                    message="Failed to save booking"
                )
                
        except Exception as e:
            logger.error(f"Activity booking error: {e}")
            return BookingResult(
                success=False,
                message=str(e)
            )
    
    # Payment processing
    
    async def _process_payment(
        self,
        amount: float,
        currency: str,
        method: str,
        details: Dict[str, Any]
    ) -> PaymentResult:
        """Process payment based on method"""
        
        if method == 'card':
            return await self.payment_processor.process_card_payment(
                amount, currency, details.get('card', {}), details.get('customer', {})
            )
        elif method == 'paypal':
            return await self.payment_processor.process_paypal_payment(
                amount, currency, details.get('paypal', {})
            )
        else:
            return PaymentResult(
                success=False,
                status='failed',
                message=f"Unsupported payment method: {method}"
            )
    
    # Booking management
    
    async def get_booking_details(
        self,
        booking_id: str,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get detailed booking information"""
        return await self.repository.get_booking_by_id(booking_id, user_id)
    
    async def get_user_bookings(
        self,
        user_id: str,
        status: Optional[str] = None,
        booking_type: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get user's bookings with filters"""
        return await self.repository.get_user_bookings(user_id, status, booking_type, limit)
    
    async def cancel_booking(
        self,
        booking_id: str,
        user_id: str,
        reason: Optional[str] = None
    ) -> BookingResult:
        """Cancel a booking and process refund"""
        
        try:
            # Get booking details
            booking = await self.repository.get_booking_by_id(booking_id, user_id)
            
            if not booking:
                return BookingResult(
                    success=False,
                    message="Booking not found"
                )
            
            if booking['status'] == 'cancelled':
                return BookingResult(
                    success=False,
                    message="Booking already cancelled"
                )
            
            # Cancel with external provider based on booking type
            cancellation_result = None
            
            if booking['booking_type'] == 'flight':
                async with FlightBookingAPI(self.flight_api_key, "https://api.flight-booking.com") as flight_api:
                    cancellation_result = await flight_api.cancel_booking(booking['booking_reference'])
            
            # Update booking status
            success = await self.repository.update_booking_status(booking_id, user_id, 'cancelled')
            
            if success:
                return BookingResult(
                    success=True,
                    booking_id=booking_id,
                    message="Booking cancelled successfully"
                )
            else:
                return BookingResult(
                    success=False,
                    message="Failed to cancel booking"
                )
                
        except Exception as e:
            logger.error(f"Booking cancellation error: {e}")
            return BookingResult(
                success=False,
                message=str(e)
            )
    
    # Trip management
    
    async def create_trip(
        self,
        user_id: str,
        trip_name: str,
        description: str,
        destination: str,
        start_date: date,
        end_date: date,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[str]:
        """Create a new trip"""
        
        trip_data = {
            'trip_name': trip_name,
            'description': description,
            'destination': destination,
            'start_date': start_date,
            'end_date': end_date,
            'metadata': metadata or {}
        }
        
        return await self.repository.create_trip(user_id, trip_data)
    
    async def get_trip_details(
        self,
        trip_id: str,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get trip details with all associated bookings"""
        return await self.repository.get_trip_details(trip_id, user_id)
    
    async def get_user_trips(
        self,
        user_id: str,
        status: Optional[str] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Get user's trips"""
        return await self.repository.get_user_trips(user_id, status, limit)
    
    # Analytics
    
    async def get_booking_analytics(
        self,
        user_id: str,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get booking analytics for user"""
        return await self.repository.get_booking_analytics(user_id, days)
    
    # Health check
    
    async def health_check(self) -> Dict[str, Any]:
        """Check service health"""
        repository_health = await self.repository.health_check()
        
        return {
            'service': 'booking-service',
            'status': 'healthy' if repository_health['status'] == 'healthy' else 'unhealthy',
            'repository': repository_health,
            'external_apis': {
                'flight_api': 'configured',
                'hotel_api': 'configured',
                'activity_api': 'configured'
            },
            'timestamp': datetime.utcnow().isoformat()
        }