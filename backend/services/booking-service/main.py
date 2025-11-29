"""
Booking Service - Manages travel bookings, payments, and external API integrations
"""

from fastapi import FastAPI, HTTPException, Depends, Query, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import List, Optional, Dict, Any
import os
import logging
from datetime import datetime, date

from schemas import (
    FlightSearchRequest, FlightBookingRequest, FlightBookingResponse,
    HotelSearchRequest, HotelBookingRequest, HotelBookingResponse,
    ActivityBookingRequest, ActivityBookingResponse,
    BookingListResponse, BookingDetailsResponse,
    PaymentRequest, PaymentResponse
)
from services import BookingService
from repositories import BookingRepository

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global service instance
booking_service: Optional[BookingService] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    global booking_service
    
    logger.info("Starting Booking Service...")
    try:
        db_url = os.getenv("DATABASE_URL", "postgresql://localhost/voyagecraft")
        booking_service = BookingService(db_url)
        await booking_service.initialize()
        logger.info("Booking Service started successfully")
        yield
    except Exception as e:
        logger.error(f"Failed to start Booking Service: {e}")
        raise
    finally:
        if booking_service:
            await booking_service.shutdown()
        logger.info("Booking Service stopped")

# Create FastAPI app
app = FastAPI(
    title="VoyageCraft Booking Service",
    description="Travel booking management with external API integrations",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import shared utilities for auth
import sys
sys.path.append('../../shared')
from auth import AuthManager

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    if booking_service:
        service_health = await booking_service.get_service_health()
        return {
            "status": "healthy",
            "service": "booking-service",
            "timestamp": datetime.utcnow().isoformat(),
            "details": service_health
        }
    else:
        return {
            "status": "initializing",
            "service": "booking-service",
            "timestamp": datetime.utcnow().isoformat()
        }

# Flight booking endpoints
@app.post("/flights/search")
async def search_flights(
    search_request: FlightSearchRequest,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Search available flights"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    flights = await booking_service.search_flights(search_request)
    return {"flights": flights, "search_params": search_request.dict()}

@app.post("/flights/book", response_model=FlightBookingResponse)
async def book_flight(
    booking_request: FlightBookingRequest,
    user_id: str = Depends(AuthManager.get_current_user_id),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Book a flight"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    booking = await booking_service.book_flight(user_id, booking_request)
    
    # Send confirmation notification
    background_tasks.add_task(
        booking_service.send_booking_confirmation,
        user_id, booking.booking_id, "flight"
    )
    
    return booking

@app.get("/flights/booking/{booking_id}")
async def get_flight_booking(
    booking_id: str,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Get flight booking details"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    booking = await booking_service.get_booking_details(booking_id, user_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    return booking

# Hotel booking endpoints
@app.post("/hotels/search")
async def search_hotels(
    search_request: HotelSearchRequest,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Search available hotels"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    hotels = await booking_service.search_hotels(search_request)
    return {"hotels": hotels, "search_params": search_request.dict()}

@app.post("/hotels/book", response_model=HotelBookingResponse)
async def book_hotel(
    booking_request: HotelBookingRequest,
    user_id: str = Depends(AuthManager.get_current_user_id),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Book a hotel"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    booking = await booking_service.book_hotel(user_id, booking_request)
    
    # Send confirmation notification
    background_tasks.add_task(
        booking_service.send_booking_confirmation,
        user_id, booking.booking_id, "hotel"
    )
    
    return booking

@app.get("/hotels/booking/{booking_id}")
async def get_hotel_booking(
    booking_id: str,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Get hotel booking details"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    booking = await booking_service.get_booking_details(booking_id, user_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    return booking

# Activity booking endpoints
@app.post("/activities/book", response_model=ActivityBookingResponse)
async def book_activity(
    booking_request: ActivityBookingRequest,
    user_id: str = Depends(AuthManager.get_current_user_id),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Book an activity"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    booking = await booking_service.book_activity(user_id, booking_request)
    
    # Send confirmation notification
    background_tasks.add_task(
        booking_service.send_booking_confirmation,
        user_id, booking.booking_id, "activity"
    )
    
    return booking

@app.get("/activities/booking/{booking_id}")
async def get_activity_booking(
    booking_id: str,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Get activity booking details"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    booking = await booking_service.get_booking_details(booking_id, user_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    return booking

# General booking management
@app.get("/bookings", response_model=BookingListResponse)
async def get_user_bookings(
    user_id: str = Depends(AuthManager.get_current_user_id),
    status: Optional[str] = Query(default=None),
    booking_type: Optional[str] = Query(default=None),
    limit: int = Query(default=50, le=100)
):
    """Get user's bookings"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    bookings = await booking_service.get_user_bookings(user_id, status, booking_type, limit)
    return BookingListResponse(bookings=bookings, total_count=len(bookings))

@app.get("/bookings/{booking_id}", response_model=BookingDetailsResponse)
async def get_booking_details(
    booking_id: str,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Get detailed booking information"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    booking = await booking_service.get_booking_details(booking_id, user_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    return booking

@app.put("/bookings/{booking_id}/cancel")
async def cancel_booking(
    booking_id: str,
    user_id: str = Depends(AuthManager.get_current_user_id),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Cancel a booking"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    success = await booking_service.cancel_booking(booking_id, user_id)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot cancel booking")
    
    # Send cancellation notification
    background_tasks.add_task(
        booking_service.send_cancellation_notification,
        user_id, booking_id
    )
    
    return {"message": "Booking cancelled successfully"}

@app.put("/bookings/{booking_id}/modify")
async def modify_booking(
    booking_id: str,
    modification_data: Dict[str, Any],
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Modify an existing booking"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    modified_booking = await booking_service.modify_booking(booking_id, user_id, modification_data)
    if not modified_booking:
        raise HTTPException(status_code=400, detail="Cannot modify booking")
    
    return modified_booking

# Payment endpoints
@app.post("/payments/process", response_model=PaymentResponse)
async def process_payment(
    payment_request: PaymentRequest,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Process payment for booking"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    payment_result = await booking_service.process_payment(user_id, payment_request)
    return payment_result

@app.get("/payments/{payment_id}")
async def get_payment_details(
    payment_id: str,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Get payment details"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    payment = await booking_service.get_payment_details(payment_id, user_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    return payment

# Trip management endpoints
@app.post("/trips/create")
async def create_trip(
    trip_data: Dict[str, Any],
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Create a new trip with multiple bookings"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    trip = await booking_service.create_trip(user_id, trip_data)
    return trip

@app.get("/trips")
async def get_user_trips(
    user_id: str = Depends(AuthManager.get_current_user_id),
    status: Optional[str] = Query(default=None),
    limit: int = Query(default=20, le=50)
):
    """Get user's trips"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    trips = await booking_service.get_user_trips(user_id, status, limit)
    return {"trips": trips}

@app.get("/trips/{trip_id}")
async def get_trip_details(
    trip_id: str,
    user_id: str = Depends(AuthManager.get_current_user_id)
):
    """Get detailed trip information"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    trip = await booking_service.get_trip_details(trip_id, user_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    
    return trip

# Analytics and reporting
@app.get("/analytics/booking-trends")
async def get_booking_trends(
    user_id: str = Depends(AuthManager.get_current_user_id),
    time_period: str = Query(default="month", pattern="^(week|month|quarter|year)$")
):
    """Get booking trends and analytics"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    trends = await booking_service.get_booking_analytics(user_id, time_period)
    return trends

@app.get("/analytics/spending")
async def get_spending_analytics(
    user_id: str = Depends(AuthManager.get_current_user_id),
    time_period: str = Query(default="year", pattern="^(month|quarter|year)$")
):
    """Get user spending analytics"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    spending = await booking_service.get_spending_analytics(user_id, time_period)
    return spending

# External API integration status
@app.get("/integrations/status")
async def get_integration_status():
    """Get status of external API integrations"""
    if not booking_service:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    status = await booking_service.get_integration_status()
    return status

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)