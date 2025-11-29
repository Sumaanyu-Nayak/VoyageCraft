"""
Repository layer for Notification Service
Handles data persistence for notifications, templates, preferences, and delivery tracking
"""

import asyncio
import asyncpg
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import uuid

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NotificationRepository:
    """Repository for notification-related data operations"""
    
    def __init__(self, db_url: str):
        self.db_url = db_url
        self.pool: Optional[asyncpg.Pool] = None
    
    async def connect(self):
        """Establish database connection pool"""
        try:
            self.pool = await asyncpg.create_pool(
                self.db_url,
                min_size=1,
                max_size=10,
                command_timeout=60
            )
            logger.info("Connected to notification database")
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    async def disconnect(self):
        """Close database connection pool"""
        if self.pool:
            await self.pool.close()
            logger.info("Disconnected from notification database")
    
    # Notification operations
    
    async def save_notification(
        self,
        notification_data: Dict[str, Any]
    ) -> Optional[str]:
        """Save notification record"""
        query = """
            INSERT INTO notifications.notifications 
            (user_id, type, channel, recipient, subject, content, template_id, 
             template_data, priority, status, scheduled_at, metadata)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12)
            RETURNING notification_id
        """
        
        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(
                    query,
                    notification_data.get('user_id'),
                    notification_data.get('type'),
                    notification_data.get('channel'),
                    notification_data.get('recipient'),
                    notification_data.get('subject'),
                    notification_data.get('content'),
                    notification_data.get('template_id'),
                    json.dumps(notification_data.get('template_data', {})),
                    notification_data.get('priority', 'normal'),
                    notification_data.get('status', 'pending'),
                    notification_data.get('scheduled_at'),
                    json.dumps(notification_data.get('metadata', {}))
                )
                return str(row['notification_id'])
                
        except Exception as e:
            logger.error(f"Failed to save notification: {e}")
            return None
    
    async def update_notification_status(
        self,
        notification_id: str,
        status: str,
        external_id: Optional[str] = None,
        error_message: Optional[str] = None,
        delivery_details: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Update notification status and delivery details"""
        
        status_field_map = {
            'sent': 'sent_at',
            'delivered': 'delivered_at',
            'opened': 'opened_at',
            'failed': 'failed_at'
        }
        
        # Build dynamic query based on status
        fields = ["status = $2"]
        params = [notification_id, status]
        param_count = 2
        
        if status in status_field_map:
            param_count += 1
            fields.append(f"{status_field_map[status]} = ${param_count}")
            params.append(datetime.utcnow())
        
        if external_id:
            param_count += 1
            fields.append(f"external_id = ${param_count}")
            params.append(external_id)
        
        if error_message:
            param_count += 1
            fields.append(f"error_message = ${param_count}")
            params.append(error_message)
        
        if delivery_details:
            param_count += 1
            fields.append(f"delivery_details = ${param_count}")
            params.append(json.dumps(delivery_details))
        
        param_count += 1
        fields.append(f"updated_at = ${param_count}")
        params.append(datetime.utcnow())
        
        query = f"""
            UPDATE notifications.notifications 
            SET {', '.join(fields)}
            WHERE notification_id = $1
        """
        
        try:
            async with self.pool.acquire() as conn:
                result = await conn.execute(query, *params)
                return result.split()[-1] != '0'  # Check if rows were affected
                
        except Exception as e:
            logger.error(f"Failed to update notification status: {e}")
            return False
    
    async def get_notification_details(
        self,
        notification_id: str,
        user_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Get notification details"""
        query = """
            SELECT * FROM notifications.notifications 
            WHERE notification_id = $1
        """
        
        params = [notification_id]
        if user_id:
            query += " AND user_id = $2"
            params.append(user_id)
        
        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(query, *params)
                
                if row:
                    return {
                        'notification_id': str(row['notification_id']),
                        'user_id': row['user_id'],
                        'type': row['type'],
                        'channel': row['channel'],
                        'recipient': row['recipient'],
                        'subject': row['subject'],
                        'content': row['content'],
                        'template_id': row['template_id'],
                        'template_data': json.loads(row['template_data']) if row['template_data'] else {},
                        'priority': row['priority'],
                        'status': row['status'],
                        'scheduled_at': row['scheduled_at'],
                        'created_at': row['created_at'],
                        'sent_at': row['sent_at'],
                        'delivered_at': row['delivered_at'],
                        'opened_at': row['opened_at'],
                        'failed_at': row['failed_at'],
                        'external_id': row['external_id'],
                        'error_message': row['error_message'],
                        'delivery_details': json.loads(row['delivery_details']) if row['delivery_details'] else {},
                        'metadata': json.loads(row['metadata']) if row['metadata'] else {},
                        'updated_at': row['updated_at']
                    }
        except Exception as e:
            logger.error(f"Failed to get notification details: {e}")
        
        return None
    
    async def get_user_notifications(
        self,
        user_id: str,
        type: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get user's notifications with filters"""
        base_query = """
            SELECT notification_id, type, channel, recipient, subject, 
                   status, priority, created_at, sent_at, delivered_at
            FROM notifications.notifications
            WHERE user_id = $1
        """
        
        params = [user_id]
        param_count = 1
        
        if type:
            param_count += 1
            base_query += f" AND type = ${param_count}"
            params.append(type)
        
        if status:
            param_count += 1
            base_query += f" AND status = ${param_count}"
            params.append(status)
        
        param_count += 1
        base_query += f" ORDER BY created_at DESC LIMIT ${param_count}"
        params.append(limit)
        
        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch(base_query, *params)
                
                notifications = []
                for row in rows:
                    notifications.append({
                        'notification_id': str(row['notification_id']),
                        'type': row['type'],
                        'channel': row['channel'],
                        'recipient': row['recipient'],
                        'subject': row['subject'],
                        'status': row['status'],
                        'priority': row['priority'],
                        'created_at': row['created_at'],
                        'sent_at': row['sent_at'],
                        'delivered_at': row['delivered_at']
                    })
                
                return notifications
                
        except Exception as e:
            logger.error(f"Failed to get user notifications: {e}")
            return []
    
    async def get_scheduled_notifications(
        self,
        due_before: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """Get notifications scheduled for delivery"""
        if due_before is None:
            due_before = datetime.utcnow()
        
        query = """
            SELECT * FROM notifications.notifications 
            WHERE status = 'scheduled' 
            AND scheduled_at <= $1
            ORDER BY scheduled_at ASC
        """
        
        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch(query, due_before)
                
                notifications = []
                for row in rows:
                    notifications.append({
                        'notification_id': str(row['notification_id']),
                        'user_id': row['user_id'],
                        'type': row['type'],
                        'channel': row['channel'],
                        'recipient': row['recipient'],
                        'subject': row['subject'],
                        'content': row['content'],
                        'template_id': row['template_id'],
                        'template_data': json.loads(row['template_data']) if row['template_data'] else {},
                        'priority': row['priority'],
                        'scheduled_at': row['scheduled_at'],
                        'metadata': json.loads(row['metadata']) if row['metadata'] else {}
                    })
                
                return notifications
                
        except Exception as e:
            logger.error(f"Failed to get scheduled notifications: {e}")
            return []
    
    # Template operations
    
    async def save_template(
        self,
        template_data: Dict[str, Any]
    ) -> Optional[str]:
        """Save notification template"""
        query = """
            INSERT INTO notifications.templates 
            (name, type, subject, content, variables, description, is_active, metadata)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            RETURNING template_id
        """
        
        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(
                    query,
                    template_data.get('name'),
                    template_data.get('type'),
                    template_data.get('subject'),
                    template_data.get('content'),
                    json.dumps(template_data.get('variables', [])),
                    template_data.get('description'),
                    template_data.get('is_active', True),
                    json.dumps(template_data.get('metadata', {}))
                )
                return str(row['template_id'])
                
        except Exception as e:
            logger.error(f"Failed to save template: {e}")
            return None
    
    async def get_template(
        self,
        template_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get template by ID"""
        query = """
            SELECT * FROM notifications.templates 
            WHERE template_id = $1 AND is_active = true
        """
        
        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(query, template_id)
                
                if row:
                    return {
                        'template_id': str(row['template_id']),
                        'name': row['name'],
                        'type': row['type'],
                        'subject': row['subject'],
                        'content': row['content'],
                        'variables': json.loads(row['variables']) if row['variables'] else [],
                        'description': row['description'],
                        'is_active': row['is_active'],
                        'metadata': json.loads(row['metadata']) if row['metadata'] else {},
                        'created_at': row['created_at'],
                        'updated_at': row['updated_at']
                    }
        except Exception as e:
            logger.error(f"Failed to get template: {e}")
        
        return None
    
    async def get_templates(
        self,
        type: Optional[str] = None,
        is_active: bool = True
    ) -> List[Dict[str, Any]]:
        """Get templates with optional type filter"""
        base_query = """
            SELECT template_id, name, type, subject, description, 
                   is_active, created_at, updated_at
            FROM notifications.templates
            WHERE is_active = $1
        """
        
        params = [is_active]
        if type:
            base_query += " AND type = $2"
            params.append(type)
        
        base_query += " ORDER BY name ASC"
        
        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch(base_query, *params)
                
                templates = []
                for row in rows:
                    templates.append({
                        'template_id': str(row['template_id']),
                        'name': row['name'],
                        'type': row['type'],
                        'subject': row['subject'],
                        'description': row['description'],
                        'is_active': row['is_active'],
                        'created_at': row['created_at'],
                        'updated_at': row['updated_at']
                    })
                
                return templates
                
        except Exception as e:
            logger.error(f"Failed to get templates: {e}")
            return []
    
    async def update_template(
        self,
        template_id: str,
        update_data: Dict[str, Any]
    ) -> bool:
        """Update template"""
        
        # Build dynamic query
        fields = []
        params = []
        param_count = 0
        
        for field in ['name', 'subject', 'content', 'description']:
            if field in update_data:
                param_count += 1
                fields.append(f"{field} = ${param_count}")
                params.append(update_data[field])
        
        if 'variables' in update_data:
            param_count += 1
            fields.append(f"variables = ${param_count}")
            params.append(json.dumps(update_data['variables']))
        
        if 'metadata' in update_data:
            param_count += 1
            fields.append(f"metadata = ${param_count}")
            params.append(json.dumps(update_data['metadata']))
        
        if not fields:
            return False
        
        param_count += 1
        fields.append(f"updated_at = ${param_count}")
        params.append(datetime.utcnow())
        
        params.append(template_id)
        param_count += 1
        
        query = f"""
            UPDATE notifications.templates 
            SET {', '.join(fields)}
            WHERE template_id = ${param_count}
        """
        
        try:
            async with self.pool.acquire() as conn:
                result = await conn.execute(query, *params)
                return result.split()[-1] != '0'
                
        except Exception as e:
            logger.error(f"Failed to update template: {e}")
            return False
    
    async def delete_template(
        self,
        template_id: str
    ) -> bool:
        """Soft delete template"""
        query = """
            UPDATE notifications.templates 
            SET is_active = false, updated_at = $1
            WHERE template_id = $2
        """
        
        try:
            async with self.pool.acquire() as conn:
                result = await conn.execute(query, datetime.utcnow(), template_id)
                return result.split()[-1] != '0'
                
        except Exception as e:
            logger.error(f"Failed to delete template: {e}")
            return False
    
    # User preferences operations
    
    async def save_user_preferences(
        self,
        user_id: str,
        preferences: Dict[str, Any]
    ) -> bool:
        """Save or update user notification preferences"""
        query = """
            INSERT INTO notifications.user_preferences 
            (user_id, email_enabled, sms_enabled, push_enabled, quiet_hours_start, 
             quiet_hours_end, timezone, language, notification_types, delivery_preferences)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
            ON CONFLICT (user_id) DO UPDATE SET
                email_enabled = EXCLUDED.email_enabled,
                sms_enabled = EXCLUDED.sms_enabled,
                push_enabled = EXCLUDED.push_enabled,
                quiet_hours_start = EXCLUDED.quiet_hours_start,
                quiet_hours_end = EXCLUDED.quiet_hours_end,
                timezone = EXCLUDED.timezone,
                language = EXCLUDED.language,
                notification_types = EXCLUDED.notification_types,
                delivery_preferences = EXCLUDED.delivery_preferences,
                updated_at = $11
        """
        
        try:
            async with self.pool.acquire() as conn:
                await conn.execute(
                    query,
                    user_id,
                    preferences.get('email_enabled', True),
                    preferences.get('sms_enabled', True),
                    preferences.get('push_enabled', True),
                    preferences.get('quiet_hours_start'),
                    preferences.get('quiet_hours_end'),
                    preferences.get('timezone'),
                    preferences.get('language', 'en'),
                    json.dumps(preferences.get('notification_types', {})),
                    json.dumps(preferences.get('delivery_preferences', {})),
                    datetime.utcnow()
                )
                return True
                
        except Exception as e:
            logger.error(f"Failed to save user preferences: {e}")
            return False
    
    async def get_user_preferences(
        self,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get user notification preferences"""
        query = """
            SELECT * FROM notifications.user_preferences 
            WHERE user_id = $1
        """
        
        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(query, user_id)
                
                if row:
                    return {
                        'user_id': row['user_id'],
                        'email_enabled': row['email_enabled'],
                        'sms_enabled': row['sms_enabled'],
                        'push_enabled': row['push_enabled'],
                        'quiet_hours_start': row['quiet_hours_start'],
                        'quiet_hours_end': row['quiet_hours_end'],
                        'timezone': row['timezone'],
                        'language': row['language'],
                        'notification_types': json.loads(row['notification_types']) if row['notification_types'] else {},
                        'delivery_preferences': json.loads(row['delivery_preferences']) if row['delivery_preferences'] else {},
                        'created_at': row['created_at'],
                        'updated_at': row['updated_at']
                    }
        except Exception as e:
            logger.error(f"Failed to get user preferences: {e}")
        
        return None
    
    # Analytics operations
    
    async def get_notification_analytics(
        self,
        user_id: Optional[str] = None,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get notification analytics"""
        since_date = datetime.utcnow() - timedelta(days=days)
        
        base_conditions = "WHERE created_at >= $1"
        params = [since_date]
        
        if user_id:
            base_conditions += " AND user_id = $2"
            params.append(user_id)
        
        # Basic stats query
        stats_query = f"""
            SELECT 
                COUNT(*) as total_sent,
                COUNT(CASE WHEN status = 'delivered' THEN 1 END) as total_delivered,
                COUNT(CASE WHEN status = 'failed' THEN 1 END) as total_failed,
                COUNT(CASE WHEN opened_at IS NOT NULL THEN 1 END) as total_opened,
                type,
                channel
            FROM notifications.notifications
            {base_conditions}
            GROUP BY type, channel
        """
        
        # Daily stats query
        daily_query = f"""
            SELECT 
                DATE(created_at) as date,
                COUNT(*) as sent,
                COUNT(CASE WHEN status = 'delivered' THEN 1 END) as delivered,
                COUNT(CASE WHEN status = 'failed' THEN 1 END) as failed
            FROM notifications.notifications
            {base_conditions}
            GROUP BY DATE(created_at)
            ORDER BY date DESC
        """
        
        analytics = {
            'period_days': days,
            'total_sent': 0,
            'total_delivered': 0,
            'total_failed': 0,
            'total_opened': 0,
            'delivery_rate': 0.0,
            'open_rate': 0.0,
            'stats_by_type': {},
            'stats_by_channel': {},
            'daily_stats': []
        }
        
        try:
            async with self.pool.acquire() as conn:
                # Get basic stats
                stats_rows = await conn.fetch(stats_query, *params)
                
                for row in stats_rows:
                    analytics['total_sent'] += row['sent'] if row['sent'] else 0
                    analytics['total_delivered'] += row['delivered'] if row['delivered'] else 0
                    analytics['total_failed'] += row['failed'] if row['failed'] else 0
                    analytics['total_opened'] += row['opened'] if row['opened'] else 0
                    
                    # Stats by type
                    type_key = row['type']
                    if type_key not in analytics['stats_by_type']:
                        analytics['stats_by_type'][type_key] = {'sent': 0, 'delivered': 0, 'failed': 0}
                    
                    analytics['stats_by_type'][type_key]['sent'] += row['sent'] if row['sent'] else 0
                    analytics['stats_by_type'][type_key]['delivered'] += row['delivered'] if row['delivered'] else 0
                    analytics['stats_by_type'][type_key]['failed'] += row['failed'] if row['failed'] else 0
                    
                    # Stats by channel
                    channel_key = row['channel']
                    if channel_key not in analytics['stats_by_channel']:
                        analytics['stats_by_channel'][channel_key] = {'sent': 0, 'delivered': 0, 'failed': 0}
                    
                    analytics['stats_by_channel'][channel_key]['sent'] += row['sent'] if row['sent'] else 0
                    analytics['stats_by_channel'][channel_key]['delivered'] += row['delivered'] if row['delivered'] else 0
                    analytics['stats_by_channel'][channel_key]['failed'] += row['failed'] if row['failed'] else 0
                
                # Calculate rates
                if analytics['total_sent'] > 0:
                    analytics['delivery_rate'] = (analytics['total_delivered'] / analytics['total_sent']) * 100
                    analytics['open_rate'] = (analytics['total_opened'] / analytics['total_sent']) * 100
                
                # Get daily stats
                daily_rows = await conn.fetch(daily_query, *params)
                for row in daily_rows:
                    analytics['daily_stats'].append({
                        'date': row['date'].isoformat(),
                        'sent': row['sent'],
                        'delivered': row['delivered'],
                        'failed': row['failed'],
                        'delivery_rate': (row['delivered'] / row['sent'] * 100) if row['sent'] > 0 else 0
                    })
                
                return analytics
                
        except Exception as e:
            logger.error(f"Failed to get notification analytics: {e}")
            return analytics
    
    # Device management
    
    async def register_device(
        self,
        user_id: str,
        device_data: Dict[str, Any]
    ) -> bool:
        """Register device for push notifications"""
        query = """
            INSERT INTO notifications.devices 
            (user_id, device_token, device_type, app_version, os_version, is_active)
            VALUES ($1, $2, $3, $4, $5, $6)
            ON CONFLICT (device_token) DO UPDATE SET
                user_id = EXCLUDED.user_id,
                device_type = EXCLUDED.device_type,
                app_version = EXCLUDED.app_version,
                os_version = EXCLUDED.os_version,
                is_active = EXCLUDED.is_active,
                updated_at = $7
        """
        
        try:
            async with self.pool.acquire() as conn:
                await conn.execute(
                    query,
                    user_id,
                    device_data.get('device_token'),
                    device_data.get('device_type'),
                    device_data.get('app_version'),
                    device_data.get('os_version'),
                    device_data.get('is_active', True),
                    datetime.utcnow()
                )
                return True
                
        except Exception as e:
            logger.error(f"Failed to register device: {e}")
            return False
    
    async def get_user_devices(
        self,
        user_id: str,
        is_active: bool = True
    ) -> List[Dict[str, Any]]:
        """Get user's registered devices"""
        query = """
            SELECT * FROM notifications.devices 
            WHERE user_id = $1 AND is_active = $2
            ORDER BY updated_at DESC
        """
        
        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch(query, user_id, is_active)
                
                devices = []
                for row in rows:
                    devices.append({
                        'device_id': str(row['device_id']),
                        'user_id': row['user_id'],
                        'device_token': row['device_token'],
                        'device_type': row['device_type'],
                        'app_version': row['app_version'],
                        'os_version': row['os_version'],
                        'is_active': row['is_active'],
                        'created_at': row['created_at'],
                        'updated_at': row['updated_at']
                    })
                
                return devices
                
        except Exception as e:
            logger.error(f"Failed to get user devices: {e}")
            return []
    
    # Health check
    
    async def health_check(self) -> Dict[str, Any]:
        """Check repository health"""
        try:
            async with self.pool.acquire() as conn:
                # Test connection with simple query
                await conn.fetchval("SELECT 1")
                
                # Get basic statistics
                stats = {}
                tables = ["notifications", "templates", "user_preferences", "devices"]
                
                for table in tables:
                    count_query = f"SELECT COUNT(*) FROM notifications.{table}"
                    count = await conn.fetchval(count_query)
                    stats[f"total_{table}"] = count
                
                return {
                    'status': 'healthy',
                    'database_connected': True,
                    'statistics': stats,
                    'timestamp': datetime.utcnow().isoformat()
                }
                
        except Exception as e:
            return {
                'status': 'unhealthy',
                'database_connected': False,
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }