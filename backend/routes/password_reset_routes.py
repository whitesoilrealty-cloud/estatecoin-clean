"""
Password Reset & First-Time Password Set Routes
Handles secure password reset flow for users without passwords
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta, timezone
import secrets
import string
import bcrypt
from typing import Optional
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

router = APIRouter()

# Database dependency - will be injected from main server
db = None

def set_db(database):
    """Set database instance"""
    global db
    db = database

# Request Models
class PasswordResetRequest(BaseModel):
    email: EmailStr

class VerifyResetCodeRequest(BaseModel):
    email: EmailStr
    reset_code: str

class SetNewPasswordRequest(BaseModel):
    email: EmailStr
    reset_code: str
    new_password: str

# Response Models
class MessageResponse(BaseModel):
    message: str
    success: bool

def generate_reset_code(length: int = 6) -> str:
    """Generate a secure random reset code"""
    return ''.join(secrets.choice(string.digits) for _ in range(length))

def send_reset_email(email: str, reset_code: str, user_name: str = "User"):
    """Send password reset email with code"""
    try:
        # Email configuration from environment
        smtp_user = os.environ.get('MANUAL_PAYMENT_SMTP_USER', 'whitesoilrealty@gmail.com')
        smtp_pass = os.environ.get('MANUAL_PAYMENT_SMTP_PASS', '')
        sender_name = os.environ.get('MANUAL_PAYMENT_SENDER_NAME', 'EstateCoin')
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['From'] = f"{sender_name} <{smtp_user}>"
        msg['To'] = email
        msg['Subject'] = f"Your EstateCoin Password Reset Code: {reset_code}"
        
        # HTML email body
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                .code-box {{ background: white; border: 2px dashed #667eea; padding: 20px; margin: 20px 0; text-align: center; border-radius: 8px; }}
                .code {{ font-size: 32px; font-weight: bold; color: #667eea; letter-spacing: 8px; }}
                .warning {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 20px 0; }}
                .footer {{ text-align: center; padding: 20px; color: #666; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔐 Password Reset Request</h1>
                </div>
                <div class="content">
                    <p>Hello {user_name},</p>
                    <p>We received a request to reset your password for your EstateCoin account.</p>
                    
                    <div class="code-box">
                        <p style="margin: 0; font-size: 14px; color: #666;">Your Reset Code:</p>
                        <div class="code">{reset_code}</div>
                    </div>
                    
                    <p>Enter this code on the password reset page to set your new password.</p>
                    
                    <div class="warning">
                        <strong>⚠️ Important:</strong>
                        <ul style="margin: 10px 0;">
                            <li>This code will expire in <strong>15 minutes</strong></li>
                            <li>If you didn't request this reset, please ignore this email</li>
                            <li>Never share this code with anyone</li>
                        </ul>
                    </div>
                    
                    <p>For security reasons, this code can only be used once.</p>
                    
                    <p style="margin-top: 30px;">
                        Best regards,<br>
                        <strong>EstateCoin Team</strong>
                    </p>
                </div>
                <div class="footer">
                    <p>This is an automated email. Please do not reply.</p>
                    <p>&copy; 2025 EstateCoin. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html_body, 'html'))
        
        # Send email via Gmail SMTP
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        
        return True
    except Exception as e:
        print(f"Error sending reset email: {str(e)}")
        return False

@router.post("/request-password-reset", response_model=MessageResponse)
async def request_password_reset(request: PasswordResetRequest):
    """
    Request a password reset code
    Sends a 6-digit code to user's email
    """
    try:
        # Find user by email
        user = await db.users.find_one({"email": request.email}, {"_id": 0})
        
        if not user:
            # Don't reveal if email exists - security best practice
            return MessageResponse(
                message="If this email is registered, you will receive a reset code shortly.",
                success=True
            )
        
        # Generate reset code and expiry
        reset_code = generate_reset_code()
        expiry_time = datetime.now(timezone.utc) + timedelta(minutes=15)
        
        # Store reset code in database
        await db.users.update_one(
            {"email": request.email},
            {
                "$set": {
                    "password_reset_code": reset_code,
                    "password_reset_expiry": expiry_time.isoformat(),
                    "password_reset_attempts": 0,
                    "updatedAt": datetime.now(timezone.utc).isoformat()
                }
            }
        )
        
        # Send email with reset code
        user_name = user.get('fullName') or user.get('username') or 'User'
        email_sent = send_reset_email(request.email, reset_code, user_name)
        
        if not email_sent:
            print(f"Warning: Email not sent to {request.email}, but code saved in DB")
        
        return MessageResponse(
            message="If this email is registered, you will receive a reset code shortly.",
            success=True
        )
        
    except Exception as e:
        print(f"Error in request_password_reset: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to process password reset request")

@router.post("/verify-reset-code", response_model=MessageResponse)
async def verify_reset_code(request: VerifyResetCodeRequest):
    """
    Verify if reset code is valid
    Does not set password - just validates the code
    """
    try:
        # Find user
        user = await db.users.find_one({"email": request.email}, {"_id": 0})
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Check if reset code exists
        stored_code = user.get('password_reset_code')
        reset_expiry = user.get('password_reset_expiry')
        attempts = user.get('password_reset_attempts', 0)
        
        if not stored_code or not reset_expiry:
            raise HTTPException(status_code=400, detail="No active reset request found")
        
        # Check if too many attempts
        if attempts >= 5:
            # Clear the reset code
            await db.users.update_one(
                {"email": request.email},
                {
                    "$unset": {
                        "password_reset_code": "",
                        "password_reset_expiry": "",
                        "password_reset_attempts": ""
                    }
                }
            )
            raise HTTPException(status_code=429, detail="Too many attempts. Please request a new code.")
        
        # Check if code expired
        expiry_dt = datetime.fromisoformat(reset_expiry)
        if datetime.now(timezone.utc) > expiry_dt:
            raise HTTPException(status_code=400, detail="Reset code has expired. Please request a new one.")
        
        # Verify code
        if stored_code != request.reset_code:
            # Increment attempts
            await db.users.update_one(
                {"email": request.email},
                {"$inc": {"password_reset_attempts": 1}}
            )
            raise HTTPException(status_code=400, detail="Invalid reset code")
        
        return MessageResponse(
            message="Reset code verified successfully",
            success=True
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in verify_reset_code: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to verify reset code")

@router.post("/set-new-password", response_model=MessageResponse)
async def set_new_password(request: SetNewPasswordRequest):
    """
    Set new password after verifying reset code
    Works for both password reset and first-time password set
    """
    try:
        # Find user
        user = await db.users.find_one({"email": request.email}, {"_id": 0})
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Check if reset code exists
        stored_code = user.get('password_reset_code')
        reset_expiry = user.get('password_reset_expiry')
        
        if not stored_code or not reset_expiry:
            raise HTTPException(status_code=400, detail="No active reset request found")
        
        # Check if code expired
        expiry_dt = datetime.fromisoformat(reset_expiry)
        if datetime.now(timezone.utc) > expiry_dt:
            raise HTTPException(status_code=400, detail="Reset code has expired")
        
        # Verify code
        if stored_code != request.reset_code:
            raise HTTPException(status_code=400, detail="Invalid reset code")
        
        # Validate password strength
        if len(request.new_password) < 8:
            raise HTTPException(status_code=400, detail="Password must be at least 8 characters long")
        
        # Hash the new password with bcrypt
        password_hash = bcrypt.hashpw(request.new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # Update password and clear reset data
        await db.users.update_one(
            {"email": request.email},
            {
                "$set": {
                    "password": password_hash,
                    "updatedAt": datetime.now(timezone.utc).isoformat()
                },
                "$unset": {
                    "password_reset_code": "",
                    "password_reset_expiry": "",
                    "password_reset_attempts": ""
                }
            }
        )
        
        return MessageResponse(
            message="Password set successfully. You can now log in with your new password.",
            success=True
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in set_new_password: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to set new password")

@router.post("/check-password-exists")
async def check_password_exists(request: PasswordResetRequest):
    """
    Check if user has a password set
    Useful for first-time password setup flow
    """
    try:
        user = await db.users.find_one({"email": request.email}, {"_id": 0, "password": 1})
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        has_password = bool(user.get('password'))
        
        return {
            "email": request.email,
            "has_password": has_password,
            "message": "Password exists" if has_password else "No password set - first-time setup required"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in check_password_exists: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to check password status")
