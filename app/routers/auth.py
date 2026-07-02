from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta
from app.database import get_db
from app.models.user import User
from app.schemas.auth import UserRegister, OTPVerify, Token
from app.utils.security import (
    hash_password, verify_password, create_access_token,
    generate_otp, send_otp_email, get_current_user_email
)

router = APIRouter(prefix="/auth", tags=["Authentication"])




@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserRegister, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already linked to an account.")
    
    otp = generate_otp()
    expiration = datetime.now(timezone.utc) + timedelta(minutes=10)
    
    new_user = User(
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        is_active=False,
        otp_code=otp,
        otp_expires_at=expiration
    )
    db.add(new_user)
    db.commit()
    
    # Send OTP code through Brevo's REST API
    email_delivered = send_otp_email(user_data.email, otp)
    if not email_delivered:
        # Fallback print warning on local logs if api credentials aren't set up yet
        print(f"Brevo delivery failed for user {user_data.email}. OTP Code generated was: {otp}")

    return {"message": "Account initialized. Enter the 6-digit security OTP sent to your inbox to activate."}




@router.post("/verify-otp")
def verify_otp(payload: OTPVerify, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_44_NOT_FOUND, detail="Account matching identity not located.")
    
    if user.is_active:
        return {"message": "Account already verified and functional. Proceed to login."}
        
    current_time = datetime.now(timezone.utc)
    db_expiry = user.otp_expires_at.replace(tzinfo=timezone.utc) if user.otp_expires_at.tzinfo is None else user.otp_expires_at
    
    if user.otp_code != payload.code or current_time > db_expiry:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Provided confirmation string is incorrect or expired.")
    
    # Complete user activation
    user.is_active = True
    user.otp_code = None
    user.otp_expires_at = None
    db.commit()
    
    return {"message": "Verification passed. Account activated cleanly. Proceed to authentication."}




@router.post("/login", response_model=Token)
def login_user(login_data: UserRegister, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == login_data.email).first()
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credential combination.")
        
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This account profile is currently unverified. Check email for OTP verification.")
        
    token = create_access_token(data={"sub": user.email})
    return {"access_token": token, "token_type": "bearer"}




@router.get("/me")
def get_authenticated_profile(current_user_email: str = Depends(get_current_user_email)):
    return {"authenticated": True, "user_email": current_user_email, "clearance": "Authorized access granted."}



@router.post("/resend-otp")
def resend_otp(payload: OTPVerify, db: Session = Depends(get_db)):
    """Regenerates and shoots a fresh activation passcode if the first one vanished."""
    user = db.query(User).filter(User.email == payload.email).first()
    
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account registration profile not found.")
    
    if user.is_active:
        return {"message": "Account is already fully activated. Please log in directly."}
    
    # Generate fresh token assets
    otp = generate_otp()
    user.otp_code = otp
    user.otp_expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
    db.commit()
    

    email_delivered = send_otp_email(user.email, otp)
    if not email_delivered:
        print(f"Resend fallback triggered. Code for {user.email}: {otp}")
        
    return {"message": "A fresh verification passcode has been dispatched to your inbox."}




@router.post("/forgot-password")
def forgot_password(payload: OTPVerify, db: Session = Depends(get_db)):
    """Issues a secure verification token to reset passwords for activated profiles."""
    user = db.query(User).filter(User.email == payload.email).first()
    
    # Security note: Return a uniform success message to mitigate user enumeration attacks
    if not user or not user.is_active:
        return {"message": "If the identity exists in our registry, a recovery token has been initialized."}
    
    otp = generate_otp()
    user.otp_code = otp
    user.otp_expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
    db.commit()
    
    email_delivered = send_otp_email(user.email, otp)
    if not email_delivered:
        print(f"Recovery fallback triggered. Reset Code for {user.email}: {otp}")
        
    return {"message": "If the identity exists in our registry, a recovery token has been initialized."}




@router.post("/reset-password")
def reset_password(reset_data: UserRegister, code: str, db: Session = Depends(get_db)):
    """Validates the recovery token parameters and applies a secure hashed credential override."""
    user = db.query(User).filter(User.email == reset_data.email).first()
    
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid request payload criteria.")
        
    if not user.otp_code or user.otp_code != code:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Provided validation code is incorrect.")
        
    # Standardize timezone handling safely
    current_time = datetime.now(timezone.utc)
    db_expiry = user.otp_expires_at.replace(tzinfo=timezone.utc) if user.otp_expires_at.tzinfo is None else user.otp_expires_at
    
    if current_time > db_expiry:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Security token window expired. Request a new code.")
        
    # Update with your native bcrypt hashing algorithm
    user.hashed_password = hash_password(reset_data.password)
    user.otp_code = None
    user.otp_expires_at = None
    db.commit()
    
    return {"message": "Password reset completed safely. Proceed to authenticate via /login."}
                                 
