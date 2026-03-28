import os
import re
import ssl
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, LLM

load_dotenv()

# We use a lower temperature (0.3) for precision in technical drawing prompts.
ssl._create_default_https_context = ssl._create_unverified_context

prompt_llm = LLM(
    model="groq/llama-3.1-8b-instant", # Using the 8B model to save your 70B quota
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.3
)

def generate_visual_prompts(patent_text):
    """
    Analyzes the patent text and generates 3 specific prompts for AI image generators.
    """
    
    visual_architect = Agent(
        role='Patent Illustrator & Technical Prompt Engineer',
        goal='Create 3 highly detailed, black-and-white technical drawing prompts.',
        backstory=(
            "You are an expert at translating complex engineering text into visual prompts "
            "for DALL-E 3 and Midjourney. You focus on 'Patent Style' aesthetics: "
            "clean lines, white backgrounds, and technical labels."
        ),
        llm=prompt_llm,
        allow_delegation=False
    )

    prompt_generation_task = Task(
        description=(
            f"Analyze this patent text and generate 3 distinct image prompts for the figures.\n\n"
            f"TEXT: {patent_text[:4000]}... (truncated for token limit)\n\n"
            "REQUIREMENTS FOR PROMPTS:\n"
            "1. FIGURE 1: System Architecture Diagram (Show MCU, sensors, and power rails).\n"
            "2. FIGURE 2: Operational Workflow (Flowchart of data collection to alert).\n"
            "3. FIGURE 3: Data Fusion Logic (Show how cardiac and thermal data merge).\n"
            "STYLE: Professional patent drawing, black and white, line art, technical schematic."
        ),
        expected_output="Three detailed AI image prompts formatted as a list.",
        agent=visual_architect
    )

    crew = Crew(agents=[visual_architect], tasks=[prompt_generation_task], verbose=False)
    
    print("--- Extracting Visual Logic from Patent ---")
    result = str(crew.kickoff())
    return result

if __name__ == "__main__":
    test_text = "The system uses an ARM Cortex-M4F with a 16-bit ADC to monitor ECG sensors."
    prompts = generate_visual_prompts(test_text)
    
    with open("Image_Prompts.txt", "w") as f:
        f.write(prompts)
    
    print("\n--- SUCCESS: Image_Prompts.txt generated ---")
    print(prompts)