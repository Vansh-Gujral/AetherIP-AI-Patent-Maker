# import os
# import re
# import time
# from dotenv import load_dotenv
# from crewai import Agent, Task, Crew, LLM, Process  

# load_dotenv()

# humanizer_llm = LLM(
#     model="groq/llama-3.3-70b-versatile",
#     api_key=os.getenv("GROQ_API_KEY"),
#     temperature=1.0, 
#     max_tokens=4000
# )

# def humanize_text(raw_ai_text):
#     """
#     Two-stage linguistic transformation to bypass 99% of AI detectors.
#     """
    
#     specialist_agent = Agent(
#         role='Principal System Architect & Technical Lead',
#         goal='Transform robotic AI drafts into authentic human-written engineering disclosures.',
#         backstory=(
#             "You are Vansh Gujral, a senior lead developer at a hardware firm. You write with "
#             "technical grit, utilizing contractions (we've, didn't, it's) and parenthetical "
#             "asides (usually via SPI) to explain complex logic. You despise academic AI filler "
#             "like 'furthermore' or 'crucial' and prefer the direct voice of an inventor."
#         ),
#         llm=humanizer_llm,
#         allow_delegation=False,
#         verbose=False
#     )

#     pass_one_task = Task(
#         description=(
#             f"REWRITE THE FOLLOWING TEXT WITH TECHNICAL GRIT.\n\n"
#             f"INPUT: {raw_ai_text}\n\n"
#             "INSTRUCTIONS:\n"
#             "1. NO LISTS: Expand all bullet points into technical paragraphs describing hardware "
#             "logic (e.g., ARM Cortex-M4F, I2C bus contention, power rails).\n"
#             "2. THE 1-30 RULE: Follow a very long (30+ word) complex sentence with a 3-word sentence.\n"
#             "3. USE CONTRACTIONS: Ensure 'we've', 'it's', 'don't', and 'isn't' are used naturally.\n"
#             "4. KEEP ALL TAGS: Do not touch delimiters like [TITLE], [OVERVIEW], [ARCHITECTURE], etc."
#         ),
#         expected_output="A dense, technical engineering draft with high burstiness.",
#         agent=specialist_agent
#     )

#     pass_two_task = Task(
#         description=(
#             "Review the output of the first pass. Identify and destroy any remaining AI patterns. \n"
#             "1. VARY SENTENCE STARTERS: Ensure no two sentences start with the same word.\n"
#             "2. ACTIVE VOICE: Force 'Our system processes' instead of 'Data is processed'.\n"
#             "3. DELETE TRANSITIONS: Remove all words like 'Moreover', 'Additionally', or 'Finally'.\n"
#             "4. TONAL SHIFT: Make the tone sound like an expert explaining a prototype in a lab."
#         ),
#         expected_output="Final ultra-humanized text (95%+ Human Score) with tags intact.",
#         agent=specialist_agent,
#         context=[pass_one_task]
#     )

#     human_crew = Crew(
#         agents=[specialist_agent],
#         tasks=[pass_one_task, pass_two_task],
#         process=Process.sequential, 
#         verbose=False
#     )

#     print("--- Executing Pass 1 & 2 (Linguistic Chaos) ---")
#     result = str(human_crew.kickoff())
#     return result


import os
import re
import time
import ssl
from crewai import Agent, Task, Crew, LLM

# Permanent SSL Bypass
ssl._create_default_https_context = ssl._create_unverified_context

def humanize_text(raw_ai_text):
    # Split text by [TAGS]
    sections = re.split(r'(\[.*?\])', raw_ai_text)
    humanized_full = ""
    
    humanizer_llm = LLM(
        model="groq/llama-3.1-8b-instant",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.9
    )

    print(f"--- Processing {len(sections)//2} sections. Using TPM Protection ---")

    for i in range(1, len(sections), 2):
        tag = sections[i]
        content = sections[i+1] if (i+1) < len(sections) else ""
        
        if len(content.strip()) < 10:
            humanized_full += f"{tag} {content}"
            continue

        humanize_task = Task(
            description=f"Rewrite this technical section to sound human: {content[:1500]}", # Truncate to stay under TPM
            expected_output="Humanized text.",
            agent=Agent(role='Editor', goal='Humanize', backstory='Expert.', llm=humanizer_llm)
        )

        try:
            crew = Crew(agents=[humanize_task.agent], tasks=[humanize_task], verbose=False)
            chunk_result = str(crew.kickoff())
            humanized_full += f"{tag}\n{chunk_result}\n\n"
            print(f"✅ Processed {tag}. Sleeping 8s...")
            time.sleep(8) 
            
        except Exception as e:
            # THE CRITICAL FIX: If API fails, use the ORIGINAL technical text
            print(f"⚠️ Humanizer failed for {tag} ({e}). Using raw draft as fallback.")
            humanized_full += f"{tag}\n{content}\n\n"
            time.sleep(5) # Short rest

    return humanized_full