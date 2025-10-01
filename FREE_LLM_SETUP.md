# Free LLM Configuration Guide

## 🆓 Get Your Free API Keys

### 1. Google Gemini (Recommended - Most Generous Free Tier)

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your API key

**Free Tier**: 15 requests/minute, 1 million tokens/day
**Models**: gemini-1.5-flash (fast), gemini-1.5-pro (advanced)

### 2. Anthropic Claude (Good Alternative)

1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Create an account
3. Navigate to "API Keys"
4. Generate a new API key

**Free Tier**: $5 credit monthly
**Models**: claude-3-haiku-20240307 (fast), claude-3-sonnet-20240229 (balanced)

### 3. Hugging Face (Backup Option)

1. Go to [Hugging Face](https://huggingface.co/)
2. Create an account
3. Go to Settings > Access Tokens
4. Create a new token

**Free Tier**: Good for open-source models
**Models**: Various including Llama, Mistral, CodeLlama

## 🔧 Configuration

Create a `.env` file in your project root:

```env
# Google Gemini (Primary - Recommended)
GEMINI_API_KEY=your_gemini_api_key_here

# Anthropic Claude (Alternative)
CLAUDE_API_KEY=your_claude_api_key_here

# HuggingFace (Backup)
HUGGINGFACE_API_KEY=your_hf_token_here

# LLM Configuration
PRIMARY_LLM_PROVIDER=gemini
DEFAULT_LLM_MODEL=gemini-1.5-flash
DEFAULT_MAX_TOKENS=2000
ENABLE_LLM_FALLBACK=true
```

## 🚀 Quick Setup

1. **Install dependencies**:
   ```bash
   pip install google-generativeai anthropic huggingface-hub
   ```

2. **Set your API key** (choose one):
   ```bash
   # Option 1: Gemini (Recommended)
   export GEMINI_API_KEY="your_key_here"
   
   # Option 2: Claude
   export CLAUDE_API_KEY="your_key_here"
   
   # Option 3: HuggingFace
   export HUGGINGFACE_API_KEY="your_token_here"
   ```

3. **Test the system**:
   ```bash
   python enhanced_agent_demo.py
   ```

## 📊 Provider Comparison

| Provider | Free Tier | Speed | Quality | Setup Difficulty |
|----------|-----------|-------|---------|------------------|
| **Gemini** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Claude** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **HuggingFace** | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |

## 🔄 Automatic Fallback

The system automatically tries providers in this order:
1. **Primary provider** (configured in settings)
2. **Secondary providers** (as fallback)
3. **Error handling** with graceful degradation

## ✅ Benefits of This Approach

- **No OpenAI costs**: Complete free operation
- **High reliability**: Multiple provider fallback
- **Great performance**: Gemini rivals GPT-4 quality
- **Easy switching**: Change providers anytime
- **Generous limits**: Much higher than most free tiers

## 🎯 Recommended Setup

For best results, get API keys for **both Gemini and Claude**:

1. **Gemini** as primary (best free tier)
2. **Claude** as fallback (excellent quality)

This gives you:
- ~1 million tokens/day from Gemini
- Additional capacity from Claude
- Automatic switching if one is down

## 🔧 Advanced Configuration

You can customize the LLM behavior in `config/settings.py`:

```python
# Prefer Gemini Flash for speed
DEFAULT_LLM_MODEL = "gemini-1.5-flash"

# Or prefer Gemini Pro for quality
DEFAULT_LLM_MODEL = "gemini-1.5-pro"

# Adjust token limits
DEFAULT_MAX_TOKENS = 2000

# Enable/disable fallback
ENABLE_LLM_FALLBACK = True
```