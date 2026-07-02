import random
import jwt
import httpx
import bcrypt
from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.config import settings  # Import our singleton settings instance

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

# --- Native Bcrypt Core Hashing Logic ---

def hash_password(password: str) -> str:
    """Converts a raw string password into a secure bcrypt hash string."""
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Compares a cleartext login password against a stored database hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'), 
            hashed_password.encode('utf-8')
        )
    except Exception:
        return False

class PwdContextFallback:
    def hash(self, password: str) -> str:
        return hash_password(password)
    def verify(self, plain_password: str, hashed_password: str) -> bool:
        return verify_password(plain_password, hashed_password)

pwd_context = PwdContextFallback()

# --- Token & Utility Logic ---

def create_access_token(data: dict) -> str:
    """Generates an encrypted JWT access token with an expiration timestamp."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

def generate_otp() -> str:
    """Generates a secure random 6-digit numeric string."""
    return f"{random.randint(100000, 999999)}"

def send_otp_email(recipient_email: str, otp_code: str) -> bool:
    """Dispatches verification codes securely via Brevo's REST API using verified sender."""
    headers = {
        "accept": "application/json",
        "api-key": settings.BREVO_API_KEY,  # Pulled dynamically from environment variables
        "content-type": "application/json"
    }
    
    # Elegant, high-end editorial theme with modern card aesthetics
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
      <title>Verify Credentials — Meridian</title>
    </head>
    <body style="margin:0; padding:0; background-color: #FAF9F7; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; -webkit-font-smoothing: antialiased;">
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color: #FAF9F7; min-height: 100vh;">
        <tr>
          <td align="center" style="padding: 48px 16px;">
            <table role="presentation" width="100%" cellpadding="0" cellspacing="0"
              style="max-width: 540px; border-radius: 16px; overflow: hidden;
                     background-color: #F2F0EC;
                     border: 1px solid rgba(22, 101, 52, 0.08);
                     box-shadow: 0 20px 40px rgba(28, 28, 26, 0.04), 0 1px 3px rgba(28, 28, 26, 0.02);">

              <tr>
                <td style="height: 4px; background-color: #166534;"></td>
              </tr>

              <tr>
                <td style="padding: 36px 40px 24px;">
                  <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
                    <tr>
                      <td>
                        <span style="font-size: 20px; font-weight: 800; letter-spacing: -0.5px; color: #1C1C1A;">
                          Meridian<span style="color: #166534;">Engine</span>
                        </span>
                      </td>
                      <td align="right">
                        <span style="font-size: 9px; font-weight: 700; letter-spacing: 0.15em; text-transform: uppercase; color: #6B7280;">SECURE ACCESS</span>
                      </td>
                    </tr>
                  </table>
                  <div style="height: 1px; background-color: rgba(28, 28, 26, 0.06); margin-top: 24px;"></div>
                </td>
              </tr>

              <tr>
                <td style="padding: 0 40px 16px;">
                  <h1 style="margin: 0 0 16px; font-size: 24px; font-weight: 700; letter-spacing: -0.5px; color: #1C1C1A; line-height: 1.2;">
                    Verification Code
                  </h1>
                  <p style="margin: 0 0 28px; font-size: 14px; line-height: 1.6; color: #6B7280; font-weight: 400;">
                    Please use the following 6-digit one-time passcode to complete your registration and secure your profile connection.
                  </p>
                  
                  <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
                    <tr>
                      <td align="center" style="padding: 4px 0 28px;">
                        <div style="display: inline-block; background-color: #FAF9F7; border: 1px solid rgba(22, 101, 52, 0.15); border-radius: 12px; padding: 20px 44px; box-shadow: inset 0 1px 2px rgba(0,0,0,0.02);">
                          <span style="font-family: ui-monospace, SFMono-Regular, SF Mono, Menlo, Monaco, Consolas, monospace; font-size: 40px; font-weight: 700; letter-spacing: 12px; color: #166534; padding-left: 12px;">{otp_code}</span>
                        </div>
                        <p style="margin: 12px 0 0; font-size: 10px; font-weight: 700; letter-spacing: 0.15em; text-transform: uppercase; color: #6B7280;">Expires in 10 minutes</p>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

              <tr>
                <td style="padding: 0 40px 36px;">
                  <div style="background-color: #FAF9F7; border: 1px solid rgba(28, 28, 26, 0.04); border-radius: 10px; padding: 14px 18px;">
                    <p style="margin: 0; font-size: 11px; line-height: 1.5; color: #6B7280; font-weight: 400;">
                      If you did not initiate this registration request, you can safely disregard this message. For security reasons, never share this token with anyone.
                    </p>
                  </div>
                </td>
              </tr>

              <tr>
                <td style="padding: 20px 40px; border-top: 1px solid rgba(28, 28, 26, 0.04); background-color: rgba(28, 28, 26, 0.01);">
                  <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
                    <tr>
                      <td>
                        <p style="margin:0; font-size:10px; color: #6B7280; font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase;">
                          © 2026 Meridian Engine · Identity Handler
                        </p>
                      </td>
                      <td align="right">
                        <span style="display: inline-block; width: 6px; height: 6px; border-radius: 50%; background-color: #166534;"></span>
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>

            </table>
          </td>
        </tr>
      </table>
    </body>
    </html>
    """

    payload = {
        "sender": {"name": "Meridian Engine", "email": "meridianedu6@gmail.com"}, 
        "to": [{"email": recipient_email}],
        "subject": "Verify Your Meridian Account Credentials",
        "htmlContent": html_content
    }
    
    try:
        with httpx.Client(timeout=5.0) as client:
            response = client.post(settings.BREVO_API_URL, json=payload, headers=headers)
            return response.status_code in [200, 201, 202]
    except Exception as e:
        print(f"Failed to send email via Brevo: {e}")
        return False

def get_current_user_email(token: str = Depends(oauth2_scheme)) -> str:
    """Dependency to extract and verify inbound JWT access tokens on protected routes."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Session invalid or expired. Re-authenticate.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        return email
    except jwt.PyJWTError:
        raise credentials_exception