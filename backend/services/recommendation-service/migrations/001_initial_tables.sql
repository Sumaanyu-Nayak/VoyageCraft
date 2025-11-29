-- Additional tables for AI Recommendation Service
-- Run this after the main init.sql

-- User preferences with ML features
CREATE TABLE IF NOT EXISTS recommendations.user_preferences (
    user_id UUID PRIMARY KEY,
    preferences JSON NOT NULL DEFAULT '{}',
    behavior_vector BYTEA, -- Pickled numpy array for ML
    cluster_id INTEGER,
    recommendation_history JSON DEFAULT '[]',
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Recommendation feedback for ML model training
CREATE TABLE IF NOT EXISTS recommendations.recommendation_feedback (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    recommendation_id VARCHAR(255) NOT NULL,
    feedback_type VARCHAR(50) NOT NULL, -- 'like', 'dislike', 'save', 'book', 'view'
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, recommendation_id)
);

-- Generated itineraries
CREATE TABLE IF NOT EXISTS recommendations.itineraries (
    itinerary_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    itinerary_data JSON NOT NULL,
    status VARCHAR(50) DEFAULT 'generated', -- 'generated', 'saved', 'booked', 'cancelled'
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ML model metadata storage
CREATE TABLE IF NOT EXISTS recommendations.model_metadata (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    model_type VARCHAR(100) NOT NULL,
    model_version VARCHAR(50) NOT NULL,
    performance_metrics JSON NOT NULL DEFAULT '{}',
    training_data_info JSON NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(model_type, model_version)
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_user_preferences_user_id ON recommendations.user_preferences(user_id);
CREATE INDEX IF NOT EXISTS idx_user_preferences_cluster ON recommendations.user_preferences(cluster_id);
CREATE INDEX IF NOT EXISTS idx_user_preferences_updated ON recommendations.user_preferences(last_updated);

CREATE INDEX IF NOT EXISTS idx_recommendation_feedback_user_id ON recommendations.recommendation_feedback(user_id);
CREATE INDEX IF NOT EXISTS idx_recommendation_feedback_rec_id ON recommendations.recommendation_feedback(recommendation_id);
CREATE INDEX IF NOT EXISTS idx_recommendation_feedback_type ON recommendations.recommendation_feedback(feedback_type);
CREATE INDEX IF NOT EXISTS idx_recommendation_feedback_created ON recommendations.recommendation_feedback(created_at);

CREATE INDEX IF NOT EXISTS idx_itineraries_user_id ON recommendations.itineraries(user_id);
CREATE INDEX IF NOT EXISTS idx_itineraries_status ON recommendations.itineraries(status);
CREATE INDEX IF NOT EXISTS idx_itineraries_created ON recommendations.itineraries(created_at);

CREATE INDEX IF NOT EXISTS idx_model_metadata_type ON recommendations.model_metadata(model_type);
CREATE INDEX IF NOT EXISTS idx_model_metadata_version ON recommendations.model_metadata(model_version);
CREATE INDEX IF NOT EXISTS idx_model_metadata_created ON recommendations.model_metadata(created_at);

-- Update existing recommendation_cache table to add index on recommendation_type
CREATE INDEX IF NOT EXISTS idx_recommendation_cache_type ON recommendations.recommendation_cache(recommendation_type);

-- Insert initial model metadata
INSERT INTO recommendations.model_metadata (model_type, model_version, performance_metrics, training_data_info) VALUES
('collaborative', 'v1.0', '{"accuracy": 0.75, "precision": 0.70, "recall": 0.80}', '{"training_samples": 0, "last_trained": null}'),
('content', 'v1.0', '{"accuracy": 0.72, "precision": 0.68, "recall": 0.75}', '{"training_samples": 0, "last_trained": null}'),
('hybrid', 'v1.0', '{"accuracy": 0.78, "precision": 0.74, "recall": 0.82}', '{"training_samples": 0, "last_trained": null}'),
('clustering', 'v1.0', '{"silhouette_score": 0.65, "inertia": 1000}', '{"n_clusters": 10, "last_trained": null}')
ON CONFLICT (model_type, model_version) DO NOTHING;