# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Auto-GTask is a Python application that converts natural language text (Korean/English) into Google Tasks using OpenAI's GPT-4o. It features a macOS native loading window using PyObjC and integrates with Google Tasks API.

## Running the Application

```bash
# Activate virtual environment
source .venv/bin/activate

# Run with text input (Korean example)
python main.py "내일 오후 3시까지 특허 명세서 검토"

# Or use run.sh
./run.sh
```

## Required Setup

### Environment Variables (.env)
- `OPENAI_API_KEY` - OpenAI API key for GPT-4o

### Google Tasks API Setup
1. Go to Google Cloud Console
2. Create a new project or select existing
3. Enable Google Tasks API
4. Create OAuth 2.0 Client ID (Desktop app)
5. Download credentials.json to project root
6. First run will open browser for OAuth authorization

## Architecture

```
main.py                          # Entry point with macOS LoadingWindow (PyObjC)
src/
├── task_generator.py            # Core logic: text → Google Task using OpenAI
├── google_tasks_client.py       # Google Tasks API client
├── prompt_converter.py          # Converts prompts.txt → prompts.json
├── prompts.txt                  # System/User prompts for GPT-4o
```

### Data Flow

1. `main.py` receives text input, shows loading window
2. `task_generator.py` calls GPT-4o with structured output (`GoogleTask` Pydantic model)
3. Response is parsed and sent to Google Tasks API
4. Task created in user's default task list

### Key Dependencies

- `openai` - GPT-4o API with Pydantic structured output
- `google-api-python-client` - Google Tasks API
- `google-auth-oauthlib` - OAuth 2.0 authentication
- `pydantic` - Structured output schema (`GoogleTask`)
- `pyobjc` - macOS native UI (Foundation, AppKit)
- `langid` - Language detection for Korean/English
