"""
Pydantic schemas for Notification Service
Defines data models for notifications, templates, preferences, and analytics
"""

from pydantic import BaseModel, Field, EmailStr, validator
from typing import Dict, List, Optional, Any, Union
from datetime import datetime, date
from enum import Enum

# Enums

class NotificationType(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"

class NotificationChannel(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    IN_APP = "in_app"

class NotificationPriority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"

class NotificationStatus(str, Enum):
    PENDING = "pending"
    QUEUED = "queued"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    CANCELLED = "cancelled"
    SCHEDULED = "scheduled"

class TemplateType(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"

# Base notification schemas

class NotificationRequest(BaseModel):
    """Base notification request schema"""
    user_id: str = Field(..., description="User ID for the notification")
    type: NotificationType = Field(..., description="Type of notification")
    channel: NotificationChannel = Field(..., description="Notification channel")
    recipient: str = Field(..., description="Recipient identifier (email, phone, device token)")
    subject: Optional[str] = Field(None, description="Notification subject (for email/push)")
    content: str = Field(..., description="Notification content/message")
    template_id: Optional[str] = Field(None, description="Template ID to use")
    template_data: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Data for template rendering")
    priority: NotificationPriority = Field(default=NotificationPriority.NORMAL, description="Notification priority")
    scheduled_at: Optional[datetime] = Field(None, description="Schedule notification for future delivery")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")

class NotificationResponse(BaseModel):
    """Notification response schema"""
    success: bool = Field(..., description="Whether the notification was processed successfully")
    notification_id: Optional[str] = Field(None, description="Unique notification ID")
    message: str = Field(..., description="Response message")
    status: NotificationStatus = Field(..., description="Current notification status")
    delivery_time: Optional[datetime] = Field(None, description="Expected or actual delivery time")
    external_id: Optional[str] = Field(None, description="External provider reference ID")

class BulkNotificationRequest(BaseModel):
    """Bulk notification request schema"""
    user_id: str = Field(..., description="User ID sending the bulk notification")
    type: NotificationType = Field(..., description="Type of notification")
    recipients: List[str] = Field(..., description="List of recipients")
    subject: Optional[str] = Field(None, description="Notification subject")
    content: str = Field(..., description="Notification content")
    template_id: Optional[str] = Field(None, description="Template ID to use")
    template_data: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Data for template rendering")
    priority: NotificationPriority = Field(default=NotificationPriority.NORMAL, description="Notification priority")
    personalized_data: Optional[Dict[str, Dict[str, Any]]] = Field(
        default_factory=dict,
        description="Personalized data per recipient"
    )

    @validator('recipients')
    def validate_recipients(cls, v):
        if not v or len(v) == 0:
            raise ValueError("Recipients list cannot be empty")
        if len(v) > 1000:
            raise ValueError("Cannot send to more than 1000 recipients at once")
        return v

# Email notification schemas

class EmailNotification(BaseModel):
    """Email notification schema"""
    to_email: EmailStr = Field(..., description="Recipient email address")
    subject: str = Field(..., min_length=1, max_length=200, description="Email subject")
    content: str = Field(..., min_length=1, description="Email content (HTML or plain text)")
    from_email: Optional[EmailStr] = Field(None, description="Sender email address")
    from_name: Optional[str] = Field(None, description="Sender name")
    reply_to: Optional[EmailStr] = Field(None, description="Reply-to email address")
    cc: Optional[List[EmailStr]] = Field(default_factory=list, description="CC recipients")
    bcc: Optional[List[EmailStr]] = Field(default_factory=list, description="BCC recipients")
    attachments: Optional[List[Dict[str, Any]]] = Field(default_factory=list, description="Email attachments")
    template_id: Optional[str] = Field(None, description="Email template ID")
    template_data: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Template data")
    priority: NotificationPriority = Field(default=NotificationPriority.NORMAL, description="Email priority")
    scheduled_at: Optional[datetime] = Field(None, description="Schedule email for future delivery")
    is_html: bool = Field(default=True, description="Whether content is HTML")

class SMSNotification(BaseModel):
    """SMS notification schema"""
    phone_number: str = Field(..., pattern=r'^\+[1-9]\d{1,14}$', description="Recipient phone number in E.164 format")
    message: str = Field(..., min_length=1, max_length=1600, description="SMS message content")
    from_number: Optional[str] = Field(None, description="Sender phone number")
    template_id: Optional[str] = Field(None, description="SMS template ID")
    template_data: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Template data")
    priority: NotificationPriority = Field(default=NotificationPriority.NORMAL, description="SMS priority")
    media_urls: Optional[List[str]] = Field(default_factory=list, description="Media URLs for MMS")

class PushNotification(BaseModel):
    """Push notification schema"""
    device_token: str = Field(..., description="Device token for push notification")
    title: str = Field(..., min_length=1, max_length=100, description="Push notification title")
    body: str = Field(..., min_length=1, max_length=500, description="Push notification body")
    icon: Optional[str] = Field(None, description="Notification icon URL")
    image: Optional[str] = Field(None, description="Notification image URL")
    badge: Optional[int] = Field(None, ge=0, description="Badge count")
    sound: Optional[str] = Field(None, description="Notification sound")
    data: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Custom data payload")
    priority: NotificationPriority = Field(default=NotificationPriority.NORMAL, description="Push priority")
    collapse_key: Optional[str] = Field(None, description="Collapse key for grouping notifications")
    time_to_live: Optional[int] = Field(None, ge=0, le=2419200, description="TTL in seconds (max 28 days)")

# Template schemas

class NotificationTemplate(BaseModel):
    """Notification template schema"""
    name: str = Field(..., min_length=1, max_length=100, description="Template name")
    type: TemplateType = Field(..., description="Template type")
    subject: Optional[str] = Field(None, max_length=200, description="Template subject (for email/push)")
    content: str = Field(..., min_length=1, description="Template content with variables")
    variables: List[str] = Field(default_factory=list, description="List of template variables")
    description: Optional[str] = Field(None, max_length=500, description="Template description")
    is_active: bool = Field(default=True, description="Whether template is active")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Template metadata")

    @validator('content')
    def validate_content(cls, v, values):
        """Validate that content contains placeholder variables"""
        variables = values.get('variables', [])
        for var in variables:
            placeholder = f"{{{{{var}}}}}"
            if placeholder not in v:
                raise ValueError(f"Template content must contain placeholder {placeholder}")
        return v

# User preferences schemas

class NotificationPreferences(BaseModel):
    """User notification preferences schema"""
    user_id: str = Field(..., description="User ID")
    email_enabled: bool = Field(default=True, description="Enable email notifications")
    sms_enabled: bool = Field(default=True, description="Enable SMS notifications")
    push_enabled: bool = Field(default=True, description="Enable push notifications")
    quiet_hours_start: Optional[str] = Field(None, pattern=r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$', description="Quiet hours start time (HH:MM)")
    quiet_hours_end: Optional[str] = Field(None, pattern=r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$', description="Quiet hours end time (HH:MM)")
    timezone: Optional[str] = Field(None, description="User timezone")
    language: str = Field(default="en", description="Preferred language")
    notification_types: Dict[str, bool] = Field(
        default_factory=lambda: {
            "booking_confirmation": True,
            "trip_reminder": True,
            "payment_receipt": True,
            "travel_alert": True,
            "marketing": False,
            "system_updates": True
        },
        description="Notification type preferences"
    )
    delivery_preferences: Dict[str, List[str]] = Field(
        default_factory=lambda: {
            "booking_confirmation": ["email", "push"],
            "trip_reminder": ["email", "sms", "push"],
            "payment_receipt": ["email"],
            "travel_alert": ["push", "sms"],
            "marketing": ["email"],
            "system_updates": ["push"]
        },
        description="Preferred delivery channels per notification type"
    )

# History and tracking schemas

class NotificationHistory(BaseModel):
    """Notification history schema"""
    notification_id: str = Field(..., description="Notification ID")
    user_id: str = Field(..., description="User ID")
    type: NotificationType = Field(..., description="Notification type")
    channel: NotificationChannel = Field(..., description="Notification channel")
    recipient: str = Field(..., description="Recipient identifier")
    subject: Optional[str] = Field(None, description="Notification subject")
    content: str = Field(..., description="Notification content")
    status: NotificationStatus = Field(..., description="Current status")
    priority: NotificationPriority = Field(..., description="Notification priority")
    created_at: datetime = Field(..., description="Creation timestamp")
    sent_at: Optional[datetime] = Field(None, description="Sent timestamp")
    delivered_at: Optional[datetime] = Field(None, description="Delivered timestamp")
    opened_at: Optional[datetime] = Field(None, description="Opened timestamp")
    failed_at: Optional[datetime] = Field(None, description="Failed timestamp")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    external_id: Optional[str] = Field(None, description="External provider reference")
    template_id: Optional[str] = Field(None, description="Template used")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")

class DeliveryStatus(BaseModel):
    """Delivery status schema"""
    notification_id: str = Field(..., description="Notification ID")
    status: NotificationStatus = Field(..., description="Current delivery status")
    attempts: int = Field(default=0, description="Number of delivery attempts")
    last_attempt: Optional[datetime] = Field(None, description="Last delivery attempt timestamp")
    next_attempt: Optional[datetime] = Field(None, description="Next delivery attempt timestamp")
    delivery_details: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Provider-specific delivery details")
    error_details: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Error details if failed")

# Analytics schemas

class NotificationStats(BaseModel):
    """Notification statistics schema"""
    period_days: int = Field(..., description="Analysis period in days")
    total_sent: int = Field(default=0, description="Total notifications sent")
    total_delivered: int = Field(default=0, description="Total notifications delivered")
    total_failed: int = Field(default=0, description="Total notifications failed")
    total_opened: int = Field(default=0, description="Total notifications opened")
    delivery_rate: float = Field(default=0.0, description="Overall delivery rate percentage")
    open_rate: float = Field(default=0.0, description="Overall open rate percentage")
    stats_by_type: Dict[str, Dict[str, int]] = Field(
        default_factory=dict,
        description="Statistics broken down by notification type"
    )
    stats_by_channel: Dict[str, Dict[str, int]] = Field(
        default_factory=dict,
        description="Statistics broken down by channel"
    )
    daily_stats: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Daily statistics for the period"
    )

class DeliveryRateAnalytics(BaseModel):
    """Delivery rate analytics schema"""
    overall_rate: float = Field(..., description="Overall delivery rate")
    email_rate: float = Field(default=0.0, description="Email delivery rate")
    sms_rate: float = Field(default=0.0, description="SMS delivery rate")
    push_rate: float = Field(default=0.0, description="Push notification delivery rate")
    hourly_rates: Dict[int, float] = Field(default_factory=dict, description="Delivery rates by hour")
    daily_rates: Dict[str, float] = Field(default_factory=dict, description="Delivery rates by day")
    failure_reasons: Dict[str, int] = Field(default_factory=dict, description="Failure reason counts")

# Webhook schemas

class EmailWebhookEvent(BaseModel):
    """Email webhook event schema (e.g., SendGrid)"""
    email: EmailStr = Field(..., description="Recipient email")
    timestamp: int = Field(..., description="Event timestamp")
    event: str = Field(..., description="Event type (delivered, bounced, opened, etc.)")
    sg_event_id: Optional[str] = Field(None, description="SendGrid event ID")
    sg_message_id: Optional[str] = Field(None, description="SendGrid message ID")
    reason: Optional[str] = Field(None, description="Reason for bounce/failure")
    url: Optional[str] = Field(None, description="URL for click events")

class SMSWebhookEvent(BaseModel):
    """SMS webhook event schema (e.g., Twilio)"""
    message_sid: str = Field(..., description="Twilio message SID")
    message_status: str = Field(..., description="Message status")
    to: str = Field(..., description="Recipient phone number")
    from_: str = Field(..., alias="from", description="Sender phone number")
    error_code: Optional[str] = Field(None, description="Error code if failed")
    error_message: Optional[str] = Field(None, description="Error message if failed")

# Integration schemas

class BookingConfirmationData(BaseModel):
    """Booking confirmation notification data"""
    booking_id: str = Field(..., description="Booking ID")
    booking_type: str = Field(..., description="Type of booking (flight, hotel, activity)")
    booking_reference: str = Field(..., description="Booking reference number")
    destination: str = Field(..., description="Destination")
    dates: Dict[str, Any] = Field(..., description="Booking dates")
    amount: float = Field(..., description="Booking amount")
    currency: str = Field(..., description="Currency")
    customer_name: str = Field(..., description="Customer name")
    customer_email: EmailStr = Field(..., description="Customer email")
    customer_phone: Optional[str] = Field(None, description="Customer phone")

class TripReminderData(BaseModel):
    """Trip reminder notification data"""
    trip_id: str = Field(..., description="Trip ID")
    trip_name: str = Field(..., description="Trip name")
    destination: str = Field(..., description="Destination")
    start_date: date = Field(..., description="Trip start date")
    end_date: date = Field(..., description="Trip end date")
    days_until_trip: int = Field(..., description="Days until trip starts")
    customer_name: str = Field(..., description="Customer name")
    customer_email: EmailStr = Field(..., description="Customer email")
    customer_phone: Optional[str] = Field(None, description="Customer phone")

class PaymentReceiptData(BaseModel):
    """Payment receipt notification data"""
    payment_id: str = Field(..., description="Payment ID")
    transaction_id: str = Field(..., description="Transaction ID")
    amount: float = Field(..., description="Payment amount")
    currency: str = Field(..., description="Currency")
    payment_method: str = Field(..., description="Payment method")
    booking_reference: str = Field(..., description="Related booking reference")
    payment_date: datetime = Field(..., description="Payment date")
    customer_name: str = Field(..., description="Customer name")
    customer_email: EmailStr = Field(..., description="Customer email")

# Device management schemas

class DeviceRegistration(BaseModel):
    """Device registration for push notifications"""
    user_id: str = Field(..., description="User ID")
    device_token: str = Field(..., description="Device token")
    device_type: str = Field(..., description="Device type (ios, android, web)")
    app_version: Optional[str] = Field(None, description="App version")
    os_version: Optional[str] = Field(None, description="OS version")
    is_active: bool = Field(default=True, description="Whether device is active")

class UnsubscribeRequest(BaseModel):
    """Unsubscribe request schema"""
    user_id: Optional[str] = Field(None, description="User ID (if authenticated)")
    email: Optional[EmailStr] = Field(None, description="Email address")
    phone: Optional[str] = Field(None, description="Phone number")
    notification_types: Optional[List[str]] = Field(None, description="Specific notification types to unsubscribe from")
    all_notifications: bool = Field(default=False, description="Unsubscribe from all notifications")