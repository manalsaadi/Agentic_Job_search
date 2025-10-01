# 🆓 Free Gemini API Setup Guide

## 🎯 Why Google Gemini?

Your AI job market tool uses **Google Gemini** instead of OpenAI because:
- ✅ **Completely FREE** - Up to 1 million tokens per day
- ✅ **No credit card required** 
- ✅ **Powerful AI capabilities** - Similar to GPT-4
- ✅ **Fast response times** 
- ✅ **Easy to set up**

---

## 📝 Step 1: Get Your Free Gemini API Key

### 1. Visit Google AI Studio
Go to: **https://makersuite.google.com/app/apikey**

### 2. Sign in with Google Account
- Use your regular Gmail account
- No special requirements needed

### 3. Create API Key
- Click **"Create API Key"**
- Choose **"Create API key in new project"** (recommended)
- Copy the API key (starts with "AIza...")

### 4. Keep Your Key Safe
```bash
# Your key looks like this:
AIzaSyDh1234567890abcdefghijklmnopqrstuvwx
```

⚠️ **Important**: Don't share this key publicly!

---

## ⚙️ Step 2: Configure Your Project

### 1. Open your `.env` file
In your project folder: `c:\Users\manal\Coding\project2\.env`

### 2. Add your Gemini API key
```bash
# Replace 'your_gemini_api_key_here' with your actual key
GEMINI_API_KEY=AIzaSyDh1234567890abcdefghijklmnopqrstuvwx
```

### 3. Save the file
That's it! Your system is already configured to use Gemini.

---

## 🧪 Step 3: Test Your Setup

### 1. Run the test
```bash
cd c:\Users\manal\Coding\project2
conda activate project2_env
python test_refactored.py
```

### 2. Expected output
```
🧪 Testing Refactored System
========================================
✅ All imports successful
✅ Job agent: job_intelligence  
✅ Resume agent: resume_optimizer
✅ Cover letter agent: cover_letter
✅ ATS agent: ats_optimizer
✅ All tests passed!
```

### 3. Start the web server
```bash
python main.py
```

You should see:
```
INFO: Started server process
INFO: Uvicorn running on http://127.0.0.1:8000
```

---

## 🌐 Step 4: Try the Web Interface

### 1. Open your browser
Go to: **http://127.0.0.1:8000**

### 2. Check the API documentation
Go to: **http://127.0.0.1:8000/docs**

### 3. Test an endpoint
Try: **http://127.0.0.1:8000/health**

---

## 🔧 Your Current Configuration

Your system is already set up with these optimal settings:

```bash
# Primary AI Provider
PRIMARY_LLM_PROVIDER=gemini
DEFAULT_LLM_MODEL=gemini-1.5-flash

# Fallback System
ENABLE_LLM_FALLBACK=true
# If Gemini fails, automatically tries HuggingFace

# Performance Settings  
DEFAULT_MAX_TOKENS=2000
LLM_TIMEOUT=30
LLM_RETRY_ATTEMPTS=3
```

---

## ✅ What You Get for FREE

### 📊 **Gemini 1.5 Flash Limits**
- **Daily quota**: 1 million tokens
- **Rate limit**: 1,000 requests per minute
- **Context window**: 1M tokens
- **Cost**: $0.00 (completely free!)

### 📈 **Real Usage Examples**
- **Resume analysis**: ~500 tokens
- **Cover letter generation**: ~800 tokens
- **Job market analysis**: ~1,200 tokens
- **Daily capacity**: ~1,000 complete job applications!

---

## 🚨 Troubleshooting

### Problem: "Gemini API key not found"
**Solution**: Check your `.env` file has the correct key:
```bash
GEMINI_API_KEY=AIzaSy...
```

### Problem: "API quota exceeded" 
**Solution**: You've used your daily 1M tokens. Wait until tomorrow or:
```bash
# Enable HuggingFace fallback (also free!)
ENABLE_LLM_FALLBACK=true
HUGGINGFACE_API_KEY=your_hf_token
```

### Problem: "Invalid API key"
**Solution**: 
1. Check the key is copied correctly
2. Make sure no extra spaces
3. Generate a new key if needed

### Problem: Tests fail with import errors
**Solution**: Install required packages:
```bash
conda activate project2_env
pip install google-generativeai
pip install -r requirements.txt
```

---

## 🎉 Success Checklist

✅ **Got Gemini API key** from Google AI Studio  
✅ **Added key to `.env` file**  
✅ **Tests pass** (7/7 tests successful)  
✅ **Web server starts** without errors  
✅ **API endpoints work** (check /health)  

---

## 🚀 Next Steps

Now that your free Gemini AI is working:

1. **Upload a resume** → Get ATS analysis
2. **Search for jobs** → Get market insights  
3. **Generate cover letters** → Get personalized content
4. **Optimize applications** → Get better results

All powered by **free Google Gemini AI**! 🎯

---

## 💡 Pro Tips

### 1. **Monitor your usage**
- Check Google AI Studio dashboard for token usage
- You get 1M tokens daily (resets every 24 hours)

### 2. **Optimize for efficiency**
- The tool automatically manages token usage
- Uses efficient prompts to maximize your daily quota

### 3. **Backup option**  
- HuggingFace is configured as automatic fallback
- Get a free HF token at: https://huggingface.co/settings/tokens

### 4. **Stay within limits**
- ~1,000 job applications per day possible
- Each analysis uses ~500-1,200 tokens
- System automatically tracks and optimizes usage

**Your AI job search assistant is ready! 🤖✨**