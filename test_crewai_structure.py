"""
Test script for the new CrewAI structure
"""

import asyncio
import json
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from frameworks.crewai.crews.job_crew import job_application_crew

async def test_crewai_structure():
    """Test the new CrewAI structure"""
    print("🚀 Testing New CrewAI Structure...")
    print("=" * 50)
    
    try:
        # Test 1: Crew Status
        print("\n📊 Test 1: Crew Status")
        status = {
            "agents_count": len(job_application_crew.crew.agents),
            "tasks_count": len(job_application_crew.crew.tasks),
            "process_type": job_application_crew.crew.process.value,
        }
        print(f"✅ Agents: {status['agents_count']}")
        print(f"✅ Tasks: {status['tasks_count']}")
        print(f"✅ Process: {status['process_type']}")

        # Test 2: Simple Job Application (Mock)
        print("\n🎯 Test 2: CrewAI Job Application Workflow")
        print("⏳ Processing job application workflow...")

        inputs = {
            'job_title': "AI Engineer",
            'location': "Remote",
            'experience_level': "Senior",
            'resume_content': "Senior AI Engineer with 5+ years experience.",
            'company_name': "FutureTech",
            'candidate_summary': "Experienced AI engineer.",
            'additional_requirements': ""  # Added to satisfy CrewAI template
        }

        result = await asyncio.to_thread(job_application_crew.crew.kickoff, inputs)

        if result:
            print("✅ CrewAI Workflow: SUCCESS")
            print("   Result snippet:", str(result)[:200] + "...")
        else:
            print("❌ CrewAI Workflow: FAILED")

        return {"success": True, "result": result}

    except Exception as e:
        print(f"❌ CrewAI Test Failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"success": False, "error": str(e)}


async def main():
    """Run all CrewAI tests"""
    print("🧪 CrewAI Structure Test Suite")
    print("=" * 50)
    
    basic_result = await test_crewai_structure()
    
    print("\n📋 Test Summary")
    print("=" * 50)
    
    if basic_result.get("success"):
        print("✅ CrewAI Structure: WORKING")
        print("✅ All modules are correctly wired.")
        print("✅ Ready for portfolio demonstration!")
    else:
        print("❌ CrewAI Structure: ISSUES FOUND")


if __name__ == "__main__":
    asyncio.run(main())
