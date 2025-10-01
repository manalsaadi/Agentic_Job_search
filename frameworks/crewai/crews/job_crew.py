import os
import time # Added for exponential backoff delay
import asyncio
from dotenv import load_dotenv
from crewai import Agent, Crew, Process, Task, LLM 
from litellm import completion 

# Load environment variables (assumes GOOGLE_API_KEY is in your .env file)
load_dotenv()

# --- Retry Configuration ---
MAX_RETRIES = 5
INITIAL_DELAY = 2  # seconds

# --- 1. LLM CONFIGURATION (Key Explicitly Passed via llm_config) ---

# Get API Key (Ensuring it is loaded into the process environment)
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    print("Warning: GOOGLE_API_KEY environment variable not set. LiteLLM will likely fail.") 

# Define the full LiteLLM configuration dictionary for CrewAI's LLM wrapper
LITELLM_CONFIG_PARAMS = {
    "model": "gemini/gemini-2.5-flash", # LiteLLM syntax with provider prefix
    "api_key": GOOGLE_API_KEY,         # ✅ Explicitly passing the API key here
}

# ✅ CRITICAL FIX: Create the CrewAI LLM object using the 'llm_config' parameter
# This ensures all LiteLLM-specific settings (model, api_key) are passed correctly
# as a dictionary to the underlying LiteLLM library.
try:
    gemini_llm = LLM(
        model=LITELLM_CONFIG_PARAMS["model"], # <-- FIX 1: Explicitly pass the model name here
        llm_config=LITELLM_CONFIG_PARAMS 
    )
    print("\n✅ Successfully created CrewAI LLM object for Gemini (API key explicitly passed via llm_config).")
except Exception as e:
    print(f"\n❌ Error creating CrewAI LLM object: {e}. Check CrewAI/LiteLLM versions.")
    # Use a placeholder if instantiation fails
    gemini_llm = None 
    

# --- 2. MOCK FUNCTIONS (Simulating External Imports) ---
# These mock the functions imported from job_agents.py and job_tasks.py

def create_job_researcher(llm):
    """Mocks the job researcher agent creation."""
    return Agent(
        role="Job Market Researcher",
        goal="Find relevant job postings and key skill requirements.",
        backstory="A meticulous internet searcher who synthesizes job data.",
        llm=llm, # <-- ✅ Correctly uses the LLM object
        verbose=True,
        allow_delegation=False,
    )

def create_resume_optimizer(llm):
    """Mocks the resume optimizer agent creation."""
    return Agent(
        role="Resume Optimization Specialist",
        goal="Tailor the candidate's resume to the target job description.",
        backstory="An ATS expert who transforms resumes for maximum impact.",
        llm=llm, # <-- ✅ Correctly uses the LLM object
        verbose=True,
    )

def create_cover_letter_specialist(llm):
    """Mocks the cover letter agent creation."""
    return Agent(
        role="Cover Letter Specialist",
        goal="Write a compelling cover letter customized for the company and role.",
        backstory="A creative writer skilled in professional persuasion.",
        llm=llm, # <-- ✅ Correctly uses the LLM object
        verbose=True,
    )

def create_application_strategist(llm):
    """Mocks the application strategist agent creation."""
    return Agent(
        role="Application Strategist",
        goal="Develop a step-by-step plan for submitting the application.",
        backstory="A strategic planner who ensures every step of the process is optimized.",
        llm=llm, # <-- ✅ Correctly uses the LLM object
        verbose=True,
    )

def create_job_research_task():
    return Task(description="Research the top 5 requirements for a job_title at company_name in location.", expected_output="A summary report of key requirements and salary range.")
def create_resume_optimization_task():
    return Task(description="Optimize resume_content based on the job research report.", expected_output="The optimized resume text.")
def create_cover_letter_task():
    return Task(description="Draft a cover letter using the optimized resume and job research.", expected_output="The final cover letter text.")
def create_application_strategy_task():
    return Task(description="Generate an application strategy plan.", expected_output="A 5-step plan for application submission.")


# --- 3. CREW IMPLEMENTATION (Corrected) ---

class JobApplicationCrew:
    """Main CrewAI crew for complete job application workflow"""
    
    def __init__(self):
        """Initialize the job application crew with agents and tasks"""
        self.gemini_llm = gemini_llm # Store the CrewAI LLM object
        self.setup_agents()
        self.setup_tasks()
        self.setup_crew()
    
    def setup_agents(self):
        """Create all specialized agents, passing the LLM object"""
        self.job_researcher = create_job_researcher(llm=self.gemini_llm)
        self.resume_optimizer = create_resume_optimizer(llm=self.gemini_llm)
        self.cover_letter_specialist = create_cover_letter_specialist(llm=self.gemini_llm)
        self.application_strategist = create_application_strategist(llm=self.gemini_llm)
        
    def setup_tasks(self):
        """Create all workflow tasks"""
        self.job_research_task = create_job_research_task()
        self.resume_optimization_task = create_resume_optimization_task()
        self.cover_letter_task = create_cover_letter_task()
        self.application_strategy_task = create_application_strategy_task()
        
        # Assign agents to tasks
        self.job_research_task.agent = self.job_researcher
        self.resume_optimization_task.agent = self.resume_optimizer 
        self.cover_letter_task.agent = self.cover_letter_specialist
        self.application_strategy_task.agent = self.application_strategist
    
    def setup_crew(self):
        """Create the coordinated crew"""
        self.crew = Crew(
            agents=[
                self.job_researcher,
                self.resume_optimizer,
                self.cover_letter_specialist,
                self.application_strategist
            ],
            tasks=[
                self.job_research_task,
                self.resume_optimization_task,
                self.cover_letter_task,
                self.application_strategy_task
            ],
            process=Process.sequential, 
            verbose=True, # <-- FIX 2: Changed from integer (2) to boolean (True)
            cache=True, 
            max_rpm=10 
        )
    
    # Updated to be synchronous for simpler testing environment
    def process_application(self, **inputs):
        """Process a complete job application workflow with retries for API failures."""
        if not self.gemini_llm:
             return {"success": False, "error": "LLM failed to initialize."}
             
        # --- Retry Logic Added ---
        for attempt in range(MAX_RETRIES):
            try:
                # Execute the full crew workflow
                print(f"\nStarting Crew Kickoff (Attempt {attempt + 1}/{MAX_RETRIES})...", flush=True)
                result = self.crew.kickoff(inputs=inputs)
                
                return {
                    "success": True,
                    "framework": "CrewAI",
                    "result": str(result),
                    "inputs_processed": inputs
                }
                
            except Exception as e:
                error_str = str(e)
                # Check for recoverable API errors (e.g., 503 Service Unavailable)
                if "503 Service Unavailable" in error_str or "Model is overloaded" in error_str:
                    if attempt < MAX_RETRIES - 1:
                        delay = INITIAL_DELAY * (2 ** attempt)
                        # ✅ Added flush=True to ensure immediate console output
                        print(f"⏳ API Overloaded (503). Pausing for {delay:.2f} seconds before retry...", flush=True)
                        time.sleep(delay)
                        continue # continue to the next attempt
                    else:
                        # If this was the last attempt, return the final error
                        final_error_message = f"❌ Failed after {MAX_RETRIES} attempts. Final Error: API Overloaded (503). See traceback below for details."
                        print(f"\n{final_error_message}", flush=True)
                        return {
                            "success": False,
                            "error": final_error_message,
                            "framework": "CrewAI"
                        }
                else:
                    # Non-recoverable error (e.g., config error, BadRequest)
                    return {
                        "success": False,
                        "error": str(e),
                        "framework": "CrewAI"
                    }
        # Fallback return (should only be reached if loop finished without success)
        return {"success": False, "error": f"Exhausted all {MAX_RETRIES} attempts without a final result."}


# Global crew instance
job_application_crew = JobApplicationCrew()


# --- 4. TESTING THE CREW ---
# The previous raw LiteLLM test is not needed, as the CrewAI test below confirms
# the correct setup. If GOOGLE_API_KEY is not set, this will fail gracefully.

# Define sample inputs
inputs = {
    "job_title": "Senior Data Scientist",
    "location": "New York, NY",
    "experience_level": "5+ years",
    "resume_content": "Experienced machine learning engineer with 4 years in Python and cloud technologies.",
    "company_name": "TechCorp Solutions",
    "candidate_summary": "Highly motivated individual seeking challenging ML role.",
    "additional_requirements": "Must highlight expertise in PyTorch and distributed computing."
}

# Run the crew
print("-" * 50)
print("Running Job Application Crew with Gemini 2.5 Flash...")
print("-" * 50)

# Note: In a real-world async environment, you would use await, 
# but for a simple script, we call the sync method or use a wrapper.
# Since the original error involved an `asyncio.to_thread` call, 
# we'll use a direct synchronous call here for simplicity.
final_result = job_application_crew.process_application(**inputs)

print("\n\n--- FINAL WORKFLOW RESULT ---")
if final_result['success']:
    print("STATUS: SUCCESS")
    print("Output:")
    print(final_result['result'])
else:
    print("STATUS: FAILED")
    print("Error Details:")
    print(final_result['error'])
print("-" * 50)
