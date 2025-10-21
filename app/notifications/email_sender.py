#!/usr/bin/env python3
"""
Email notification sender for fraud detection system
"""
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import logging

logger = logging.getLogger(__name__)

class EmailNotificationSender:
    def __init__(self):
        self.smtp_server = getattr(settings, 'EMAIL_HOST', 'smtp.gmail.com')
        self.smtp_port = getattr(settings, 'EMAIL_PORT', 587)
        self.email_user = getattr(settings, 'EMAIL_HOST_USER', '')
        self.email_password = getattr(settings, 'EMAIL_HOST_PASSWORD', '')
        self.from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'fraud-detection@example.com')
        
    def send_fraud_notification(self, transaction, recipient_email):
        """Send fraud notification via email"""
        try:
            subject = f"🚨 FRAUD ALERT - Transaction {transaction.correlation_id}"
            
            # HTML content
            html_content = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 8px;">
                    <div style="background-color: #ff4444; color: white; padding: 15px; border-radius: 5px; margin-bottom: 20px;">
                        <h2 style="margin: 0; text-align: center;">🚨 FRAUD ALERT 🚨</h2>
                    </div>
                    
                    <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin-bottom: 20px;">
                        <h3 style="color: #dc3545; margin-top: 0;">Transaction Details</h3>
                        <table style="width: 100%; border-collapse: collapse;">
                            <tr>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6; font-weight: bold;">Transaction ID:</td>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{transaction.correlation_id}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6; font-weight: bold;">Amount:</td>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6; color: #dc3545; font-weight: bold;">${transaction.amount:,.2f}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6; font-weight: bold;">From Account:</td>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{transaction.from_account}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6; font-weight: bold;">To Account:</td>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{transaction.to_account}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6; font-weight: bold;">Transaction Type:</td>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{transaction.transaction_type}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6; font-weight: bold;">Fraud Score:</td>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6; color: #dc3545; font-weight: bold;">{transaction.fraud_score:.2f}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6; font-weight: bold;">Timestamp:</td>
                                <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{transaction.timestamp.strftime('%Y-%m-%d %H:%M:%S')}</td>
                            </tr>
                        </table>
                    </div>
                    
                    <div style="background-color: #fff3cd; border: 1px solid #ffeaa7; padding: 15px; border-radius: 5px; margin-bottom: 20px;">
                        <h4 style="color: #856404; margin-top: 0;">⚠️ WARNING</h4>
                        <p style="margin: 0; color: #856404;">This transaction has been flagged as FRAUD and requires immediate attention!</p>
                    </div>
                    
                    <div style="text-align: center; padding: 20px; background-color: #f8f9fa; border-radius: 5px;">
                        <p style="margin: 0; color: #6c757d; font-size: 14px;">
                            This is an automated notification from the Fraud Detection System.<br>
                            Please review this transaction immediately.
                        </p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # Plain text content
            text_content = f"""
FRAUD ALERT

Transaction ID: {transaction.correlation_id}
Amount: ${transaction.amount:,.2f}
From Account: {transaction.from_account}
To Account: {transaction.to_account}
Transaction Type: {transaction.transaction_type}
Fraud Score: {transaction.fraud_score:.2f}
Timestamp: {transaction.timestamp.strftime('%Y-%m-%d %H:%M:%S')}

WARNING: This transaction has been flagged as FRAUD and requires immediate attention!

This is an automated notification from the Fraud Detection System.
Please review this transaction immediately.
            """
            
            # Send email using Django's send_mail
            send_mail(
                subject=subject,
                message=text_content,
                from_email=self.from_email,
                recipient_list=[recipient_email],
                html_message=html_content,
                fail_silently=False
            )
            
            logger.info(f"Email notification sent successfully to {recipient_email} for transaction {transaction.correlation_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email notification to {recipient_email}: {str(e)}")
            return False
    
    def send_daily_summary(self, recipient_email, fraud_count, total_count, fraud_transactions):
        """Send daily fraud summary email"""
        try:
            subject = f"📊 Daily Fraud Detection Summary - {fraud_count} Fraud Cases Detected"
            
            html_content = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <div style="background-color: #007bff; color: white; padding: 20px; border-radius: 5px; margin-bottom: 20px;">
                        <h2 style="margin: 0; text-align: center;">📊 Daily Fraud Detection Summary</h2>
                    </div>
                    
                    <div style="background-color: #f8f9fa; padding: 20px; border-radius: 5px; margin-bottom: 20px;">
                        <h3>Statistics</h3>
                        <ul>
                            <li><strong>Total Transactions:</strong> {total_count}</li>
                            <li><strong>Fraud Cases:</strong> {fraud_count}</li>
                            <li><strong>Fraud Rate:</strong> {(fraud_count/total_count*100):.1f}%</li>
                        </ul>
                    </div>
                    
                    <div style="background-color: #fff3cd; border: 1px solid #ffeaa7; padding: 15px; border-radius: 5px;">
                        <h4 style="color: #856404; margin-top: 0;">Recent Fraud Cases</h4>
                        <ul>
            """
            
            for transaction in fraud_transactions[:5]:  # Show only first 5
                html_content += f"""
                            <li>
                                <strong>{transaction.correlation_id}</strong> - 
                                ${transaction.amount:,.2f} from {transaction.from_account} 
                                (Score: {transaction.fraud_score:.2f})
                            </li>
                """
            
            html_content += """
                        </ul>
                    </div>
                </div>
            </body>
            </html>
            """
            
            text_content = f"""
Daily Fraud Detection Summary

Statistics:
- Total Transactions: {total_count}
- Fraud Cases: {fraud_count}
- Fraud Rate: {(fraud_count/total_count*100):.1f}%

Recent Fraud Cases:
            """
            
            for transaction in fraud_transactions[:5]:
                text_content += f"""
- {transaction.correlation_id} - ${transaction.amount:,.2f} from {transaction.from_account} (Score: {transaction.fraud_score:.2f})
                """
            
            send_mail(
                subject=subject,
                message=text_content,
                from_email=self.from_email,
                recipient_list=[recipient_email],
                html_message=html_content,
                fail_silently=False
            )
            
            logger.info(f"Daily summary email sent successfully to {recipient_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send daily summary email to {recipient_email}: {str(e)}")
            return False



