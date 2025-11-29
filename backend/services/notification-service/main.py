"""
Notification Service - Main FastAPI Application
Handles email, SMS, and push notifications for VoyageCraft platform
"""

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from contextlib import asynccontextmanager
import uvicorn
import logging
import os
from typing import Dict, List, Optional, Any
from datetime import datetime
from pydantic import BaseModel, Field
import jwt
import asyncio

from schemas import (
    NotificationRequest, NotificationResponse, BulkNotificationRequest,
    NotificationTemplate, NotificationPreferences, NotificationHistory,
    EmailNotification, SMSNotification, PushNotification,
    DeliveryStatus, NotificationStats
)
from repositories import NotificationRepository
from services import NotificationService

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Security
security = HTTPBearer()

# Global service instance
notification_service: Optional[NotificationService] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global notification_service
    
    try:
        # Initialize database connection
        db_url = os.getenv("DATABASE_URL", "postgresql://localhost/voyagecraft")
        repository = NotificationRepository(db_url)
        await repository.connect()
        
        # Initialize notification service with API keys
        notification_service = NotificationService(
            repository=repository,
            email_api_key=os.getenv("SENDGRID_API_KEY", ""),
            sms_api_key=os.getenv("TWILIO_AUTH_TOKEN", ""),
            sms_account_sid=os.getenv("TWILIO_ACCOUNT_SID", ""),
            push_api_key=os.getenv("FCM_SERVER_KEY", ""),
            smtp_host=os.getenv("SMTP_HOST", "smtp.gmail.com"),
            smtp_port=int(os.getenv("SMTP_PORT", "587")),
            smtp_username=os.getenv("SMTP_USERNAME", ""),
            smtp_password=os.getenv("SMTP_PASSWORD", "")
        )
        
        logger.info("Notification Service started successfully")
        yield
        
    except Exception as e:
        logger.error(f"Failed to start Notification Service: {e}")
        raise
    finally:
        # Cleanup
        if notification_service and notification_service.repository:
            await notification_service.repository.disconnect()
        logger.info("Notification Service stopped")

# Create FastAPI app
app = FastAPI(
    title="VoyageCraft Notification Service",
    description="Notification microservice for email, SMS, and push notifications",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Authentication dependency
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:
    """Verify JWT token and extract user info"""
    try:
        secret_key = os.getenv("JWT_SECRET_KEY", "your-secret-key")
        payload = jwt.decode(credentials.credentials, secret_key, algorithms=["HS256"])
        user_id = payload.get("sub")
        
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        
        return {"user_id": user_id, "payload": payload}
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    if notification_service:
        return await notification_service.health_check()
    return {"status": "unhealthy", "message": "Service not initialized"}

# Email notification endpoints

@app.post("/email/send", response_model=NotificationResponse)
async def send_email(
    email_data: EmailNotification,
    background_tasks: BackgroundTasks,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Send email notification"""
    
    notification_request = NotificationRequest(
        user_id=current_user["user_id"],
        type="email",
        channel="email",
        recipient=email_data.to_email,
        subject=email_data.subject,
        content=email_data.content,
        template_id=email_data.template_id,
        template_data=email_data.template_data,
        priority=email_data.priority,
        scheduled_at=email_data.scheduled_at
    )
    
    # Send notification in background
    background_tasks.add_task(
        notification_service.send_notification,
        notification_request
    )
    
    return NotificationResponse(
        success=True,
        notification_id="pending",
        message="Email queued for delivery",
        status="queued"
    )

@app.post("/email/bulk", response_model=NotificationResponse)
async def send_bulk_email(
    bulk_request: BulkNotificationRequest,
    background_tasks: BackgroundTasks,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Send bulk email notifications"""
    
    # Process bulk email in background
    background_tasks.add_task(
        notification_service.send_bulk_notifications,
        bulk_request,
        current_user["user_id"]
    )
    
    return NotificationResponse(
        success=True,
        notification_id="bulk_pending",
        message=f"Bulk email queued for {len(bulk_request.recipients)} recipients",
        status="queued"
    )

# SMS notification endpoints

@app.post("/sms/send", response_model=NotificationResponse)
async def send_sms(
    sms_data: SMSNotification,
    background_tasks: BackgroundTasks,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Send SMS notification"""
    
    notification_request = NotificationRequest(
        user_id=current_user["user_id"],
        type="sms",
        channel="sms",
        recipient=sms_data.phone_number,
        content=sms_data.message,
        template_id=sms_data.template_id,
        template_data=sms_data.template_data,
        priority=sms_data.priority
    )
    
    # Send notification in background
    background_tasks.add_task(
        notification_service.send_notification,
        notification_request
    )
    
    return NotificationResponse(
        success=True,
        notification_id="pending",
        message="SMS queued for delivery",
        status="queued"
    )

# Push notification endpoints

@app.post("/push/send", response_model=NotificationResponse)
async def send_push_notification(
    push_data: PushNotification,
    background_tasks: BackgroundTasks,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Send push notification"""
    
    notification_request = NotificationRequest(
        user_id=current_user["user_id"],
        type="push",
        channel="push",
        recipient=push_data.device_token,
        subject=push_data.title,
        content=push_data.body,
        template_data=push_data.data,
        priority=push_data.priority
    )
    
    # Send notification in background
    background_tasks.add_task(
        notification_service.send_notification,
        notification_request
    )
    
    return NotificationResponse(
        success=True,
        notification_id="pending",
        message="Push notification queued for delivery",
        status="queued"
    )

# Template management endpoints

@app.post("/templates", response_model=Dict[str, Any])
async def create_template(
    template: NotificationTemplate,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Create notification template"""
    
    template_id = await notification_service.create_template(
        name=template.name,
        type=template.type,
        subject=template.subject,
        content=template.content,
        variables=template.variables,
        metadata=template.metadata
    )
    
    if template_id:
        return {
            "success": True,
            "template_id": template_id,
            "message": "Template created successfully"
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create template"
        )

@app.get("/templates", response_model=List[Dict[str, Any]])
async def get_templates(
    type: Optional[str] = None,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get notification templates"""
    return await notification_service.get_templates(type)

@app.get("/templates/{template_id}", response_model=Dict[str, Any])
async def get_template(
    template_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get specific template"""
    
    template = await notification_service.get_template(template_id)
    
    if template:
        return template
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

@app.put("/templates/{template_id}", response_model=Dict[str, Any])
async def update_template(
    template_id: str,
    template: NotificationTemplate,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Update notification template"""
    
    success = await notification_service.update_template(
        template_id=template_id,
        name=template.name,
        subject=template.subject,
        content=template.content,
        variables=template.variables,
        metadata=template.metadata
    )
    
    if success:
        return {
            "success": True,
            "message": "Template updated successfully"
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found or update failed"
        )

@app.delete("/templates/{template_id}")
async def delete_template(
    template_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Delete notification template"""
    
    success = await notification_service.delete_template(template_id)
    
    if success:
        return {"success": True, "message": "Template deleted successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

# User preferences endpoints

@app.get("/preferences", response_model=NotificationPreferences)
async def get_user_preferences(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get user notification preferences"""
    
    preferences = await notification_service.get_user_preferences(current_user["user_id"])
    
    if preferences:
        return NotificationPreferences(**preferences)
    else:
        # Return default preferences
        return NotificationPreferences(
            user_id=current_user["user_id"],
            email_enabled=True,
            sms_enabled=True,
            push_enabled=True,
            notification_types={
                "booking_confirmation": True,
                "trip_reminder": True,
                "payment_receipt": True,
                "travel_alert": True,
                "marketing": False
            }
        )

@app.put("/preferences", response_model=Dict[str, Any])
async def update_user_preferences(
    preferences: NotificationPreferences,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Update user notification preferences"""
    
    success = await notification_service.update_user_preferences(
        user_id=current_user["user_id"],
        preferences=preferences.dict()
    )
    
    if success:
        return {"success": True, "message": "Preferences updated successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update preferences"
        )

# Notification history endpoints

@app.get("/history", response_model=List[NotificationHistory])
async def get_notification_history(
    type: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 50,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get user's notification history"""
    
    history = await notification_service.get_notification_history(
        user_id=current_user["user_id"],
        type=type,
        status=status,
        limit=limit
    )
    
    return [NotificationHistory(**item) for item in history]

@app.get("/history/{notification_id}", response_model=NotificationHistory)
async def get_notification_details(
    notification_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get specific notification details"""
    
    notification = await notification_service.get_notification_details(
        notification_id=notification_id,
        user_id=current_user["user_id"]
    )
    
    if notification:
        return NotificationHistory(**notification)
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )

# Delivery status endpoints

@app.get("/status/{notification_id}", response_model=DeliveryStatus)
async def get_delivery_status(
    notification_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get delivery status of a notification"""
    
    status_info = await notification_service.get_delivery_status(
        notification_id=notification_id,
        user_id=current_user["user_id"]
    )
    
    if status_info:
        return DeliveryStatus(**status_info)
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )

# Analytics endpoints

@app.get("/analytics", response_model=NotificationStats)
async def get_notification_analytics(
    days: int = 30,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get notification analytics"""
    
    analytics = await notification_service.get_notification_analytics(
        user_id=current_user["user_id"],
        days=days
    )
    
    return NotificationStats(**analytics)

@app.get("/analytics/delivery-rates", response_model=Dict[str, Any])
async def get_delivery_rates(
    days: int = 30,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get delivery rate analytics"""
    
    return await notification_service.get_delivery_rate_analytics(
        user_id=current_user["user_id"],
        days=days
    )

# Webhook endpoints for delivery status updates

@app.post("/webhooks/email-status")
async def email_status_webhook(webhook_data: Dict[str, Any]):
    """Webhook for email delivery status updates (e.g., from SendGrid)"""
    
    # Process email status webhook
    await notification_service.process_delivery_webhook(
        provider="email",
        webhook_data=webhook_data
    )
    
    return {"status": "processed"}

@app.post("/webhooks/sms-status")
async def sms_status_webhook(webhook_data: Dict[str, Any]):
    """Webhook for SMS delivery status updates (e.g., from Twilio)"""
    
    # Process SMS status webhook
    await notification_service.process_delivery_webhook(
        provider="sms",
        webhook_data=webhook_data
    )
    
    return {"status": "processed"}

# Scheduled notifications

@app.post("/schedule", response_model=NotificationResponse)
async def schedule_notification(
    notification_request: NotificationRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Schedule a notification for future delivery"""
    
    if not notification_request.scheduled_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="scheduled_at is required for scheduled notifications"
        )
    
    notification_id = await notification_service.schedule_notification(notification_request)
    
    if notification_id:
        return NotificationResponse(
            success=True,
            notification_id=notification_id,
            message="Notification scheduled successfully",
            status="scheduled"
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to schedule notification"
        )

@app.delete("/schedule/{notification_id}")
async def cancel_scheduled_notification(
    notification_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Cancel a scheduled notification"""
    
    success = await notification_service.cancel_scheduled_notification(
        notification_id=notification_id,
        user_id=current_user["user_id"]
    )
    
    if success:
        return {"success": True, "message": "Scheduled notification cancelled"}
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scheduled notification not found"
        )

# Service integration endpoints

@app.post("/integrations/booking-confirmation")
async def send_booking_confirmation(
    booking_data: Dict[str, Any],
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Send booking confirmation notifications"""
    
    await notification_service.send_booking_confirmation(
        user_id=current_user["user_id"],
        booking_data=booking_data
    )
    
    return {"success": True, "message": "Booking confirmation sent"}

@app.post("/integrations/trip-reminder")
async def send_trip_reminder(
    trip_data: Dict[str, Any],
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Send trip reminder notifications"""
    
    await notification_service.send_trip_reminder(
        user_id=current_user["user_id"],
        trip_data=trip_data
    )
    
    return {"success": True, "message": "Trip reminder sent"}

@app.post("/integrations/payment-receipt")
async def send_payment_receipt(
    payment_data: Dict[str, Any],
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Send payment receipt notifications"""
    
    await notification_service.send_payment_receipt(
        user_id=current_user["user_id"],
        payment_data=payment_data
    )
    
    return {"success": True, "message": "Payment receipt sent"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8004,
        reload=True,
        log_level="info"
    )