#!/bin/bash

# Load environment variables
set -a
source <(grep -v '^#' .env | sed 's/#.*//g' | sed '/^\s*$/d' | grep '=')
set +a

# Start LiteLLM Proxy Server
litellm --config config.yaml --port 4000 --num_workers 4

# Alternative: Start with detailed logs
# litellm --config config.yaml --port 4000 --num_workers 4 --detailed_debug