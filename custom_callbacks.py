"""
Custom callback for tracking LLM usage in PostgreSQL
Only logs token usage and costs - NO message content
"""
from litellm.integrations.custom_logger import CustomLogger
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import uuid
import os

Base = declarative_base()


class UsageLog(Base):
    """Database model for usage tracking"""
    __tablename__ = "usage_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    request_id = Column(String, unique=True, nullable=False)
    model = Column(String, nullable=False)
    input_tokens = Column(Integer, nullable=False)
    output_tokens = Column(Integer, nullable=False)
    total_tokens = Column(Integer, nullable=False)
    input_cost = Column(Float, nullable=False)
    output_cost = Column(Float, nullable=False)
    total_cost = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


# Database setup
DATABASE_URL = os.getenv("CUSTOM_DATABASE_URL", "postgresql://postgres:mysecretpassword@localhost:5432/postgres")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables (drop and recreate if there's a conflict)
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    # If there's a sequence conflict, drop and recreate
    if "already exists" in str(e).lower():
        print(f"Dropping and recreating tables due to conflict...")
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        print("Tables recreated successfully")
    else:
        print(f"Note: Database setup issue: {str(e)}")


class UsageTracker(CustomLogger):
    """
    Custom callback to track LLM usage in PostgreSQL
    
    Privacy-focused: Only logs usage data, NO message content
    """
    
    def __init__(self):
        super().__init__()
        self.user_id = None
    
    async def async_log_pre_api_call(self, model, messages, kwargs):
        """Extract user_id before API call"""
        # Get user_id from litellm_params metadata
        litellm_params = kwargs.get("litellm_params", {})
        metadata = litellm_params.get("metadata", {})
        
        # Try multiple sources for user_id
        self.user_id = (
            metadata.get("user_api_key_user_id") or  # From LiteLLM auth
            metadata.get("user_id") or 
            kwargs.get("user_id") or
            "unknown"
        )
    
    async def async_log_success_event(self, kwargs, response_obj, start_time, end_time):
        """
        Log successful completion - store only usage data
        NO message content is logged
        """
        try:
            # Extract usage information
            usage = response_obj.get("usage", {})
            input_tokens = usage.get("prompt_tokens", 0)
            output_tokens = usage.get("completion_tokens", 0)
            total_tokens = usage.get("total_tokens", 0)
            
            # Get cost from response or calculate
            # LiteLLM automatically calculates cost based on model pricing
            response_cost = kwargs.get("response_cost", 0)
            
            # If no response_cost, calculate manually
            if response_cost == 0:
                model = kwargs.get("model", "")
                # Get custom costs from config or use defaults
                input_cost_per_token = float(os.getenv("CUSTOM_INPUT_COST_PER_TOKEN", "0.000001"))
                output_cost_per_token = float(os.getenv("CUSTOM_OUTPUT_COST_PER_TOKEN", "0.000002"))
                
                input_cost = input_tokens * input_cost_per_token
                output_cost = output_tokens * output_cost_per_token
                total_cost = input_cost + output_cost
            else:
                total_cost = response_cost
                # Estimate split (rough approximation)
                input_cost = total_cost * (input_tokens / total_tokens) if total_tokens > 0 else 0
                output_cost = total_cost - input_cost
            
            # Get model and user_id
            model = kwargs.get("model", "unknown")
            user_id = self.user_id or "unknown"
            
            # Store in database
            db = SessionLocal()
            try:
                usage_log = UsageLog(
                    user_id=user_id,
                    request_id=str(uuid.uuid4()),
                    model=model,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    total_tokens=total_tokens,
                    input_cost=input_cost,
                    output_cost=output_cost,
                    total_cost=total_cost
                )
                db.add(usage_log)
                db.commit()
                
                print(f"✓ Logged usage for user {user_id}: {total_tokens} tokens, ${total_cost:.6f}")
                
            except Exception as db_error:
                print(f"Database error: {str(db_error)}")
                db.rollback()
            finally:
                db.close()
                
        except Exception as e:
            # Don't raise exception to prevent breaking the response
            print(f"Error in usage tracker callback: {str(e)}")
    
    async def async_log_failure_event(self, kwargs, response_obj, start_time, end_time):
        """
        Log failed requests - we don't store these for billing
        Just print for debugging
        """
        error = kwargs.get("exception", "Unknown error")
        model = kwargs.get("model", "unknown")
        print(f"✗ Request failed for model {model}: {error}")


# Create instance that LiteLLM will use
usage_tracker = UsageTracker()