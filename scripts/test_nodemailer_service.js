#!/usr/bin/env node
/**
 * Test script for VoyageCraft Node.js Nodemailer Service
 * Run this script to test your email configuration
 */

require('dotenv').config();
const axios = require('axios');

const BASE_URL = 'http://localhost:8006';

// Mock JWT token for testing (replace with real token in production)
const TEST_TOKEN = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0LXVzZXItaWQiLCJlbWFpbCI6InRlc3RAdm95YWdlY3JhZnQuY29tIiwiaWF0IjoxNzMzMTExNjAwLCJleHAiOjE5MzMxMTE2MDB9.dummy-signature';

async function testService() {
    console.log('🧪 Testing VoyageCraft Node.js Nodemailer Service\n');

    try {
        // Test 1: Health Check
        console.log('1️⃣ Testing health endpoint...');
        const healthResponse = await axios.get(`${BASE_URL}/health`);
        console.log('✅ Health check passed:', healthResponse.data.status);
        console.log('   Email service status:', healthResponse.data.services?.email?.status || 'unknown');
        console.log('');

        // Test 2: Configuration Test
        console.log('2️⃣ Testing email configuration...');
        try {
            const configResponse = await axios.post(
                `${BASE_URL}/test`,
                {},
                {
                    headers: {
                        'Authorization': `Bearer ${TEST_TOKEN}`,
                        'Content-Type': 'application/json'
                    }
                }
            );
            
            if (configResponse.data.success) {
                console.log('✅ Email configuration test passed');
                console.log('   Message:', configResponse.data.message);
            } else {
                console.log('❌ Email configuration test failed');
                console.log('   Error:', configResponse.data.message);
            }
        } catch (error) {
            console.log('❌ Email configuration test failed');
            console.log('   Error:', error.response?.data?.message || error.message);
        }
        console.log('');

        // Test 3: Send Test Email
        console.log('3️⃣ Testing email sending...');
        
        const testEmail = process.env.TEST_EMAIL || process.env.GMAIL_USER || 'test@example.com';
        
        try {
            const emailResponse = await axios.post(
                `${BASE_URL}/email/send`,
                {
                    to: testEmail,
                    subject: 'VoyageCraft Nodemailer Test Email',
                    html: `
                        <h1>🎉 Success!</h1>
                        <p>Your VoyageCraft Nodemailer service is working correctly!</p>
                        <p><strong>Timestamp:</strong> ${new Date().toISOString()}</p>
                        <p><strong>Service:</strong> Node.js Notification Service</p>
                        <p><strong>Provider:</strong> ${process.env.EMAIL_PROVIDER || 'gmail'}</p>
                    `,
                    text: `Success! Your VoyageCraft Nodemailer service is working correctly!

Timestamp: ${new Date().toISOString()}
Service: Node.js Notification Service
Provider: ${process.env.EMAIL_PROVIDER || 'gmail'}

If you received this email, your configuration is working perfectly!`
                },
                {
                    headers: {
                        'Authorization': `Bearer ${TEST_TOKEN}`,
                        'Content-Type': 'application/json'
                    }
                }
            );
            
            if (emailResponse.data.success) {
                console.log('✅ Test email sent successfully');
                console.log('   Recipient:', testEmail);
                console.log('   Message ID:', emailResponse.data.messageId);
                console.log('   📧 Check your inbox for the test email!');
            } else {
                console.log('❌ Failed to send test email');
                console.log('   Error:', emailResponse.data.message);
            }
        } catch (error) {
            console.log('❌ Failed to send test email');
            console.log('   Error:', error.response?.data?.message || error.message);
        }
        console.log('');

        // Test 4: Template Email Test
        console.log('4️⃣ Testing welcome email template...');
        
        try {
            const welcomeResponse = await axios.post(
                `${BASE_URL}/email/welcome`,
                {
                    email: testEmail,
                    userData: {
                        firstName: 'John',
                        lastName: 'Doe'
                    }
                },
                {
                    headers: {
                        'Authorization': `Bearer ${TEST_TOKEN}`,
                        'Content-Type': 'application/json'
                    }
                }
            );
            
            if (welcomeResponse.data.success) {
                console.log('✅ Welcome email template sent successfully');
                console.log('   Message ID:', welcomeResponse.data.messageId);
            } else {
                console.log('❌ Failed to send welcome email');
                console.log('   Error:', welcomeResponse.data.message);
            }
        } catch (error) {
            console.log('❌ Failed to send welcome email');
            console.log('   Error:', error.response?.data?.message || error.message);
        }
        console.log('');

        // Summary
        console.log('🎯 Test Summary:');
        console.log('✅ Service is running on port 8006');
        console.log('✅ Health check endpoint working');
        console.log('💌 Email provider:', process.env.EMAIL_PROVIDER || 'gmail');
        console.log('📧 Test recipient:', testEmail);
        console.log('');
        console.log('🔧 Configuration:');
        console.log('   EMAIL_PROVIDER:', process.env.EMAIL_PROVIDER || 'not set (using gmail)');
        console.log('   GMAIL_USER:', process.env.GMAIL_USER ? '✅ configured' : '❌ not set');
        console.log('   GMAIL_APP_PASSWORD:', process.env.GMAIL_APP_PASSWORD ? '✅ configured' : '❌ not set');
        console.log('   SENDGRID_API_KEY:', process.env.SENDGRID_API_KEY ? '✅ configured' : '❌ not set');
        console.log('');
        console.log('📝 Next steps:');
        console.log('1. Check your email inbox for test emails');
        console.log('2. If emails failed, check your email provider settings');
        console.log('3. For Gmail: Ensure 2FA is enabled and you\'re using an App Password');
        console.log('4. For SendGrid: Verify your API key and sender authentication');

    } catch (error) {
        console.error('❌ Service test failed:', error.message);
        
        if (error.code === 'ECONNREFUSED') {
            console.log('');
            console.log('🚨 Service is not running. Start it with:');
            console.log('   cd backend/services/notification-service-node');
            console.log('   npm install');
            console.log('   npm start');
        }
    }
}

// Run the test
testService();