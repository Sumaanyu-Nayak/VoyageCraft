# VoyageCraft Notification Service (Node.js with Nodemailer)

A robust notification service built with Node.js and Nodemailer for sending emails with beautiful templates.

## 🚀 Features

- **Multiple Email Providers**: Gmail, SendGrid, SMTP
- **Beautiful Email Templates**: Responsive HTML templates with Handlebars
- **Bulk Email Support**: Send to multiple recipients efficiently
- **Template Engine**: Dynamic content with Handlebars templating
- **Authentication**: JWT-based API security
- **Rate Limiting**: Prevents email abuse
- **Logging**: Comprehensive logging with Winston
- **Error Handling**: Robust error handling and validation

## 📧 Supported Email Types

- Welcome emails
- Password reset emails
- Booking confirmations
- Trip reminders
- Itinerary emails
- Custom template emails

## 🔧 Setup

### 1. Install Dependencies

```bash
cd backend/services/notification-service-node
npm install
```

### 2. Environment Configuration

Create a `.env` file with your email configuration:

```bash
# Email Provider (gmail, sendgrid, smtp)
EMAIL_PROVIDER=gmail

# Gmail Configuration (Option 1: App Password)
GMAIL_USER=your-email@gmail.com
GMAIL_APP_PASSWORD=your-app-password

# Gmail OAuth2 Configuration (Option 2: OAuth2)
GMAIL_OAUTH_CLIENT_ID=your-oauth-client-id
GMAIL_OAUTH_CLIENT_SECRET=your-oauth-client-secret
GMAIL_OAUTH_REFRESH_TOKEN=your-refresh-token

# SendGrid Configuration
SENDGRID_API_KEY=your-sendgrid-api-key

# Custom SMTP Configuration
SMTP_HOST=smtp.your-provider.com
SMTP_PORT=587
SMTP_SECURE=false
SMTP_USER=your-smtp-username
SMTP_PASSWORD=your-smtp-password

# Application Configuration
EMAIL_FROM=noreply@voyagecraft.com
TEST_EMAIL=test@voyagecraft.com
JWT_SECRET_KEY=your-jwt-secret
NOTIFICATION_PORT=8005
NODE_ENV=development

# Frontend URLs
FRONTEND_URL=http://localhost:3000
SUPPORT_PHONE=+1-800-VOYAGE

# Logging
LOG_LEVEL=info
```

### 3. Gmail Setup (Recommended for Development)

For Gmail, you need to set up an App Password:

1. Enable 2-Factor Authentication on your Google account
2. Go to Google Account Settings > Security > 2-Step Verification
3. Generate an App Password for "Mail"
4. Use this app password in `GMAIL_APP_PASSWORD`

### 4. Start the Service

```bash
npm start
# or for development with auto-reload
npm run dev
```

## 📡 API Endpoints

### Authentication
All endpoints require a JWT token in the Authorization header:
```
Authorization: Bearer your-jwt-token
```

### Health Check
```
GET /health
```

### Test Configuration
```
POST /test
```

### Send Single Email
```
POST /email/send
{
    "to": "user@example.com",
    "subject": "Test Email",
    "template": "welcome",
    "templateData": {
        "firstName": "John",
        "loginUrl": "https://app.voyagecraft.com/login"
    }
}
```

### Send Bulk Emails
```
POST /email/bulk
{
    "recipients": [
        {
            "email": "user1@example.com",
            "data": { "firstName": "John" }
        },
        {
            "email": "user2@example.com", 
            "data": { "firstName": "Jane" }
        }
    ],
    "subject": "Welcome to VoyageCraft",
    "template": "welcome",
    "templateData": {
        "loginUrl": "https://app.voyagecraft.com/login"
    }
}
```

### Send Welcome Email
```
POST /email/welcome
{
    "email": "user@example.com",
    "userData": {
        "firstName": "John",
        "lastName": "Doe"
    }
}
```

### Send Booking Confirmation
```
POST /email/booking-confirmation
{
    "email": "user@example.com",
    "bookingData": {
        "customerName": "John Doe",
        "bookingReference": "VC123456",
        "destination": "Paris, France",
        "startDate": "2024-06-15",
        "endDate": "2024-06-22",
        "duration": 7,
        "travelers": 2,
        "totalAmount": "2,500"
    }
}
```

## 🎨 Email Templates

Templates are located in the `templates/` directory and use Handlebars syntax:

- `welcome.html` / `welcome.txt` - Welcome emails
- `booking-confirmation.html` / `booking-confirmation.txt` - Booking confirmations
- `password-reset.html` / `password-reset.txt` - Password reset emails
- `trip-reminder.html` / `trip-reminder.txt` - Trip reminders

### Template Variables

Templates support dynamic variables using Handlebars syntax:

```handlebars
<h1>Hello {{firstName}}!</h1>
<p>Your booking reference is {{bookingReference}}</p>

{{#if hotelName}}
<p>Hotel: {{hotelName}}</p>
{{/if}}
```

## 🔒 Security Features

- JWT authentication for all endpoints
- Rate limiting (100 requests per 15 minutes per IP)
- Input validation with Joi
- Helmet.js for security headers
- CORS configuration

## 📊 Logging

The service uses Winston for comprehensive logging:

- Console logging with colors
- File logging for errors and combined logs
- Structured JSON logging in production

Log files are stored in:
- `../../../logs/notification-error.log` - Error logs only
- `../../../logs/notification-combined.log` - All logs

## 🧪 Testing

Test the email service:

```bash
# Test configuration
curl -X POST http://localhost:8005/test \
  -H "Authorization: Bearer your-jwt-token"

# Send test email
curl -X POST http://localhost:8005/email/send \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-jwt-token" \
  -d '{
    "to": "test@example.com",
    "subject": "Test Email",
    "html": "<h1>Test Email</h1><p>This is a test email.</p>",
    "text": "Test Email - This is a test email."
  }'
```

## 🚀 Production Deployment

1. Set `NODE_ENV=production`
2. Use a production email service (SendGrid recommended)
3. Set up proper logging and monitoring
4. Configure reverse proxy (nginx)
5. Set up SSL/TLS certificates

## 🔧 Troubleshooting

### Gmail Authentication Issues
- Ensure 2FA is enabled
- Use App Password, not regular password
- Check "Less secure app access" settings

### SendGrid Issues
- Verify API key is correct
- Check sender authentication
- Verify domain authentication

### SMTP Issues
- Check host, port, and security settings
- Verify username and password
- Test connection with telnet

## 📝 Environment Variables Reference

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| EMAIL_PROVIDER | Email provider (gmail/sendgrid/smtp) | No | gmail |
| GMAIL_USER | Gmail email address | Yes (for Gmail) | - |
| GMAIL_APP_PASSWORD | Gmail app password | Yes (for Gmail) | - |
| SENDGRID_API_KEY | SendGrid API key | Yes (for SendGrid) | - |
| SMTP_HOST | SMTP server hostname | Yes (for SMTP) | - |
| SMTP_PORT | SMTP server port | Yes (for SMTP) | 587 |
| EMAIL_FROM | Default sender email | Yes | - |
| JWT_SECRET_KEY | JWT secret for authentication | Yes | - |
| NOTIFICATION_PORT | Service port | No | 8005 |
| LOG_LEVEL | Logging level | No | info |

## 📞 Support

For issues or questions about the notification service, check the logs or contact the development team.