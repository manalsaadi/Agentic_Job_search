#!/usr/bin/env python3
"""
Cleanup Script - Remove unnecessary files from the project
"""

import os
import shutil
from pathlib import Path

# Files and directories to remove
UNNECESSARY_FILES = [
    # Demo files (no longer needed)
    "cli_demo.py",
    "simple_demo.py", 
    "simple_modular_demo.py",
    "enhanced_agent_demo.py",
    "free_llm_demo.py",
    "mcp_demo.py",
    "minimal_agentic_demo.py",
    "functionality_proof.py",
    
    # Old/simplified versions
    "main_simplified.py",
    "utils/file_processor_simple.py",
    "utils/free_llm_client_gemini.py",
    
    # Unnecessary test files (keep test_refactored.py)
    "test_simplified.py",
    "test_full_functionality.py",
    "test_environment.py",
    
    # Setup files (after setup is complete)
    "setup.bat",
    "setup_environment.py", 
    "quick_start.bat",
    "requirements-minimal.txt",
    
    # Duplicate core directory (functionality moved to agents)
    "core/",
    
    # MCP directory (not being used in current implementation)
    "mcp/",
    
    # Documentation that's outdated
    "DEPENDENCIES.md",
    "ENHANCEMENT_SUMMARY.md", 
    "REFACTORING_SUMMARY.md",
    "REQUIREMENTS_UPDATE.md",
    "SETUP_COMPLETE.md",
    "AGENTIC_PATTERNS.md",
    "DESIGN_SYSTEM.md",
    "VISUAL_FLOWS.md",
    
    # Data directory if empty
    "data/",
    
    # Python cache directories
    "__pycache__/",
    "**/__pycache__/",
]

# Files to keep (important ones)
KEEP_FILES = [
    "main.py",
    "test_refactored.py",
    "requirements.txt",
    "README.md",
    "DOCUMENTATION_INDEX.md",  # Keep as main documentation
    ".env",
    ".env.example",
    "agents/",
    "models/", 
    "utils/",
    "config/",
    "scrapers/",
    "tests/",
    ".github/"
]

def cleanup_project():
    """Remove unnecessary files from the project"""
    project_root = Path(__file__).parent
    removed_files = []
    kept_files = []
    errors = []
    
    print("🧹 Starting project cleanup...")
    print("=" * 50)
    
    for file_pattern in UNNECESSARY_FILES:
        file_path = project_root / file_pattern
        
        try:
            if file_path.exists():
                if file_path.is_dir():
                    shutil.rmtree(file_path)
                    removed_files.append(f"📁 {file_pattern}/")
                    print(f"✅ Removed directory: {file_pattern}/")
                else:
                    file_path.unlink()
                    removed_files.append(f"📄 {file_pattern}")
                    print(f"✅ Removed file: {file_pattern}")
            else:
                print(f"⚠️  Not found: {file_pattern}")
                
        except Exception as e:
            error_msg = f"❌ Error removing {file_pattern}: {str(e)}"
            errors.append(error_msg)
            print(error_msg)
    
    # Clean up __pycache__ directories recursively
    for pycache in project_root.rglob("__pycache__"):
        try:
            shutil.rmtree(pycache)
            removed_files.append(f"📁 {pycache.relative_to(project_root)}")
            print(f"✅ Removed cache: {pycache.relative_to(project_root)}")
        except Exception as e:
            error_msg = f"❌ Error removing cache {pycache}: {str(e)}"
            errors.append(error_msg)
            print(error_msg)
    
    # Show summary
    print("\n" + "=" * 50)
    print("📊 CLEANUP SUMMARY")
    print("=" * 50)
    print(f"📄 Files/directories removed: {len(removed_files)}")
    print(f"❌ Errors encountered: {len(errors)}")
    
    if removed_files:
        print(f"\n✅ REMOVED ({len(removed_files)} items):")
        for item in removed_files[:10]:  # Show first 10
            print(f"  {item}")
        if len(removed_files) > 10:
            print(f"  ... and {len(removed_files) - 10} more items")
    
    if errors:
        print(f"\n❌ ERRORS ({len(errors)}):")
        for error in errors:
            print(f"  {error}")
    
    # Show what's kept
    remaining_items = []
    for item in project_root.iterdir():
        if item.name not in ['.git', '__pycache__']:
            remaining_items.append(item.name)
    
    print(f"\n📂 REMAINING PROJECT STRUCTURE:")
    for item in sorted(remaining_items):
        item_path = project_root / item
        if item_path.is_dir():
            print(f"  📁 {item}/")
        else:
            print(f"  📄 {item}")
    
    print(f"\n🎉 Cleanup completed! Project is now streamlined.")
    print(f"📊 Total remaining items: {len(remaining_items)}")
    
    return len(removed_files), len(errors)

if __name__ == "__main__":
    try:
        removed_count, error_count = cleanup_project()
        
        if error_count == 0:
            print("\n✅ All cleanup operations completed successfully!")
        else:
            print(f"\n⚠️  Cleanup completed with {error_count} errors.")
            
    except Exception as e:
        print(f"\n❌ Cleanup script failed: {str(e)}")
        exit(1)