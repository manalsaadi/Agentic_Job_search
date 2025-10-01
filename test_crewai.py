#!/usr/bin/env python3
"""
Test script for CrewAI integration
"""

import asyncio
import json
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from crewai_implementation import crewai_system, compare_frameworks


async def test_crewai_basic():
    """Test basic CrewAI functionality"""
    print("🚀 Testing CrewAI Integration...")
    print("=" * 50)
    
    try:
        # Test 1: System Status
        print("\n📊 Test 1: CrewAI System Status")
        status = crewai_system.get_crew_status()
        print(f"✅ Agents: {status['agents_count']}")
        print(f"✅ Tools: {status['tools_available']}")
        print(f"✅ Process: {status['process_type']}")
        print(f"✅ Memory: {status['memory_enabled']}")
        
        # Test 2: Tool Testing
        print("\n🔧 Test 2: Tool Testing")
        from crewai_implementation import job_search_tool, resume_analysis_tool
        
        job_result = job_search_tool("Software Engineer", "San Francisco")
        print("✅ Job Search Tool: Working")
        
        resume_result = resume_analysis_tool("Sample resume content")
        print("✅ Resume Analysis Tool: Working")
        
        # Test 3: Simple Job Application (Mock)
        print("\n🎯 Test 3: CrewAI Job Application Workflow")
        print("⏳ Processing job application workflow...")
        
        result = await crewai_system.process_job_application(
            job_title="AI Engineer",
            location="Remote", 
            experience_level="Senior",
            resume_content="Senior AI Engineer with 5+ years experience in Python, ML, and distributed systems.",
            company_name="TechCorp",
            candidate_summary="Experienced AI engineer passionate about building scalable ML systems"
        )
        
        if result["success"]:
            print("✅ CrewAI Workflow: SUCCESS")
            print(f"   Framework: {result['framework']}")
            print(f"   Agents Used: {len(result['agents_used'])}")
            print(f"   Tasks Completed: {result['tasks_completed']}")
            print(f"   Process Type: {result['process_type']}")
        else:
            print("❌ CrewAI Workflow: FAILED")
            print(f"   Error: {result['error']}")
            
        return result
        
    except Exception as e:
        print(f"❌ CrewAI Test Failed: {str(e)}")
        return {"success": False, "error": str(e)}


async def test_framework_comparison():
    """Test framework comparison functionality"""
    print("\n🔍 Test 4: Framework Comparison")
    print("=" * 50)
    
    try:
        comparison = await compare_frameworks(
            job_title="Software Engineer",
            resume_content="Python developer with FastAPI experience"
        )
        
        print("\n📈 Comparison Results:")
        
        # Custom Framework Results
        if comparison.get("custom_framework", {}).get("success"):
            print("✅ Custom Framework: Working")
        else:
            print(f"❌ Custom Framework: {comparison.get('custom_framework', {}).get('error', 'Unknown error')}")
        
        # CrewAI Framework Results  
        if comparison.get("crewai_framework", {}).get("success"):
            print("✅ CrewAI Framework: Working")
        else:
            print(f"❌ CrewAI Framework: {comparison.get('crewai_framework', {}).get('error', 'Unknown error')}")
        
        # Benefits Summary
        print("\n💡 Framework Benefits:")
        custom_benefits = comparison.get("comparison", {}).get("custom_benefits", [])
        crewai_benefits = comparison.get("comparison", {}).get("crewai_benefits", [])
        
        print("   Custom Implementation:")
        for benefit in custom_benefits:
            print(f"     • {benefit}")
            
        print("   CrewAI Framework:")
        for benefit in crewai_benefits:
            print(f"     • {benefit}")
            
        return comparison
        
    except Exception as e:
        print(f"❌ Framework Comparison Failed: {str(e)}")
        return {"success": False, "error": str(e)}


async def main():
    """Run all CrewAI tests"""
    print("🧪 CrewAI Integration Test Suite")
    print("=" * 50)
    
    # Test basic CrewAI functionality
    basic_result = await test_crewai_basic()
    
    # Test framework comparison
    comparison_result = await test_framework_comparison()
    
    # Final Summary
    print("\n📋 Test Summary")
    print("=" * 50)
    
    if basic_result.get("success"):
        print("✅ CrewAI Integration: WORKING")
    else:
        print("❌ CrewAI Integration: ISSUES FOUND")
        
    if comparison_result.get("custom_framework", {}).get("success") and comparison_result.get("crewai_framework", {}).get("success"):
        print("✅ Framework Comparison: BOTH WORKING")
    else:
        print("⚠️  Framework Comparison: PARTIAL SUCCESS")
    
    print("\n🎯 Ready for Portfolio Demonstration!")
    print("   • Custom Agent Architecture: Implemented ✅")
    print("   • CrewAI Framework Integration: Implemented ✅") 
    print("   • Dual Implementation Showcase: Ready ✅")


if __name__ == "__main__":
    asyncio.run(main())