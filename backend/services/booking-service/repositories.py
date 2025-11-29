"""
Repository layer for Booking Service
Handles data persistence for bookings, payments, and trips
"""

import asyncio
import asyncpg
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta, date
from decimal import Decimal
import uuid

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BookingRepository:
    """Repository for booking-related data operations"""
    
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
            logger.info("Connected to booking database")
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    async def disconnect(self):
        """Close database connection pool"""
        if self.pool:
            await self.pool.close()
            logger.info("Disconnected from booking database")
    
    # Flight booking operations
    
    async def save_flight_booking(
        self,
        user_id: str,
        booking_data: Dict[str, Any]
    ) -> Optional[str]:
        """Save flight booking"""
        query = """
            INSERT INTO bookings.flight_bookings 
            (user_id, booking_reference, flight_data, passengers, status, 
             total_amount, currency, booking_date, travel_date)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
            RETURNING booking_id
        """
        
        try:
            booking_reference = self._generate_booking_reference("FL")
            
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(
                    query,
                    user_id,
                    booking_reference,
                    json.dumps(booking_data.get('flight_details', {})),
                    json.dumps(booking_data.get('passengers', [])),
                    'pending',
                    booking_data.get('total_amount', 0),
                    booking_data.get('currency', 'USD'),
                    datetime.utcnow(),
                    booking_data.get('departure_date')
                )
                return str(row['booking_id'])
                
        except Exception as e:
            logger.error(f"Failed to save flight booking: {e}")
            return None
    
    async def save_hotel_booking(
        self,
        user_id: str,
        booking_data: Dict[str, Any]
    ) -> Optional[str]:
        """Save hotel booking"""
        query = """
            INSERT INTO bookings.hotel_bookings 
            (user_id, booking_reference, hotel_data, guest_info, status, 
             total_amount, currency, booking_date, check_in_date, check_out_date)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
            RETURNING booking_id
        """
        
        try:
            booking_reference = self._generate_booking_reference("HT")
            
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(
                    query,
                    user_id,
                    booking_reference,
                    json.dumps(booking_data.get('hotel_details', {})),
                    json.dumps(booking_data.get('guest_info', {})),
                    'pending',
                    booking_data.get('total_amount', 0),
                    booking_data.get('currency', 'USD'),
                    datetime.utcnow(),
                    booking_data.get('check_in_date'),
                    booking_data.get('check_out_date')
                )
                return str(row['booking_id'])
                
        except Exception as e:
            logger.error(f"Failed to save hotel booking: {e}")
            return None
    
    async def save_activity_booking(
        self,
        user_id: str,
        booking_data: Dict[str, Any]
    ) -> Optional[str]:
        """Save activity booking"""
        query = """
            INSERT INTO bookings.activity_bookings 
            (user_id, booking_reference, activity_data, participant_info, status, 
             total_amount, currency, booking_date, activity_date)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
            RETURNING booking_id
        """
        
        try:
            booking_reference = self._generate_booking_reference("AC")
            
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(
                    query,
                    user_id,
                    booking_reference,
                    json.dumps(booking_data.get('activity_details', {})),
                    json.dumps(booking_data.get('participant_info', {})),
                    'pending',
                    booking_data.get('total_amount', 0),
                    booking_data.get('currency', 'USD'),
                    datetime.utcnow(),
                    booking_data.get('activity_date')
                )
                return str(row['booking_id'])
                
        except Exception as e:
            logger.error(f"Failed to save activity booking: {e}")
            return None
    
    def _generate_booking_reference(self, prefix: str) -> str:
        """Generate unique booking reference"""
        import random
        import string
        timestamp = datetime.utcnow().strftime("%Y%m%d")
        random_chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        return f"{prefix}{timestamp}{random_chars}"
    
    # Booking retrieval operations
    
    async def get_booking_by_id(
        self,
        booking_id: str,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get booking details by ID"""
        
        # Try all booking types
        booking_types = [
            ("flight_bookings", "flight_data", "passengers"),
            ("hotel_bookings", "hotel_data", "guest_info"),
            ("activity_bookings", "activity_data", "participant_info")
        ]
        
        for table, data_field, info_field in booking_types:
            query = f"""
                SELECT booking_id, user_id, booking_reference, {data_field}, {info_field},
                       status, total_amount, currency, booking_date, created_at, updated_at
                FROM bookings.{table}
                WHERE booking_id = $1 AND user_id = $2
            """
            
            try:
                async with self.pool.acquire() as conn:
                    row = await conn.fetchrow(query, booking_id, user_id)
                    
                    if row:
                        booking_type = table.replace('_bookings', '')
                        return {
                            'booking_id': str(row['booking_id']),
                            'booking_type': booking_type,
                            'user_id': row['user_id'],
                            'booking_reference': row['booking_reference'],
                            'details': json.loads(row[data_field]) if row[data_field] else {},
                            'info': json.loads(row[info_field]) if row[info_field] else {},
                            'status': row['status'],
                            'total_amount': float(row['total_amount']),
                            'currency': row['currency'],
                            'booking_date': row['booking_date'],
                            'created_at': row['created_at'],
                            'updated_at': row['updated_at']
                        }
            except Exception as e:
                logger.error(f"Error querying {table}: {e}")
                continue
        
        return None
    
    async def get_user_bookings(
        self,
        user_id: str,
        status: Optional[str] = None,
        booking_type: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get user's bookings with filters"""
        
        bookings = []
        
        # Determine which tables to query
        if booking_type:
            tables = [f"{booking_type}_bookings"]
        else:
            tables = ["flight_bookings", "hotel_bookings", "activity_bookings"]
        
        for table in tables:
            base_query = f"""
                SELECT booking_id, booking_reference, status, total_amount, currency,
                       booking_date, created_at
                FROM bookings.{table}
                WHERE user_id = $1
            """
            
            params = [user_id]
            param_count = 1
            
            if status:
                param_count += 1
                base_query += f" AND status = ${param_count}"
                params.append(status)
            
            base_query += f" ORDER BY booking_date DESC LIMIT ${param_count + 1}"
            params.append(limit)
            
            try:
                async with self.pool.acquire() as conn:
                    rows = await conn.fetch(base_query, *params)
                    
                    for row in rows:
                        booking_type_name = table.replace('_bookings', '')
                        bookings.append({
                            'booking_id': str(row['booking_id']),
                            'booking_type': booking_type_name,
                            'booking_reference': row['booking_reference'],
                            'status': row['status'],
                            'total_amount': float(row['total_amount']),
                            'currency': row['currency'],
                            'booking_date': row['booking_date'],
                            'created_at': row['created_at']
                        })
            except Exception as e:
                logger.error(f"Error querying {table}: {e}")
                continue
        
        # Sort all bookings by date and apply limit
        bookings.sort(key=lambda x: x['booking_date'], reverse=True)
        return bookings[:limit]
    
    async def update_booking_status(
        self,
        booking_id: str,
        user_id: str,
        new_status: str
    ) -> bool:
        """Update booking status"""
        
        booking_types = ["flight_bookings", "hotel_bookings", "activity_bookings"]
        
        for table in booking_types:
            query = f"""
                UPDATE bookings.{table} 
                SET status = $1, updated_at = $2
                WHERE booking_id = $3 AND user_id = $4
            """
            
            try:
                async with self.pool.acquire() as conn:
                    result = await conn.execute(query, new_status, datetime.utcnow(), booking_id, user_id)
                    
                    if result.split()[-1] != '0':  # Check if rows were affected
                        return True
            except Exception as e:
                logger.error(f"Error updating {table}: {e}")
                continue
        
        return False
    
    # Payment operations
    
    async def save_payment(
        self,
        user_id: str,
        booking_id: str,
        payment_data: Dict[str, Any]
    ) -> Optional[str]:
        """Save payment record"""
        query = """
            INSERT INTO bookings.payments 
            (user_id, booking_id, amount, currency, payment_method, 
             transaction_id, status, payment_date)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            RETURNING payment_id
        """
        
        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(
                    query,
                    user_id,
                    booking_id,
                    payment_data.get('amount', 0),
                    payment_data.get('currency', 'USD'),
                    json.dumps(payment_data.get('payment_method', {})),
                    payment_data.get('transaction_id'),
                    payment_data.get('status', 'pending'),
                    datetime.utcnow()
                )
                return str(row['payment_id'])
                
        except Exception as e:
            logger.error(f"Failed to save payment: {e}")
            return None
    
    async def get_payment_details(
        self,
        payment_id: str,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get payment details"""
        query = """
            SELECT * FROM bookings.payments 
            WHERE payment_id = $1 AND user_id = $2
        """
        
        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(query, payment_id, user_id)
                
                if row:
                    return {
                        'payment_id': str(row['payment_id']),
                        'booking_id': str(row['booking_id']),
                        'user_id': row['user_id'],
                        'amount': float(row['amount']),
                        'currency': row['currency'],
                        'payment_method': json.loads(row['payment_method']) if row['payment_method'] else {},
                        'transaction_id': row['transaction_id'],
                        'status': row['status'],
                        'payment_date': row['payment_date'],
                        'created_at': row['created_at']
                    }
        except Exception as e:
            logger.error(f"Failed to get payment details: {e}")
        
        return None
    
    # Trip operations
    
    async def create_trip(
        self,
        user_id: str,
        trip_data: Dict[str, Any]
    ) -> Optional[str]:
        """Create a new trip"""
        query = """
            INSERT INTO bookings.trips 
            (user_id, trip_name, description, destination, start_date, end_date, 
             status, total_amount, currency, metadata)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
            RETURNING trip_id
        """
        
        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(
                    query,
                    user_id,
                    trip_data.get('trip_name'),
                    trip_data.get('description'),
                    trip_data.get('destination'),
                    trip_data.get('start_date'),
                    trip_data.get('end_date'),
                    'planning',
                    trip_data.get('total_amount', 0),
                    trip_data.get('currency', 'USD'),
                    json.dumps(trip_data.get('metadata', {}))
                )
                return str(row['trip_id'])
                
        except Exception as e:
            logger.error(f"Failed to create trip: {e}")
            return None
    
    async def get_user_trips(
        self,
        user_id: str,
        status: Optional[str] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Get user's trips"""
        base_query = """
            SELECT trip_id, trip_name, description, destination, start_date, end_date,
                   status, total_amount, currency, created_at, updated_at
            FROM bookings.trips
            WHERE user_id = $1
        """
        
        params = [user_id]
        if status:
            base_query += " AND status = $2"
            params.append(status)
            limit_param = "$3"
        else:
            limit_param = "$2"
        
        base_query += f" ORDER BY created_at DESC LIMIT {limit_param}"
        params.append(limit)
        
        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch(base_query, *params)
                
                trips = []
                for row in rows:
                    trips.append({
                        'trip_id': str(row['trip_id']),
                        'trip_name': row['trip_name'],
                        'description': row['description'],
                        'destination': row['destination'],
                        'start_date': row['start_date'],
                        'end_date': row['end_date'],
                        'status': row['status'],
                        'total_amount': float(row['total_amount']),
                        'currency': row['currency'],
                        'created_at': row['created_at'],
                        'updated_at': row['updated_at']
                    })
                
                return trips
                
        except Exception as e:
            logger.error(f"Failed to get user trips: {e}")
            return []
    
    async def get_trip_details(
        self,
        trip_id: str,
        user_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get detailed trip information"""
        trip_query = """
            SELECT * FROM bookings.trips 
            WHERE trip_id = $1 AND user_id = $2
        """
        
        try:
            async with self.pool.acquire() as conn:
                trip_row = await conn.fetchrow(trip_query, trip_id, user_id)
                
                if not trip_row:
                    return None
                
                # Get associated bookings
                bookings = []
                booking_tables = [
                    ("flight_bookings", "flight"),
                    ("hotel_bookings", "hotel"),
                    ("activity_bookings", "activity")
                ]
                
                for table, booking_type in booking_tables:
                    booking_query = f"""
                        SELECT booking_id, booking_reference, status, total_amount, 
                               currency, booking_date
                        FROM bookings.{table}
                        WHERE trip_id = $1
                    """
                    
                    booking_rows = await conn.fetch(booking_query, trip_id)
                    for booking_row in booking_rows:
                        bookings.append({
                            'booking_id': str(booking_row['booking_id']),
                            'booking_type': booking_type,
                            'booking_reference': booking_row['booking_reference'],
                            'status': booking_row['status'],
                            'total_amount': float(booking_row['total_amount']),
                            'currency': booking_row['currency'],
                            'booking_date': booking_row['booking_date']
                        })
                
                return {
                    'trip_id': str(trip_row['trip_id']),
                    'trip_name': trip_row['trip_name'],
                    'description': trip_row['description'],
                    'destination': trip_row['destination'],
                    'start_date': trip_row['start_date'],
                    'end_date': trip_row['end_date'],
                    'status': trip_row['status'],
                    'total_amount': float(trip_row['total_amount']),
                    'currency': trip_row['currency'],
                    'bookings': bookings,
                    'metadata': json.loads(trip_row['metadata']) if trip_row['metadata'] else {},
                    'created_at': trip_row['created_at'],
                    'updated_at': trip_row['updated_at']
                }
                
        except Exception as e:
            logger.error(f"Failed to get trip details: {e}")
            return None
    
    # Analytics operations
    
    async def get_booking_analytics(
        self,
        user_id: str,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get booking analytics for user"""
        since_date = datetime.utcnow() - timedelta(days=days)
        
        analytics = {
            'period_days': days,
            'total_bookings': 0,
            'total_amount': 0.0,
            'booking_by_type': {},
            'booking_by_status': {},
            'average_booking_value': 0.0
        }
        
        booking_tables = ["flight_bookings", "hotel_bookings", "activity_bookings"]
        
        try:
            async with self.pool.acquire() as conn:
                for table in booking_tables:
                    booking_type = table.replace('_bookings', '')
                    
                    query = f"""
                        SELECT COUNT(*) as count, 
                               SUM(total_amount) as total,
                               status,
                               AVG(total_amount) as avg_amount
                        FROM bookings.{table}
                        WHERE user_id = $1 AND booking_date >= $2
                        GROUP BY status
                    """
                    
                    rows = await conn.fetch(query, user_id, since_date)
                    
                    type_total = 0
                    type_count = 0
                    
                    for row in rows:
                        count = row['count']
                        total = float(row['total'] or 0)
                        status = row['status']
                        
                        type_total += total
                        type_count += count
                        
                        analytics['booking_by_status'][status] = analytics['booking_by_status'].get(status, 0) + count
                    
                    if type_count > 0:
                        analytics['booking_by_type'][booking_type] = {
                            'count': type_count,
                            'total_amount': type_total,
                            'average_amount': type_total / type_count
                        }
                        
                        analytics['total_bookings'] += type_count
                        analytics['total_amount'] += type_total
                
                if analytics['total_bookings'] > 0:
                    analytics['average_booking_value'] = analytics['total_amount'] / analytics['total_bookings']
                
                return analytics
                
        except Exception as e:
            logger.error(f"Failed to get booking analytics: {e}")
            return analytics
    
    # Health check
    
    async def health_check(self) -> Dict[str, Any]:
        """Check repository health"""
        try:
            async with self.pool.acquire() as conn:
                # Test connection with simple query
                await conn.fetchval("SELECT 1")
                
                # Get basic statistics
                stats = {}
                tables = ["flight_bookings", "hotel_bookings", "activity_bookings", "trips", "payments"]
                
                for table in tables:
                    count_query = f"SELECT COUNT(*) FROM bookings.{table}"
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