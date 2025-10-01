"""
Test the new CrewAI-focused structure
"""

def test_structure():
    print("🏗️  Testing New Project Structure")
    print("=" * 50)
    
    # Test 1: CrewAI Tools
    print("\n🔧 Testing CrewAI Tools...")
    try:
        from frameworks.crewai.tools.job_tools import (
            job_search_tool,
            resume_analysis_tool,
            company_research_tool,
            salary_research_tool
        )
        print("✅ All CrewAI tools imported successfully")
        
        # Test tool functionality
        result = job_search_tool.func("AI Engineer", "Remote")
        print("✅ Job search tool working")
        
    except ImportError as e:
        print(f"❌ CrewAI tools import error: {e}")
        print("💡 Need to install CrewAI: pip install crewai")
    except Exception as e:
        print(f"❌ Tool test error: {e}")
    
    # Test 2: CrewAI Agents  
    print("\n👥 Testing CrewAI Agents...")
    try:
        from frameworks.crewai.agents.job_agents import (
            create_job_researcher,
            create_resume_optimizer,
            create_cover_letter_specialist,
            create_application_strategist
        )
        print("✅ All CrewAI agent creators imported")
        
    except ImportError as e:
        print(f"❌ CrewAI agents import error: {e}")
    
    # Test 3: CrewAI Tasks
    print("\n📋 Testing CrewAI Tasks...")
    try:
        from frameworks.crewai.tasks.job_tasks import (
            create_job_research_task,
            create_resume_optimization_task,
            create_cover_letter_task,
            create_application_strategy_task
        )
        print("✅ All CrewAI task creators imported")
        
    except ImportError as e:
        print(f"❌ CrewAI tasks import error: {e}")
    
    # Test 4: CrewAI Crews
    print("\n🎯 Testing CrewAI Crews...")
    try:
        from frameworks.crewai.crews.job_crew import JobApplicationCrew
        print("✅ CrewAI crew class imported")
        
    except ImportError as e:
        print(f"❌ CrewAI crews import error: {e}")
    
    # Test 5: Custom Framework (moved)
    print("\n🛠️  Testing Custom Framework...")
    try:
        from frameworks.custom.agents.job_intelligence.agent import JobIntelligenceAgent
        from frameworks.custom.agents.resume_optimizer.agent import ResumeOptimizerAgent
        print("✅ Custom agents imported from new location")
        
    except ImportError as e:
        print(f"❌ Custom agents import error: {e}")
        print("💡 Custom agents may need path updates")
    
    # Test 6: Main Server
    print("\n🌐 Testing CrewAI Server...")
    try:
        from main_crewai import app
        print("✅ CrewAI FastAPI server ready")
        
    except ImportError as e:
        print(f"❌ Server import error: {e}")
    
    print("\n" + "=" * 50)
    print("📊 Project Structure Status:")
    print("   📁 frameworks/crewai/    - ✅ CrewAI implementation")
    print("   📁 frameworks/custom/   - ⚠️  Custom implementation (may need path fixes)")
    print("   📄 main_crewai.py      - ✅ CrewAI-focused server")
    print("   📄 Original main.py     - 🔄 Original server (still available)")
    
    print("\n🎯 Next Steps:")
    print("   1. Install CrewAI: pip install crewai")
    print("   2. Fix custom agent imports if needed")
    print("   3. Test CrewAI server: python main_crewai.py")
    print("   4. Access docs at: http://localhost:8000/docs")


def show_project_structure():
    """Show the new organized project structure"""
    print("\n📁 New Project Structure:")
    print("""
project2/
├── frameworks/                    # 🎯 MAIN FOCUS
│   ├── crewai/                   # 🚀 CrewAI Implementation
│   │   ├── __init__.py          # Main CrewAI module
│   │   ├── agents/              # AI Agents
│   │   │   └── job_agents.py    # Job-focused agents
│   │   ├── tasks/               # Task definitions
│   │   │   └── job_tasks.py     # Job workflow tasks
│   │   ├── tools/               # Custom tools
│   │   │   └── job_tools.py     # Job market tools
│   │   └── crews/               # Agent coordination
│   │       └── job_crew.py      # Main job crew
│   └── custom/                   # 🛠️ Custom Implementation
│       └── agents/              # Your original agents (moved)
├── models/                       # 📋 Data models (shared)
├── utils/                        # 🔧 Utilities (shared)  
├── config/                       # ⚙️ Configuration (shared)
├── main_crewai.py               # 🌐 CrewAI-focused server
├── main.py                       # 🌐 Original server
└── tests/                        # 🧪 Test suite
""")
    print("🎉 Clean separation: CrewAI vs Custom implementations!")


if __name__ == "__main__":
    test_structure()
    show_project_structure()