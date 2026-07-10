import os

# Paste your Anthropic API key below for local runs. When deploying to
# WSO2 Agent Manager, instead set ANTHROPIC_API_KEY as a runtime environment
# variable and mark it "Secret" in the console - it takes precedence here,
# so the key never has to live in this file (or in source control).
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")

# Claude model used to generate responses.
MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-opus-4-8")

# System prompt for the agent.
SYSTEM_PROMPT = "You are a helpful assistant."
