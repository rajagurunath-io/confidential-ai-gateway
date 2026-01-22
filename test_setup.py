"""
Test script for LiteLLM Proxy with JWT auth and attestation
"""
import openai
from jose import jwt
from datetime import datetime, timedelta
import os

# Configuration
LITELLM_BASE_URL = "http://localhost:4000"
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")


def create_jwt_token(user_id: str) -> str:
    """Create a test JWT token"""
    payload = {
        "sub": user_id,
        "exp": datetime.utcnow() + timedelta(hours=1),
        "iat": datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm="HS256")


def test_chat_completion_with_attestation():
    """Test chat completion with GPU attestation headers"""
    
    # Create JWT token for user
    user_id = "test_user_123"
    token = create_jwt_token(user_id)
    
    # Initialize OpenAI client pointing to LiteLLM proxy
    client = openai.OpenAI(
        api_key=token,  # JWT token as API key
        base_url=LITELLM_BASE_URL
    )
    
    # Send request with attestation headers
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "user", "content": "Hello, test message"}
        ],
        extra_headers={
            # GPU Attestation headers - these will be forwarded to backend
            "X-Attestation-Token": "test_attest_token_123",
            "X-GPU-Signature": "sig_abc_xyz",
            "X-TEE-Evidence": "evidence_data_here"
        }
    )
    
    print("✓ Response received:")
    print(f"  Model: {response.model}")
    print(f"  Tokens: {response.usage.total_tokens}")
    print(f"  Content: {response.choices[0].message.content[:100]}...")
    
    return response


def test_usage_query():
    """Check if usage was logged in database"""
    from sqlalchemy import create_engine, func
    from sqlalchemy.orm import sessionmaker
    from custom_callbacks import UsageLog
    
    DATABASE_URL = os.getenv("CUSTOM_DATABASE_URL", "postgresql://user:password@localhost:5432/llm_gateway")
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    
    db = SessionLocal()
    try:
        # Query total usage for test user
        result = db.query(
            func.count(UsageLog.id).label("requests"),
            func.sum(UsageLog.total_tokens).label("tokens"),
            func.sum(UsageLog.total_cost).label("cost")
        ).filter(UsageLog.user_id == "test_user_123").first()
        
        print(f"\n✓ Usage data for test_user_123:")
        print(f"  Total requests: {result.requests}")
        print(f"  Total tokens: {result.tokens}")
        print(f"  Total cost: ${result.cost:.6f}")
        
    finally:
        db.close()


if __name__ == "__main__":
    print("Testing LiteLLM Proxy Setup...\n")
    
    # Test 1: Chat completion with attestation
    print("Test 1: Chat completion with JWT auth and attestation headers")
    try:
        test_chat_completion_with_attestation()
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 2: Usage tracking
    print("\nTest 2: Query usage data from database")
    try:
        test_usage_query()
    except Exception as e:
        print(f"✗ Error: {e}")
    
    print("\n✓ All tests completed!")