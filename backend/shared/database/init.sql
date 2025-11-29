-- VoyageCraft Database Initialization
-- This script creates the database schemas for all microservices

-- Create schemas for each microservice
CREATE SCHEMA IF NOT EXISTS users;
CREATE SCHEMA IF NOT EXISTS destinations;
CREATE SCHEMA IF NOT EXISTS bookings;
CREATE SCHEMA IF NOT EXISTS recommendations;
CREATE SCHEMA IF NOT EXISTS notifications;

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "postgis";  -- For geospatial data

-- Users Schema
CREATE TABLE IF NOT EXISTS users.users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE,
    phone VARCHAR(20),
    profile_image_url TEXT,
    is_verified BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS users.user_preferences (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users.users(id) ON DELETE CASCADE,
    travel_style JSON,
    budget_range JSON,
    preferred_activities JSON,
    dietary_restrictions JSON,
    accessibility_needs JSON,
    language_preferences JSON,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS users.oauth_accounts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users.users(id) ON DELETE CASCADE,
    provider VARCHAR(50) NOT NULL, -- 'google', 'facebook', etc.
    provider_user_id VARCHAR(255) NOT NULL,
    access_token TEXT,
    refresh_token TEXT,
    expires_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(provider, provider_user_id)
);

-- Destinations Schema
CREATE TABLE IF NOT EXISTS destinations.countries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    code VARCHAR(3) UNIQUE NOT NULL, -- ISO country code
    continent VARCHAR(50) NOT NULL,
    currency VARCHAR(3),
    language VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS destinations.cities (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    country_id UUID NOT NULL REFERENCES destinations.countries(id),
    name VARCHAR(100) NOT NULL,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    timezone VARCHAR(50),
    population INTEGER,
    description TEXT,
    image_url TEXT,
    average_cost_per_day DECIMAL(10, 2),
    best_time_to_visit JSON,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS destinations.points_of_interest (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    city_id UUID NOT NULL REFERENCES destinations.cities(id),
    name VARCHAR(200) NOT NULL,
    category VARCHAR(50) NOT NULL, -- 'attraction', 'restaurant', 'hotel', 'activity'
    subcategory VARCHAR(50),
    description TEXT,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    address TEXT,
    phone VARCHAR(20),
    website TEXT,
    rating DECIMAL(3, 2),
    price_range VARCHAR(10), -- '$', '$$', '$$$', '$$$$'
    opening_hours JSON,
    images JSON,
    tags JSON,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Bookings Schema
CREATE TABLE IF NOT EXISTS bookings.trips (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    status VARCHAR(20) DEFAULT 'planning', -- 'planning', 'booked', 'in_progress', 'completed', 'cancelled'
    budget DECIMAL(10, 2),
    total_cost DECIMAL(10, 2) DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bookings.itinerary_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    trip_id UUID NOT NULL REFERENCES bookings.trips(id) ON DELETE CASCADE,
    poi_id UUID, -- Reference to destinations.points_of_interest
    title VARCHAR(200) NOT NULL,
    description TEXT,
    scheduled_date DATE NOT NULL,
    start_time TIME,
    end_time TIME,
    cost DECIMAL(10, 2),
    booking_reference VARCHAR(100),
    booking_status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bookings.accommodations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    trip_id UUID NOT NULL REFERENCES bookings.trips(id) ON DELETE CASCADE,
    name VARCHAR(200) NOT NULL,
    type VARCHAR(50) NOT NULL, -- 'hotel', 'airbnb', 'hostel', etc.
    address TEXT,
    check_in_date DATE NOT NULL,
    check_out_date DATE NOT NULL,
    cost_per_night DECIMAL(10, 2),
    total_cost DECIMAL(10, 2),
    booking_reference VARCHAR(100),
    booking_status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS bookings.flights (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    trip_id UUID NOT NULL REFERENCES bookings.trips(id) ON DELETE CASCADE,
    airline VARCHAR(100),
    flight_number VARCHAR(20),
    departure_airport VARCHAR(10) NOT NULL,
    arrival_airport VARCHAR(10) NOT NULL,
    departure_date TIMESTAMP WITH TIME ZONE NOT NULL,
    arrival_date TIMESTAMP WITH TIME ZONE NOT NULL,
    seat_class VARCHAR(20),
    cost DECIMAL(10, 2),
    booking_reference VARCHAR(100),
    booking_status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Recommendations Schema
CREATE TABLE IF NOT EXISTS recommendations.user_interactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    interaction_type VARCHAR(50) NOT NULL, -- 'view', 'like', 'save', 'book'
    item_type VARCHAR(50) NOT NULL, -- 'destination', 'poi', 'trip'
    item_id UUID NOT NULL,
    metadata JSON,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS recommendations.recommendation_cache (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    recommendation_type VARCHAR(50) NOT NULL,
    items JSON NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Notifications Schema
CREATE TABLE IF NOT EXISTS notifications.notification_templates (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) UNIQUE NOT NULL,
    type VARCHAR(50) NOT NULL, -- 'email', 'sms', 'push'
    template_subject VARCHAR(200),
    template_body TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS notifications.notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    type VARCHAR(50) NOT NULL, -- 'email', 'sms', 'push'
    title VARCHAR(200),
    message TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending', -- 'pending', 'sent', 'failed'
    scheduled_at TIMESTAMP WITH TIME ZONE,
    sent_at TIMESTAMP WITH TIME ZONE,
    metadata JSON,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX idx_users_email ON users.users(email);
CREATE INDEX idx_user_preferences_user_id ON users.user_preferences(user_id);
CREATE INDEX idx_oauth_accounts_user_id ON users.oauth_accounts(user_id);
CREATE INDEX idx_oauth_accounts_provider ON users.oauth_accounts(provider, provider_user_id);

CREATE INDEX idx_cities_country_id ON destinations.cities(country_id);
CREATE INDEX idx_pois_city_id ON destinations.points_of_interest(city_id);
CREATE INDEX idx_pois_category ON destinations.points_of_interest(category);
CREATE INDEX idx_pois_location ON destinations.points_of_interest(latitude, longitude);

CREATE INDEX idx_trips_user_id ON bookings.trips(user_id);
CREATE INDEX idx_trips_dates ON bookings.trips(start_date, end_date);
CREATE INDEX idx_itinerary_items_trip_id ON bookings.itinerary_items(trip_id);
CREATE INDEX idx_accommodations_trip_id ON bookings.accommodations(trip_id);
CREATE INDEX idx_flights_trip_id ON bookings.flights(trip_id);

CREATE INDEX idx_user_interactions_user_id ON recommendations.user_interactions(user_id);
CREATE INDEX idx_user_interactions_type ON recommendations.user_interactions(interaction_type, item_type);
CREATE INDEX idx_recommendation_cache_user_id ON recommendations.recommendation_cache(user_id);
CREATE INDEX idx_recommendation_cache_expires ON recommendations.recommendation_cache(expires_at);

CREATE INDEX idx_notifications_user_id ON notifications.notifications(user_id);
CREATE INDEX idx_notifications_status ON notifications.notifications(status);
CREATE INDEX idx_notifications_scheduled ON notifications.notifications(scheduled_at);

-- Insert some initial data
INSERT INTO destinations.countries (name, code, continent, currency, language) VALUES
('United States', 'USA', 'North America', 'USD', 'English'),
('United Kingdom', 'GBR', 'Europe', 'GBP', 'English'),
('France', 'FRA', 'Europe', 'EUR', 'French'),
('Japan', 'JPN', 'Asia', 'JPY', 'Japanese'),
('Australia', 'AUS', 'Oceania', 'AUD', 'English'),
('India', 'IND', 'Asia', 'INR', 'Hindi'),
('Germany', 'DEU', 'Europe', 'EUR', 'German'),
('Italy', 'ITA', 'Europe', 'EUR', 'Italian'),
('Spain', 'ESP', 'Europe', 'EUR', 'Spanish'),
('Thailand', 'THA', 'Asia', 'THB', 'Thai')
ON CONFLICT (code) DO NOTHING;

-- Insert notification templates
INSERT INTO notifications.notification_templates (name, type, template_subject, template_body) VALUES
('welcome_email', 'email', 'Welcome to VoyageCraft!', 'Welcome to VoyageCraft! We''re excited to help you plan your next adventure.'),
('trip_reminder', 'email', 'Your trip is coming up!', 'Don''t forget about your upcoming trip: {{trip_title}}. It starts on {{start_date}}.'),
('booking_confirmation', 'email', 'Booking Confirmed', 'Your booking for {{item_name}} has been confirmed. Reference: {{reference}}'),
('trip_shared', 'email', 'Trip Shared With You', '{{sender_name}} has shared a trip with you: {{trip_title}}')
ON CONFLICT (name) DO NOTHING;