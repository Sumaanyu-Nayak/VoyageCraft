/**
 * Express server for Notification Service with Nodemailer
 */

require('dotenv').config();

const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const rateLimit = require('express-rate-limit');
const jwt = require('jsonwebtoken');
const Joi = require('joi');

const EmailService = require('./emailService');
const logger = require('./logger');

// Initialize Express app
const app = express();
const PORT = process.env.NOTIFICATION_PORT || 8005;

// Initialize email service
const emailService = new EmailService();

// Middleware
app.use(helmet());
app.use(cors());
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true }));

// Rate limiting
const limiter = rateLimit({
    windowMs: 15 * 60 * 1000, // 15 minutes
    max: 100, // limit each IP to 100 requests per windowMs
    message: 'Too many requests from this IP, please try again later.'
});
app.use(limiter);

// Authentication middleware
const authenticateToken = (req, res, next) => {
    const authHeader = req.headers['authorization'];
    const token = authHeader && authHeader.split(' ')[1];

    if (!token) {
        return res.status(401).json({ error: 'Access token required' });
    }

    jwt.verify(token, process.env.JWT_SECRET_KEY, (err, user) => {
        if (err) {
            return res.status(403).json({ error: 'Invalid or expired token' });
        }
        req.user = user;
        next();
    });
};

// Validation schemas
const emailSchema = Joi.object({
    to: Joi.alternatives().try(
        Joi.string().email(),
        Joi.array().items(Joi.string().email())
    ).required(),
    subject: Joi.string().required(),
    template: Joi.string().optional(),
    templateData: Joi.object().optional(),
    html: Joi.string().optional(),
    text: Joi.string().optional(),
    attachments: Joi.array().optional()
});

const bulkEmailSchema = Joi.object({
    recipients: Joi.array().items(
        Joi.object({
            email: Joi.string().email().required(),
            data: Joi.object().optional()
        })
    ).required(),
    subject: Joi.string().required(),
    template: Joi.string().optional(),
    templateData: Joi.object().optional(),
    html: Joi.string().optional(),
    text: Joi.string().optional()
});

// Routes

// Health check
app.get('/health', async (req, res) => {
    try {
        const emailStatus = await emailService.getStatus();
        
        res.json({
            status: 'healthy',
            timestamp: new Date().toISOString(),
            services: {
                email: emailStatus
            }
        });
    } catch (error) {
        logger.error('Health check failed:', error);
        res.status(500).json({
            status: 'unhealthy',
            error: error.message
        });
    }
});

// Test email configuration
app.post('/test', authenticateToken, async (req, res) => {
    try {
        const result = await emailService.testConfiguration();
        res.json(result);
    } catch (error) {
        logger.error('Email test failed:', error);
        res.status(500).json({
            success: false,
            message: 'Email test failed',
            error: error.message
        });
    }
});

// Send single email
app.post('/email/send', authenticateToken, async (req, res) => {
    try {
        // Validate request
        const { error, value } = emailSchema.validate(req.body);
        if (error) {
            return res.status(400).json({
                success: false,
                message: 'Validation error',
                details: error.details
            });
        }

        // Send email
        const result = await emailService.sendEmail(value);
        
        logger.info(`Email sent successfully to ${value.to}`, {
            userId: req.user.sub,
            messageId: result.messageId
        });

        res.json({
            success: true,
            message: 'Email sent successfully',
            messageId: result.messageId
        });

    } catch (error) {
        logger.error('Failed to send email:', error);
        res.status(500).json({
            success: false,
            message: 'Failed to send email',
            error: error.message
        });
    }
});

// Send bulk emails
app.post('/email/bulk', authenticateToken, async (req, res) => {
    try {
        // Validate request
        const { error, value } = bulkEmailSchema.validate(req.body);
        if (error) {
            return res.status(400).json({
                success: false,
                message: 'Validation error',
                details: error.details
            });
        }

        // Send bulk emails
        const results = await emailService.sendBulkEmails(
            value.recipients,
            {
                subject: value.subject,
                template: value.template,
                templateData: value.templateData,
                html: value.html,
                text: value.text
            }
        );

        const successCount = results.filter(r => r.success).length;
        const failureCount = results.length - successCount;

        logger.info(`Bulk email completed: ${successCount} sent, ${failureCount} failed`, {
            userId: req.user.sub,
            totalRecipients: results.length
        });

        res.json({
            success: true,
            message: `Bulk email completed: ${successCount} sent, ${failureCount} failed`,
            results: results,
            summary: {
                total: results.length,
                successful: successCount,
                failed: failureCount
            }
        });

    } catch (error) {
        logger.error('Failed to send bulk emails:', error);
        res.status(500).json({
            success: false,
            message: 'Failed to send bulk emails',
            error: error.message
        });
    }
});

// Send welcome email
app.post('/email/welcome', authenticateToken, async (req, res) => {
    try {
        const { email, userData } = req.body;

        if (!email || !userData) {
            return res.status(400).json({
                success: false,
                message: 'Email and userData are required'
            });
        }

        const result = await emailService.sendWelcomeEmail(email, {
            ...userData,
            loginUrl: `${process.env.FRONTEND_URL}/login`,
            facebookUrl: 'https://facebook.com/voyagecraft',
            twitterUrl: 'https://twitter.com/voyagecraft',
            instagramUrl: 'https://instagram.com/voyagecraft',
            unsubscribeUrl: `${process.env.FRONTEND_URL}/unsubscribe`,
            privacyUrl: `${process.env.FRONTEND_URL}/privacy`,
            termsUrl: `${process.env.FRONTEND_URL}/terms`
        });

        res.json({
            success: true,
            message: 'Welcome email sent successfully',
            messageId: result.messageId
        });

    } catch (error) {
        logger.error('Failed to send welcome email:', error);
        res.status(500).json({
            success: false,
            message: 'Failed to send welcome email',
            error: error.message
        });
    }
});

// Send password reset email
app.post('/email/password-reset', authenticateToken, async (req, res) => {
    try {
        const { email, resetData } = req.body;

        if (!email || !resetData) {
            return res.status(400).json({
                success: false,
                message: 'Email and resetData are required'
            });
        }

        const result = await emailService.sendPasswordResetEmail(email, resetData);

        res.json({
            success: true,
            message: 'Password reset email sent successfully',
            messageId: result.messageId
        });

    } catch (error) {
        logger.error('Failed to send password reset email:', error);
        res.status(500).json({
            success: false,
            message: 'Failed to send password reset email',
            error: error.message
        });
    }
});

// Send booking confirmation email
app.post('/email/booking-confirmation', authenticateToken, async (req, res) => {
    try {
        const { email, bookingData } = req.body;

        if (!email || !bookingData) {
            return res.status(400).json({
                success: false,
                message: 'Email and bookingData are required'
            });
        }

        const result = await emailService.sendBookingConfirmationEmail(email, {
            ...bookingData,
            viewBookingUrl: `${process.env.FRONTEND_URL}/bookings/${bookingData.bookingReference}`,
            cancelPolicyUrl: `${process.env.FRONTEND_URL}/cancellation-policy`,
            supportUrl: `${process.env.FRONTEND_URL}/support`,
            manageBookingUrl: `${process.env.FRONTEND_URL}/manage-booking`,
            supportPhone: process.env.SUPPORT_PHONE || '+1-800-VOYAGE',
            checkinTime: bookingData.checkinTime || '3:00 PM'
        });

        res.json({
            success: true,
            message: 'Booking confirmation email sent successfully',
            messageId: result.messageId
        });

    } catch (error) {
        logger.error('Failed to send booking confirmation email:', error);
        res.status(500).json({
            success: false,
            message: 'Failed to send booking confirmation email',
            error: error.message
        });
    }
});

// Send trip reminder email
app.post('/email/trip-reminder', authenticateToken, async (req, res) => {
    try {
        const { email, tripData } = req.body;

        if (!email || !tripData) {
            return res.status(400).json({
                success: false,
                message: 'Email and tripData are required'
            });
        }

        const result = await emailService.sendTripReminderEmail(email, tripData);

        res.json({
            success: true,
            message: 'Trip reminder email sent successfully',
            messageId: result.messageId
        });

    } catch (error) {
        logger.error('Failed to send trip reminder email:', error);
        res.status(500).json({
            success: false,
            message: 'Failed to send trip reminder email',
            error: error.message
        });
    }
});

// Send itinerary email
app.post('/email/itinerary', authenticateToken, async (req, res) => {
    try {
        const { email, itineraryData } = req.body;

        if (!email || !itineraryData) {
            return res.status(400).json({
                success: false,
                message: 'Email and itineraryData are required'
            });
        }

        const result = await emailService.sendItineraryEmail(email, itineraryData);

        res.json({
            success: true,
            message: 'Itinerary email sent successfully',
            messageId: result.messageId
        });

    } catch (error) {
        logger.error('Failed to send itinerary email:', error);
        res.status(500).json({
            success: false,
            message: 'Failed to send itinerary email',
            error: error.message
        });
    }
});

// Error handling middleware
app.use((error, req, res, next) => {
    logger.error('Unhandled error:', error);
    res.status(500).json({
        success: false,
        message: 'Internal server error',
        error: process.env.NODE_ENV === 'development' ? error.message : 'Something went wrong'
    });
});

// 404 handler
app.use('*', (req, res) => {
    res.status(404).json({
        success: false,
        message: 'Route not found'
    });
});

// Start server
app.listen(PORT, () => {
    logger.info(`VoyageCraft Notification Service (Node.js) running on port ${PORT}`);
    logger.info(`Environment: ${process.env.NODE_ENV || 'development'}`);
    logger.info(`Email Provider: ${process.env.EMAIL_PROVIDER || 'gmail'}`);
});

// Graceful shutdown
process.on('SIGTERM', () => {
    logger.info('SIGTERM received, shutting down gracefully');
    process.exit(0);
});

process.on('SIGINT', () => {
    logger.info('SIGINT received, shutting down gracefully');
    process.exit(0);
});

module.exports = app;