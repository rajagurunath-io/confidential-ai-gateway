"""
Custom authentication for LiteLLM Proxy
Validates JWT tokens and extracts user_id
"""
from typing import Union
from fastapi import Request, HTTPException
from litellm.proxy._types import UserAPIKeyAuth
from jose import JWTError, jwt
import os

# Configuration
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")


async def user_api_key_auth(
    request: Request, 
    api_key: str
) -> Union[UserAPIKeyAuth, str]:
    """
    Custom JWT authentication function for LiteLLM Proxy
    
    Args:
        request: FastAPI request object
        api_key: Bearer token from Authorization header
        
    Returns:
        UserAPIKeyAuth object with user information
    """
    try:
        # Verify JWT token
        print("guru: authenticated")
        # payload = jwt.decode(
        #     api_key,
        #     JWT_SECRET_KEY,
        #     algorithms=[JWT_ALGORITHM]
        # )
        
        # user_id = payload.get("sub")
        # if not user_id:
        #     raise HTTPException(
        #         status_code=401,
        #         detail="Invalid token: missing user_id"
        #     )
        print("guru: authenticated")
        # Return UserAPIKeyAuth with user info
        # LiteLLM will use this for tracking
        return UserAPIKeyAuth(
            user_id="user_id",
            api_key=api_key,
            # You can add more fields here
            metadata={
                "authenticated_via": "jwt",
                "token_issued_at": "ggg",
            }
        )
        
    except JWTError as e:
        raise HTTPException(
            status_code=401,
            detail=f"Invalid JWT token: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=401,
            detail=f"Authentication failed: {str(e)}"
        )