"""
Business logic layer for Notification Service
Handles email, SMS, push notifications, templates, and delivery tracking
"""

import asyncio
import aiosmtplib
import httpx
import json
import logging
from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import jinja2
import re
from dataclasses import dataclass

from repositories import NotificationRepository
from schemas import NotificationRequest, BulkNotificationRequest

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class DeliveryResult:
    """Result of notification delivery"""
    success: bool
    notification_id: Optional[str] = None
    external_id: Optional[str] = None
    message: Optional[str] = None
    delivery_details: Optional[Dict[str, Any]] = None

class EmailProvider:
    """Email delivery provider (SMTP/SendGrid)"""
    
    def __init__(
        self,
        smtp_host: str,
        smtp_port: int,
        smtp_username: str,
        smtp_password: str,
        sendgrid_api_key: Optional[str] = None
    ):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_username = smtp_username
        self.smtp_password = smtp_password
        self.sendgrid_api_key = sendgrid_api_key
        self.use_sendgrid = bool(sendgrid_api_key)
    
    async def send_email(
        self,
        to_email: str,
        subject: str,
        content: str,
        from_email: Optional[str] = None,
        from_name: Optional[str] = None,
        is_html: bool = True,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> DeliveryResult:
        """Send email using SMTP or SendGrid"""
        
        if self.use_sendgrid:
            return await self._send_via_sendgrid(
                to_email, subject, content, from_email, from_name, is_html, attachments
            )
        else:
            return await self._send_via_smtp(
                to_email, subject, content, from_email, from_name, is_html, attachments
            )
    
    async def _send_via_smtp(
        self,
        to_email: str,
        subject: str,
        content: str,
        from_email: Optional[str] = None,
        from_name: Optional[str] = None,
        is_html: bool = True,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> DeliveryResult:
        """Send email via SMTP"""
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{from_name} <{from_email}>" if from_name and from_email else (from_email or self.smtp_username)
            msg['To'] = to_email
            
            # Add content
            if is_html:
                msg.attach(MIMEText(content, 'html'))
            else:
                msg.attach(MIMEText(content, 'plain'))
            
            # Add attachments
            if attachments:
                for attachment in attachments:
                    if 'data' in attachment and 'filename' in attachment:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(attachment['data'])
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename= {attachment["filename"]}'
                        )
                        msg.attach(part)
            
            # Send email
            async with aiosmtplib.SMTP(hostname=self.smtp_host, port=self.smtp_port) as server:
                await server.starttls()
                await server.login(self.smtp_username, self.smtp_password)
                await server.send_message(msg)
            
            # Generate a message ID
            message_id = f"smtp_{datetime.utcnow().timestamp()}_{hash(to_email)}"
            
            return DeliveryResult(
                success=True,
                external_id=message_id,
                message="Email sent successfully via SMTP",
                delivery_details={'provider': 'smtp', 'method': 'aiosmtplib'}
            )
            
        except Exception as e:
            logger.error(f"SMTP email send error: {e}")
            return DeliveryResult(
                success=False,
                message=f"SMTP send failed: {str(e)}"
            )
    
    async def _send_via_sendgrid(
        self,
        to_email: str,
        subject: str,
        content: str,
        from_email: Optional[str] = None,
        from_name: Optional[str] = None,
        is_html: bool = True,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> DeliveryResult:
        """Send email via SendGrid API"""
        
        payload = {
            "personalizations": [
                {
                    "to": [{"email": to_email}],
                    "subject": subject
                }
            ],
            "from": {
                "email": from_email or "noreply@voyagecraft.com",
                "name": from_name or "VoyageCraft"
            },
            "content": [
                {
                    "type": "text/html" if is_html else "text/plain",
                    "value": content
                }
            ]
        }
        
        # Add attachments
        if attachments:
            payload["attachments"] = []
            for attachment in attachments:
                if 'data' in attachment and 'filename' in attachment:
                    payload["attachments"].append({
                        "content": attachment['data'],
                        "filename": attachment['filename'],
                        "type": attachment.get('type', 'application/octet-stream')
                    })
        
        headers = {
            'Authorization': f'Bearer {self.sendgrid_api_key}',
            'Content-Type': 'application/json'
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    'https://api.sendgrid.com/v3/mail/send',
                    json=payload,
                    headers=headers
                )
                
                if response.status_code == 202:
                    # Extract message ID from response headers
                    message_id = response.headers.get('X-Message-Id', 'unknown')
                    
                    return DeliveryResult(
                        success=True,
                        external_id=message_id,
                        message="Email sent successfully via SendGrid",
                        delivery_details={'provider': 'sendgrid', 'status_code': response.status_code}
                    )
                else:
                    error_detail = response.text
                    return DeliveryResult(
                        success=False,
                        message=f"SendGrid send failed: {error_detail}"
                    )
                    
        except Exception as e:
            logger.error(f"SendGrid email send error: {e}")
            return DeliveryResult(
                success=False,
                message=f"SendGrid send failed: {str(e)}"
            )

class SMSProvider:
    """SMS delivery provider (Twilio)"""
    
    def __init__(self, account_sid: str, auth_token: str, from_number: Optional[str] = None):
        self.account_sid = account_sid
        self.auth_token = auth_token
        self.from_number = from_number or "+1234567890"  # Default number
        self.base_url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}"
    
    async def send_sms(
        self,
        to_number: str,
        message: str,
        media_urls: Optional[List[str]] = None
    ) -> DeliveryResult:
        """Send SMS via Twilio"""
        
        payload = {
            'To': to_number,
            'From': self.from_number,
            'Body': message
        }
        
        if media_urls:
            payload['MediaUrl'] = media_urls
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/Messages.json",
                    data=payload,
                    auth=(self.account_sid, self.auth_token)
                )
                
                if response.status_code == 201:
                    data = response.json()
                    message_sid = data.get('sid')
                    
                    return DeliveryResult(
                        success=True,
                        external_id=message_sid,
                        message="SMS sent successfully via Twilio",
                        delivery_details={
                            'provider': 'twilio',
                            'status': data.get('status'),
                            'price': data.get('price'),
                            'direction': data.get('direction')
                        }
                    )
                else:
                    error_detail = response.text
                    return DeliveryResult(
                        success=False,
                        message=f"Twilio send failed: {error_detail}"
                    )
                    
        except Exception as e:
            logger.error(f"Twilio SMS send error: {e}")
            return DeliveryResult(
                success=False,
                message=f"Twilio send failed: {str(e)}"
            )

class PushProvider:
    """Push notification provider (FCM)"""
    
    def __init__(self, server_key: str):
        self.server_key = server_key
        self.fcm_url = "https://fcm.googleapis.com/fcm/send"
    
    async def send_push(
        self,
        device_token: str,
        title: str,
        body: str,
        data: Optional[Dict[str, Any]] = None,
        icon: Optional[str] = None,
        image: Optional[str] = None,
        sound: Optional[str] = None,
        badge: Optional[int] = None,
        priority: str = "normal"
    ) -> DeliveryResult:
        """Send push notification via FCM"""
        
        payload = {
            "to": device_token,
            "notification": {
                "title": title,
                "body": body
            },
            "priority": "high" if priority == "urgent" else "normal"
        }
        
        # Add optional notification fields
        if icon:
            payload["notification"]["icon"] = icon
        
        if image:
            payload["notification"]["image"] = image
        
        if sound:
            payload["notification"]["sound"] = sound
        
        if badge is not None:
            payload["notification"]["badge"] = badge
        
        # Add custom data
        if data:
            payload["data"] = data
        
        headers = {
            'Authorization': f'key={self.server_key}',
            'Content-Type': 'application/json'
        }
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.fcm_url,
                    json=payload,
                    headers=headers
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data.get('success', 0) > 0:
                        message_id = data.get('results', [{}])[0].get('message_id')
                        
                        return DeliveryResult(
                            success=True,
                            external_id=message_id,
                            message="Push notification sent successfully via FCM",
                            delivery_details={
                                'provider': 'fcm',
                                'success_count': data.get('success', 0),
                                'failure_count': data.get('failure', 0)
                            }
                        )
                    else:
                        error = data.get('results', [{}])[0].get('error', 'Unknown error')
                        return DeliveryResult(
                            success=False,
                            message=f"FCM send failed: {error}"
                        )
                else:
                    error_detail = response.text
                    return DeliveryResult(
                        success=False,
                        message=f"FCM send failed: {error_detail}"
                    )
                    
        except Exception as e:
            logger.error(f"FCM push send error: {e}")
            return DeliveryResult(
                success=False,
                message=f"FCM send failed: {str(e)}"
            )

class TemplateEngine:
    """Template rendering engine using Jinja2"""
    
    def __init__(self):
        self.env = jinja2.Environment(
            loader=jinja2.DictLoader({}),
            autoescape=jinja2.select_autoescape(['html', 'xml'])
        )
    
    def render_template(
        self,
        template_content: str,
        template_data: Dict[str, Any]
    ) -> str:
        """Render template with data"""
        try:
            template = self.env.from_string(template_content)
            return template.render(**template_data)
        except Exception as e:
            logger.error(f"Template rendering error: {e}")
            return template_content  # Return original if rendering fails
    
    def validate_template(
        self,
        template_content: str,
        variables: List[str]
    ) -> Dict[str, Any]:
        """Validate template syntax and variables"""
        try:
            template = self.env.from_string(template_content)
            
            # Extract variables from template
            ast = self.env.parse(template_content)
            template_vars = set()
            
            for node in ast.find_all(jinja2.nodes.Name):
                template_vars.add(node.name)
            
            # Check if all declared variables are used
            missing_vars = set(variables) - template_vars
            unused_vars = template_vars - set(variables) - {'range', 'loop'}  # Exclude Jinja2 built-ins
            
            return {
                'valid': True,
                'template_variables': list(template_vars),
                'missing_variables': list(missing_vars),
                'unused_variables': list(unused_vars)
            }
            
        except Exception as e:
            return {
                'valid': False,
                'error': str(e),
                'template_variables': [],
                'missing_variables': variables,
                'unused_variables': []
            }

class NotificationService:
    """Main notification service class"""
    
    def __init__(
        self,
        repository: NotificationRepository,
        email_api_key: str,
        sms_api_key: str,
        sms_account_sid: str,
        push_api_key: str,
        smtp_host: str,
        smtp_port: int,
        smtp_username: str,
        smtp_password: str
    ):
        self.repository = repository
        
        # Initialize providers
        self.email_provider = EmailProvider(
            smtp_host=smtp_host,
            smtp_port=smtp_port,
            smtp_username=smtp_username,
            smtp_password=smtp_password,
            sendgrid_api_key=email_api_key if email_api_key else None
        )
        
        self.sms_provider = SMSProvider(
            account_sid=sms_account_sid,
            auth_token=sms_api_key
        )
        
        self.push_provider = PushProvider(server_key=push_api_key)
        
        # Initialize template engine
        self.template_engine = TemplateEngine()
    
    # Core notification sending
    
    async def send_notification(
        self,
        request: NotificationRequest
    ) -> DeliveryResult:
        """Send a notification"""
        
        try:
            # Save notification to database
            notification_data = request.dict()
            notification_data['status'] = 'pending'
            
            notification_id = await self.repository.save_notification(notification_data)
            
            if not notification_id:
                return DeliveryResult(
                    success=False,
                    message="Failed to save notification"
                )
            
            # Process template if provided
            content = request.content
            subject = request.subject
            
            if request.template_id:
                template = await self.repository.get_template(request.template_id)
                if template:
                    content = self.template_engine.render_template(
                        template['content'],
                        request.template_data
                    )
                    if template['subject']:
                        subject = self.template_engine.render_template(
                            template['subject'],
                            request.template_data
                        )
            
            # Update status to queued
            await self.repository.update_notification_status(notification_id, 'queued')
            
            # Send based on type
            delivery_result = None
            
            if request.type == 'email':
                delivery_result = await self.email_provider.send_email(
                    to_email=request.recipient,
                    subject=subject or "VoyageCraft Notification",
                    content=content,
                    is_html=True
                )
            
            elif request.type == 'sms':
                delivery_result = await self.sms_provider.send_sms(
                    to_number=request.recipient,
                    message=content
                )
            
            elif request.type == 'push':
                delivery_result = await self.push_provider.send_push(
                    device_token=request.recipient,
                    title=subject or "VoyageCraft",
                    body=content,
                    data=request.template_data,
                    priority=request.priority
                )
            
            # Update notification status based on delivery result
            if delivery_result and delivery_result.success:
                await self.repository.update_notification_status(
                    notification_id=notification_id,
                    status='sent',
                    external_id=delivery_result.external_id,
                    delivery_details=delivery_result.delivery_details
                )
                
                delivery_result.notification_id = notification_id
                return delivery_result
            else:
                error_message = delivery_result.message if delivery_result else "Unknown delivery error"
                await self.repository.update_notification_status(
                    notification_id=notification_id,
                    status='failed',
                    error_message=error_message
                )
                
                return DeliveryResult(
                    success=False,
                    notification_id=notification_id,
                    message=error_message
                )
                
        except Exception as e:
            logger.error(f"Notification send error: {e}")
            return DeliveryResult(
                success=False,
                message=str(e)
            )
    
    async def send_bulk_notifications(
        self,
        request: BulkNotificationRequest,
        user_id: str
    ) -> Dict[str, Any]:
        """Send bulk notifications"""
        
        results = {
            'total_recipients': len(request.recipients),
            'successful_sends': 0,
            'failed_sends': 0,
            'notification_ids': [],
            'errors': []
        }
        
        # Process each recipient
        for recipient in request.recipients:
            # Get personalized data for this recipient
            personalized_data = request.personalized_data.get(recipient, {})
            combined_data = {**request.template_data, **personalized_data}
            
            # Create individual notification request
            individual_request = NotificationRequest(
                user_id=user_id,
                type=request.type,
                channel=request.type,  # Map type to channel
                recipient=recipient,
                subject=request.subject,
                content=request.content,
                template_id=request.template_id,
                template_data=combined_data,
                priority=request.priority
            )
            
            # Send notification
            delivery_result = await self.send_notification(individual_request)
            
            if delivery_result.success:
                results['successful_sends'] += 1
                if delivery_result.notification_id:
                    results['notification_ids'].append(delivery_result.notification_id)
            else:
                results['failed_sends'] += 1
                results['errors'].append({
                    'recipient': recipient,
                    'error': delivery_result.message
                })
        
        return results
    
    async def schedule_notification(
        self,
        request: NotificationRequest
    ) -> Optional[str]:
        """Schedule a notification for future delivery"""
        
        notification_data = request.dict()
        notification_data['status'] = 'scheduled'
        
        return await self.repository.save_notification(notification_data)
    
    async def cancel_scheduled_notification(
        self,
        notification_id: str,
        user_id: str
    ) -> bool:
        """Cancel a scheduled notification"""
        
        # Check if notification exists and is scheduled
        notification = await self.repository.get_notification_details(notification_id, user_id)
        
        if notification and notification['status'] == 'scheduled':
            return await self.repository.update_notification_status(
                notification_id, 'cancelled'
            )
        
        return False
    
    # Template management
    
    async def create_template(
        self,
        name: str,
        type: str,
        subject: Optional[str],
        content: str,
        variables: List[str],
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[str]:
        """Create notification template"""
        
        # Validate template
        validation = self.template_engine.validate_template(content, variables)
        if not validation['valid']:
            logger.error(f"Template validation failed: {validation['error']}")
            return None
        
        template_data = {
            'name': name,
            'type': type,
            'subject': subject,
            'content': content,
            'variables': variables,
            'metadata': metadata or {}
        }
        
        return await self.repository.save_template(template_data)
    
    async def get_template(self, template_id: str) -> Optional[Dict[str, Any]]:
        """Get template by ID"""
        return await self.repository.get_template(template_id)
    
    async def get_templates(self, type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get templates with optional type filter"""
        return await self.repository.get_templates(type)
    
    async def update_template(
        self,
        template_id: str,
        name: Optional[str] = None,
        subject: Optional[str] = None,
        content: Optional[str] = None,
        variables: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Update template"""
        
        update_data = {}
        
        if name:
            update_data['name'] = name
        if subject:
            update_data['subject'] = subject
        if content:
            update_data['content'] = content
            # Validate if content is being updated
            if variables is not None:
                validation = self.template_engine.validate_template(content, variables)
                if not validation['valid']:
                    logger.error(f"Template validation failed: {validation['error']}")
                    return False
        if variables is not None:
            update_data['variables'] = variables
        if metadata is not None:
            update_data['metadata'] = metadata
        
        return await self.repository.update_template(template_id, update_data)
    
    async def delete_template(self, template_id: str) -> bool:
        """Delete template"""
        return await self.repository.delete_template(template_id)
    
    # User preferences
    
    async def get_user_preferences(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user notification preferences"""
        return await self.repository.get_user_preferences(user_id)
    
    async def update_user_preferences(
        self,
        user_id: str,
        preferences: Dict[str, Any]
    ) -> bool:
        """Update user notification preferences"""
        return await self.repository.save_user_preferences(user_id, preferences)
    
    # Notification history and tracking
    
    async def get_notification_history(
        self,
        user_id: str,
        type: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get user's notification history"""
        return await self.repository.get_user_notifications(user_id, type, status, limit)
    
    async def get_notification_details(
        self,
        notification_id: str,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get specific notification details"""
        return await self.repository.get_notification_details(notification_id, user_id)
    
    async def get_delivery_status(
        self,
        notification_id: str,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get delivery status of a notification"""
        
        notification = await self.repository.get_notification_details(notification_id, user_id)
        
        if notification:
            return {
                'notification_id': notification_id,
                'status': notification['status'],
                'created_at': notification['created_at'],
                'sent_at': notification['sent_at'],
                'delivered_at': notification['delivered_at'],
                'opened_at': notification['opened_at'],
                'failed_at': notification['failed_at'],
                'external_id': notification['external_id'],
                'error_message': notification['error_message'],
                'delivery_details': notification['delivery_details']
            }
        
        return None
    
    # Analytics
    
    async def get_notification_analytics(
        self,
        user_id: str,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get notification analytics for user"""
        return await self.repository.get_notification_analytics(user_id, days)
    
    async def get_delivery_rate_analytics(
        self,
        user_id: str,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get delivery rate analytics"""
        
        analytics = await self.repository.get_notification_analytics(user_id, days)
        
        delivery_rates = {
            'overall_rate': analytics['delivery_rate'],
            'email_rate': 0.0,
            'sms_rate': 0.0,
            'push_rate': 0.0,
            'failure_reasons': {}
        }
        
        # Calculate rates by channel
        for channel, stats in analytics['stats_by_channel'].items():
            if stats['sent'] > 0:
                rate = (stats['delivered'] / stats['sent']) * 100
                delivery_rates[f'{channel}_rate'] = rate
        
        return delivery_rates
    
    # Webhook processing
    
    async def process_delivery_webhook(
        self,
        provider: str,
        webhook_data: Dict[str, Any]
    ) -> bool:
        """Process delivery status webhook"""
        
        try:
            if provider == 'email':
                # Process SendGrid webhook
                external_id = webhook_data.get('sg_message_id')
                event_type = webhook_data.get('event')
                
                # Map SendGrid events to our statuses
                status_map = {
                    'delivered': 'delivered',
                    'bounce': 'failed',
                    'blocked': 'failed',
                    'dropped': 'failed',
                    'open': 'delivered',  # Keep as delivered but update opened_at
                    'click': 'delivered'
                }
                
                status = status_map.get(event_type, 'sent')
                
                # Find notification by external_id
                # Note: You'd need to add a method to find by external_id
                # For now, we'll log the webhook
                logger.info(f"Email webhook processed: {event_type} for {external_id}")
                
            elif provider == 'sms':
                # Process Twilio webhook
                message_sid = webhook_data.get('MessageSid')
                message_status = webhook_data.get('MessageStatus')
                
                # Map Twilio statuses
                status_map = {
                    'delivered': 'delivered',
                    'failed': 'failed',
                    'undelivered': 'failed'
                }
                
                status = status_map.get(message_status, 'sent')
                
                logger.info(f"SMS webhook processed: {message_status} for {message_sid}")
            
            return True
            
        except Exception as e:
            logger.error(f"Webhook processing error: {e}")
            return False
    
    # Service integration helpers
    
    async def send_booking_confirmation(
        self,
        user_id: str,
        booking_data: Dict[str, Any]
    ) -> bool:
        """Send booking confirmation notification"""
        
        # Get user preferences to determine delivery channels
        preferences = await self.get_user_preferences(user_id)
        
        # Create notification content
        subject = f"Booking Confirmation - {booking_data.get('booking_reference')}"
        content = f"""
        Your booking has been confirmed!
        
        Booking Reference: {booking_data.get('booking_reference')}
        Destination: {booking_data.get('destination')}
        Amount: {booking_data.get('amount')} {booking_data.get('currency')}
        
        Thank you for choosing VoyageCraft!
        """
        
        # Send via preferred channels
        channels = ['email']  # Default to email
        if preferences:
            channels = preferences.get('delivery_preferences', {}).get('booking_confirmation', ['email'])
        
        for channel in channels:
            if channel == 'email':
                recipient = booking_data.get('customer_email')
            elif channel == 'sms':
                recipient = booking_data.get('customer_phone')
            elif channel == 'push':
                # Get user's device tokens
                devices = await self.repository.get_user_devices(user_id)
                for device in devices:
                    recipient = device['device_token']
                    await self.send_notification(NotificationRequest(
                        user_id=user_id,
                        type='push',
                        channel='push',
                        recipient=recipient,
                        subject=subject,
                        content=content,
                        metadata={'booking_id': booking_data.get('booking_id')}
                    ))
                continue
            
            if recipient:
                await self.send_notification(NotificationRequest(
                    user_id=user_id,
                    type=channel,
                    channel=channel,
                    recipient=recipient,
                    subject=subject,
                    content=content,
                    metadata={'booking_id': booking_data.get('booking_id')}
                ))
        
        return True
    
    async def send_trip_reminder(
        self,
        user_id: str,
        trip_data: Dict[str, Any]
    ) -> bool:
        """Send trip reminder notification"""
        
        days_until = trip_data.get('days_until_trip', 0)
        subject = f"Trip Reminder - {trip_data.get('trip_name')} in {days_until} days"
        content = f"""
        Your trip is coming up soon!
        
        Trip: {trip_data.get('trip_name')}
        Destination: {trip_data.get('destination')}
        Start Date: {trip_data.get('start_date')}
        Days Until Trip: {days_until}
        
        Have a great trip!
        """
        
        # Send via email and push
        email = trip_data.get('customer_email')
        if email:
            await self.send_notification(NotificationRequest(
                user_id=user_id,
                type='email',
                channel='email',
                recipient=email,
                subject=subject,
                content=content,
                metadata={'trip_id': trip_data.get('trip_id')}
            ))
        
        return True
    
    async def send_payment_receipt(
        self,
        user_id: str,
        payment_data: Dict[str, Any]
    ) -> bool:
        """Send payment receipt notification"""
        
        subject = f"Payment Receipt - {payment_data.get('transaction_id')}"
        content = f"""
        Payment Receipt
        
        Transaction ID: {payment_data.get('transaction_id')}
        Amount: {payment_data.get('amount')} {payment_data.get('currency')}
        Payment Method: {payment_data.get('payment_method')}
        Booking Reference: {payment_data.get('booking_reference')}
        Date: {payment_data.get('payment_date')}
        
        Thank you for your payment!
        """
        
        email = payment_data.get('customer_email')
        if email:
            await self.send_notification(NotificationRequest(
                user_id=user_id,
                type='email',
                channel='email',
                recipient=email,
                subject=subject,
                content=content,
                metadata={'payment_id': payment_data.get('payment_id')}
            ))
        
        return True
    
    # Health check
    
    async def health_check(self) -> Dict[str, Any]:
        """Check service health"""
        repository_health = await self.repository.health_check()
        
        return {
            'service': 'notification-service',
            'status': 'healthy' if repository_health['status'] == 'healthy' else 'unhealthy',
            'repository': repository_health,
            'providers': {
                'email': 'configured',
                'sms': 'configured',
                'push': 'configured'
            },
            'timestamp': datetime.utcnow().isoformat()
        }