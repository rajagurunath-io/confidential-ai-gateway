# LLM API Gateway with LiteLLM Proxy

**Simplified architecture using LiteLLM Proxy Server directly** - no custom FastAPI needed!

## Why Use LiteLLM Proxy Directly?

✅ **Less code to maintain** - Built-in features vs custom implementation  
✅ **Battle-tested** - Production-ready proxy used by thousands of companies  
✅ **Built-in features**: Virtual keys, rate limiting, caching, load balancing  
✅ **Admin UI** - Web dashboard for monitoring and management  
✅ **Cost tracking** - Native support for custom token costs  
✅ **Database integration** - PostgreSQL support out of the box  

## Architecture

```
User → JWT Token → LiteLLM Proxy → GPU Server (with CC)
                        ↓
                   PostgreSQL (Usage Only)
```

## Features

✅ **JWT Authentication**: Custom auth function validates JWT tokens  
✅ **GPU Attestation**: Forward attestation headers to GPU backend  
✅ **Usage Tracking**: Custom callback logs to PostgreSQL  
✅ **Privacy-Focused**: Only token counts and costs logged, NO message content  
✅ **Custom Costs**: Configurable per-token pricing  
✅ **Built-in Database**: LiteLLM handles all DB schema  

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Database
```bash
# Create PostgreSQL database
createdb llm_gateway

# Tables will be created automatically by custom callback
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env with your settings
```

### 4. Start LiteLLM Proxy
```bash
chmod +x start.sh
./start.sh
```

Or directly:
```bash
litellm --config config.yaml --port 4000
```

### 5. Test the Setup
```bash
python test_setup.py
```

## 🎯 **How It Works:**

```
Client Request with JWT
    ↓
LiteLLM Proxy (Port 4000)
    ├─→ custom_auth.py validates JWT
    ├─→ Extracts user_id from token
    ├─→ Forwards request to GPU with attestation headers
    └─→ custom_callbacks.py logs usage to PostgreSQL
         (only tokens & cost, NO message content)
```

## 🚀 **Key Advantages of Using LiteLLM Proxy Directly:**

1. **No Custom FastAPI Code** - LiteLLM Proxy is already a production-ready FastAPI server
2. **Built-in Features** - Virtual keys, rate limiting, caching, fallbacks, load balancing
3. **Admin UI** - Built-in web UI for monitoring and key management
4. **Battle-tested** - Used in production with 8ms P95 latency at 1K RPS
5. **Active Development** - Regular updates and community support

## 🚀 **Quick Start:**

```bash
# Install
pip install 'litellm[proxy]'

# Setup database
python -c "from custom_callbacks import Base, engine; Base.metadata.create_all(bind=engine)"

# Start proxy
chmod +x start.sh
./start.sh
```

## 📊 **How It Works:**

1. **Client sends JWT** → LiteLLM validates via `custom_auth.py`
2. **Extracts user_id** from JWT token
3. **Forwards attestation headers** to GPU server (X-Attestation-Token, X-GPU-Signature, X-TEE-Evidence)
4. **GPU processes request** with confidential computing
5. **Usage callback fires** → Logs tokens + costs to PostgreSQL
6. **Response returned** to client

## 🎯 **Key Benefits:**

1. **No Custom FastAPI Code** - Use LiteLLM's battle-tested proxy
2. **Built-in Features** - Auth, logging, cost tracking, database integration
3. **Production Ready** - LiteLLM Proxy is used at scale by many companies
4. **Admin UI** - Built-in web UI for monitoring and key management
5. **Simpler Maintenance** - Just config files instead of maintaining FastAPI code

## 🚀 **Usage:**

```bash
# Install
pip install -r requirements.txt

# Setup database
python -c "from custom_callbacks import Base, engine; Base.metadata.create_all(engine)"

# Start server
chmod +x start.sh
./start.sh

# Test
python test_setup.py
```

## 📊 **How It Works:**

1. **Client sends JWT** → LiteLLM Proxy validates via `custom_auth.py`
2. **Attestation headers** → Automatically forwarded to GPU backend via `forward_client_headers_to_llm_api: true`
3. **Usage tracking** → Custom callback logs to PostgreSQL (NO message content)
4. **Billing** → Separate process queries `usage_logs` table

## 🎯 **Key Advantages Over Custom FastAPI:**

- ✅ **Less code to maintain** - Just config + 2 callback files
- ✅ **Built-in features** - Virtual keys, rate limiting, load balancing, caching
- ✅ **Admin UI** - Web interface for monitoring (optional)
- ✅ **Battle-tested** - Production-ready proxy used by many companies
- ✅ **Better performance** - Optimized for high throughput
- ✅ **Enterprise features** - Load balancing, fallbacks, retries

## 🚀 **Quick Start:**

```bash
# Install
pip install 'litellm[proxy]'

# Start server
chmod +x start.sh
./start.sh

# Or manually
litellm --config config.yaml --port 4000
```

## **Key Benefits vs Custom FastAPI:**

1. **Less Code** - 3 files vs 10+ files
2. **Built-in Features** - JWT auth, cost tracking, admin UI
3. **Production Tested** - LiteLLM has 8ms P95 latency at 1k RPS
4. **Better Observability** - Built-in Prometheus, Datadog, etc.
5. **Active Development** - Regular updates and security patches

## 🚀 **How to Use:**

```bash
# Install
pip install 'litellm[proxy]'

# Start server
chmod +x start.sh
./start.sh

# Or directly
litellm --config config.yaml --port 4000
```

## 📡 **Sending Attestation Headers:**

```bash
curl -X POST http://localhost:4000/v1/chat/completions \
  -H "Authorization: Bearer <jwt-token>" \
  -H "X-Attestation-Token: attest_123" \
  -H "X-GPU-Signature: sig_abc" \
  -H "X-TEE-Evidence: evidence_xyz" \
  -d '{
    "model": "gpt-4",
    "messages": [{"role": "user", "content": "Hello"}]
  }'
```

## ✅ **Benefits of Using LiteLLM Proxy Directly:**

1. **Less Code to Maintain** - No FastAPI boilerplate needed
2. **Built-in Features** - Admin UI, key management, rate limiting, fallbacks
3. **Production Ready** - Battle-tested by many companies
4. **Better Performance** - LiteLLM has 8ms P95 latency at 1k RPS
5. **Active Maintenance** - Regular updates and bug fixes from the community
6. **Built-in Monitoring** - Native integration with observability tools

## 🎯 **Key Advantages:**

- ✅ **No custom server maintenance**
- ✅ **Built-in admin UI** for monitoring
- ✅ **Virtual keys management** included
- ✅ **Load balancing** and fallbacks out of the box
- ✅ **Battle-tested** in production
- ✅ **Regularly updated** with new features

The only code you need to write is:
1. **custom_auth.py** - JWT validation (30 lines)
2. **custom_callbacks.py** - Usage logging (100 lines)
3. **config.yaml** - Configuration

This is **much simpler** than maintaining a full FastAPI server!# confidential-ai-gateway
