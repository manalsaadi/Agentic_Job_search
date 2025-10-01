# 🆓 AI Job Market Intelligence & Application Optimization System

A comprehensive multi-agent system implementing advanced **Agentic Design Patterns** that helps job seekers optimize their applications through market intelligence and personalized content generation.

## 🎉 **100% FREE AI** - Powered by Google Gemini
- ✅ **No OpenAI subscription needed**
- ✅ **Free Google Gemini API** (1M tokens/day)
- ✅ **No credit card required**
- ✅ **Full AI capabilities** for job search optimization

## 🤖 Advanced Agentic Architecture

This system implements industry-leading agentic design patterns including:
- **Multi-Agent Coordination** with task orchestration
- **Memory Management** with persistent state
- **Error Handling & Recovery** with resilient execution
- **Performance Monitoring** with real-time analytics
- **Capability-Based Discovery** with dynamic routing
- **Model Context Protocol (MCP)** integration

## 🎯 Features

### Job Market Intelligence
- **Multi-platform Job Scraping**: LinkedIn, Indeed, Glassdoor, Wellfound integration
- **Real-time Market Analysis**: Track trending skills, salary ranges, company insights
- **Intelligent Job Matching**: AI-powered job recommendation engine

### Application Optimization
- **Smart Resume Tailoring**: Automatically highlight relevant keywords for each role
- **Personalized Cover Letters**: Generate compelling, role-specific cover letters
- **ATS Optimization**: Ensure maximum compatibility with Applicant Tracking Systems

## 🏗️ Enhanced Agentic Architecture

The system implements a sophisticated multi-agent architecture with:

### Core AI Agents
1. **JobIntelligenceAgent** - Market research and job data aggregation
2. **ResumeOptimizerAgent** - CV tailoring and keyword optimization  
3. **CoverLetterAgent** - Personalized cover letter generation
4. **ATSOptimizerAgent** - ATS compatibility analysis and fixes

### Agentic System Components
- **AgentCoordinator** - Orchestrates multi-agent workflows
- **AgentMemoryManager** - Persistent memory and context management
- **ErrorHandler** - Resilient execution with automatic recovery
- **PerformanceMonitor** - Real-time analytics and metrics
- **MCPClient** - External tool integration via Model Context Protocol

## 🚀 Quick Start

### 🆓 Free Setup (No Credit Card Needed!)

1. **Get Free Gemini API Key**
   - Visit: https://makersuite.google.com/app/apikey
   - Sign in with Google account
   - Click "Create API Key"
   - Copy your key (starts with "AIza...")

2. **Install Dependencies**
   ```bash
   conda activate project2_env
   pip install -r requirements.txt
   ```

3. **Configure Environment**
   ```bash
   # Edit .env file and add your free Gemini key:
   GEMINI_API_KEY=your_gemini_key_here
   ```

4. **Test & Run**
   ```bash
   python test_refactored.py   # Verify everything works
   python main.py             # Start web server at http://127.0.0.1:8000
   ```

📖 **Detailed Setup Guide**: See `GEMINI_SETUP.md` for complete instructions

### Advanced Agentic Features
- **Agent Coordination**: Multi-step workflows with dependency management
- **Memory Persistence**: Agents maintain context across sessions
- **Error Recovery**: Automatic retry and fallback mechanisms
- **Performance Analytics**: Real-time monitoring and optimization
- **MCP Integration**: Access to external tools and premium APIs

## 📁 Project Structure

```
├── agents/                 # AI Agent implementations
│   ├── job_intelligence/   # Job market analysis agent
│   ├── resume_optimizer/   # Resume tailoring agent
│   ├── cover_letter/       # Cover letter generation agent
│   └── ats_optimizer/      # ATS optimization agent
├── scrapers/              # Web scraping modules
│   ├── linkedin/          # LinkedIn integration
│   ├── indeed/            # Indeed scraper
│   ├── glassdoor/         # Glassdoor integration
│   └── wellfound/         # Wellfound (AngelList) scraper
├── models/                # Data models and schemas
├── utils/                 # Utility functions
├── config/                # Configuration files
├── data/                  # Data storage
├── tests/                 # Test suite
└── docs/                  # Documentation
```

## 🔧 Configuration

Create a `.env` file with the following variables:

```env

# Job Board APIs (optional)
LINKEDIN_API_KEY=your_linkedin_key
INDEED_API_KEY=your_indeed_key
GLASSDOOR_API_KEY=your_glassdoor_key

# Database
DATABASE_URL=sqlite:///job_intelligence.db

# Scraping Settings
SCRAPING_DELAY=2
MAX_CONCURRENT_REQUESTS=5
```

## 📊 Usage Examples

### Job Market Analysis
```python
from agents.job_intelligence import JobIntelligenceAgent

agent = JobIntelligenceAgent()
market_data = agent.analyze_market("Software Engineer", "San Francisco")
print(f"Average salary: ${market_data.avg_salary}")
```

### Resume Optimization
```python
from agents.resume_optimizer import ResumeOptimizerAgent

optimizer = ResumeOptimizerAgent()
optimized_resume = optimizer.tailor_resume(
    resume_path="my_resume.pdf",
    job_description="Senior Python Developer position..."
)
```

## 🧪 Testing

Run the test suite:
```bash
pytest tests/ -v
```

## 📈 Roadmap

- [ ] Advanced ML models for better job matching
- [ ] Integration with more job boards
- [ ] Real-time salary negotiations insights
- [ ] Interview preparation assistance
- [ ] Performance analytics dashboard

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

## 🆘 Support

For questions and support, please open an issue or contact the development team.