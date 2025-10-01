# AI Multi-Agent Job Market Intelligence System

This workspace contains a complete AI multi-agent system focused on job market intelligence and application optimization.

## 🎯 Project Overview
An intelligent system enhanced with **MCP (Model Context Protocol)** that helps job seekers by:
- **Scraping job data** from multiple platforms with premium MCP-enhanced APIs
- **Optimizing resumes** with AI-powered keyword analysis and advanced ATS compatibility
- **Generating personalized cover letters** with automated company research via MCP
- **Analyzing job market trends** with real-time data through MCP tools
- **Using external tools** via MCP for enhanced intelligence and automation

## 🏗️ Project Structure
```
├── agents/                 # MCP-Enhanced AI Agent implementations
│   ├── job_intelligence/   # Job market analysis agent (MCP-enabled)
│   ├── resume_optimizer/   # Resume tailoring agent (MCP-enhanced)
│   ├── cover_letter/       # Cover letter generation agent (MCP-powered)
│   └── ats_optimizer/      # ATS optimization agent (MCP-integrated)
├── scrapers/              # Web scraping modules + MCP integration
│   ├── linkedin/          # LinkedIn integration (MCP-enhanced)
│   ├── indeed/            # Indeed scraper (MCP-powered)
│   ├── glassdoor/         # Glassdoor integration (MCP-enabled)
│   └── wellfound/         # Wellfound scraper (MCP-enhanced)
├── mcp/                   # Model Context Protocol integration
│   ├── client.py          # MCP client and enhanced agent base
│   ├── server.py          # MCP server implementation
│   └── README.md          # MCP configuration and usage guide
├── models/                # Pydantic data models (MCP-aware)
├── utils/                 # Utility functions (logging, file processing)
├── config/                # Configuration management
├── tests/                 # Test suite (including MCP tests)
├── main.py               # FastAPI web server (MCP-integrated)
├── cli_demo.py           # Command-line demo
├── mcp_demo.py           # MCP capabilities demonstration
├── simple_demo.py        # Simple system overview
└── requirements.txt      # Python dependencies (including MCP)
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Environment
```bash
cp .env.example .env
# Edit .env with your API keys (especially OPENAI_API_KEY)
```

### 3. Run Demo (No API keys needed)
```bash
python cli_demo.py
```

### 4. Start Web Server
```bash
python main.py
```
Then visit http://localhost:8000 for the API documentation.

## 🤖 MCP-Enhanced AI Agents

### 1. Job Intelligence Agent (MCP-Enhanced)
- Aggregates jobs from multiple sources + premium MCP APIs
- Real-time market trends via MCP tools
- Advanced salary insights through MCP servers
- AI-powered job requirement extraction
- Enhanced career recommendations with live data

### 2. Resume Optimizer Agent (MCP-Enhanced)
- Extracts text from PDF/DOCX/TXT files
- Advanced ATS analysis via MCP tools
- AI-powered keyword optimization
- Skills gap analysis through MCP
- Format validation and enhancement

### 3. Cover Letter Agent (MCP-Enhanced)
- Automated company research via MCP
- Personalized content generation
- Professional tone optimization
- Follow-up strategy recommendations
- Industry-specific customization

### 4. ATS Optimizer Agent (MCP-Enhanced)
- Advanced ATS compatibility analysis
- MCP-powered format optimization
- Real-time industry standards checking
- Enhanced keyword density analysis
- Premium optimization recommendations

## 🌐 MCP-Enhanced API Endpoints

### Core Endpoints
- `GET /` - Health check and system status
- `POST /analyze-job-market` - Job market analysis (MCP-enhanced)
- `POST /optimize-resume` - Resume optimization with MCP tools
- `POST /generate-cover-letter` - Cover letter generation with company research
- `POST /optimize-ats` - ATS compatibility analysis (MCP-powered)
- `GET /health` - Detailed system and MCP health check

### MCP-Specific Endpoints
- `GET /mcp/tools` - List all available MCP tools
- `POST /mcp/call-tool` - Direct MCP tool invocation
- `GET /mcp/servers` - MCP server status and management

## Progress Checklist
- [x] Project Requirements Clarified
- [x] Project Structure Created
- [x] Core Dependencies Defined
- [x] Agent Framework Implemented
- [x] Scraping Modules Built (Indeed functional, others stubbed)
- [x] AI Models Integrated (OpenAI GPT)
- [x] Testing Suite Added
- [x] Documentation Complete
- [x] FastAPI Web Server Created
- [x] CLI Demo Created
- [x] File Processing Utilities
- [x] Configuration Management
- [x] Logging System
- [x] Data Models (Pydantic)

## 🔧 Configuration Required

### Required

### Optional (for enhanced features)
- `LINKEDIN_API_KEY` - LinkedIn job data
- `INDEED_API_KEY` - Indeed premium features  
- `GLASSDOOR_API_KEY` - Glassdoor company data

## 🧪 Testing
```bash
pytest tests/ -v
```

## 📈 Next Steps
1. Configure OpenAI API key for full AI functionality
2. Implement production-ready LinkedIn/Glassdoor scrapers
3. Add database persistence for job data
4. Create web frontend interface
5. Deploy to cloud platform
6. Add user authentication and job tracking