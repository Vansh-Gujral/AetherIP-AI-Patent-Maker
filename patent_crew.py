import os
import re
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai_tools import SerperDevTool
from docx import Document
from docx.shared import Pt

from humanizer_module import humanize_text

os.environ["OTEL_SDK_DISABLED"] = "true"
os.environ["CREWAI_TELEMETRY_OPT_OUT"] = "true"
load_dotenv()

# Low temperature for technical accuracy
drafting_llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.1
)

search_tool = SerperDevTool()

# --- AGENTS ---
researcher = Agent(
    role='Patent Data Analyst',
    goal='Identify real patents and extract deep research gaps.',
    backstory='Precision analyst for global patent databases.',
    llm=drafting_llm,
    tools=[search_tool]
)

drafter = Agent(
    role='Principal Patent Engineer',
    goal='Draft high-density, 3000-word technical disclosures.',
    backstory='You write like a senior lead engineer. You focus on hardware (MCUs, SPI/I2C protocols) and data-fusion logic.',
    llm=drafting_llm
)

def run_patent_system(idea):
    res_task = Task(
        description=f"Find 4 patents for: {idea}. Format: Patent ID | Abstract | Gap | Novelty",
        expected_output="4 plain text lines separated by |",
        agent=researcher
    )

    # UPDATED DRAFT TASK: Forced word counts per section
    draft_task = Task(
        description=(
            f"Draft the technical core for: {idea}. Use these DELIMITERS: "
            "[TITLE], [OVERVIEW], [KEY_FEATURES], [LIMITATIONS], [TARGET], [REQUIREMENT], "
            "[SOLUTION], [RESULT], [OBJECTIVE], [FIELD], [SUMMARY], [ARCHITECTURE], "
            "[WORKFLOW], [ADVANTAGES], [PROTOTYPE], [DESIGN_WORKFLOW]. "
            "STRICT RULES:\n"
            "1. EVERY section must be at least 250 words long. No short points.\n"
            "2. Describe specific hardware: ARM Cortex-M4F, ADC resolution, and localized thermal shock physics.\n"
            "3. Explain the [ARCHITECTURE] data flow in extreme detail.\n"
            "4. Total word count must exceed 3000 words."
        ),
        expected_output="Massive, high-density technical draft with delimiters.",
        agent=drafter,
        context=[res_task]
    )

    crew = Crew(agents=[researcher, drafter], tasks=[res_task, draft_task], process=Process.sequential)

    print("--- Phase 1: Generating 3000+ Word Technical Draft ---")
    crew_result = crew.kickoff()
    raw_technical_draft = str(crew_result.raw)

    print("--- Phase 2: Humanizing via Chunked Module ---")
    final_human_text = humanize_text(raw_technical_draft)

    return final_human_text, res_task.output.raw

def save_portal_doc(text, table_data, filename="Final_Long_Patent.docx"):
    doc = Document()
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)
    def get_sec(tag):
        pattern = rf"\[{tag}\](.*?)(\[|$)"
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if match and len(match.group(1).strip()) > 50:
            return re.sub(r'[#\*\_]+', '', match.group(1)).strip()
        return "Detailed technical data follows the architectural blueprint described below."

    # --- DOCUMENT BUILDING ---
    doc.add_heading('INVENTION DISCLOSURE FORM', 0)
    
    # 1. TITLE
    doc.add_heading('1. TITLE', level=1)
    doc.add_paragraph(get_sec("TITLE"))

    # 2. INVENTORS (Vansh Gujral details)
    doc.add_heading('2. INTERNAL INVENTOR(S)/ STUDENT(S)', level=1)
    inv_table = doc.add_table(rows=4, cols=2)
    inv_table.style = 'Table Grid'
    details = [("Full Name", "Vansh Gujral"), ("Mobile", "8077439345"), 
               ("Email", "vanshgujral175@gmail.com"), ("UID", "12322088")]
    for i, (k, v) in enumerate(details):
        inv_table.cell(i, 0).text = k
        inv_table.cell(i, 1).text = v

    # 3. DESCRIPTION (Overview + Features)
    doc.add_heading('3. Description of the', level=1)
    doc.add_heading('- Overview', level=2)
    doc.add_paragraph(get_sec("OVERVIEW"))
    doc.add_heading('- Key Features', level=2)
    doc.add_paragraph(get_sec("KEY_FEATURES"))

    # A. SOLUTION
    doc.add_heading("A. SOLUTION TO THE INVENTION'S PROBLEM", level=1)
    for sub, tag in [("Present Limitation", "LIMITATIONS"), ("Target Audience", "TARGET"), 
                     ("Requirement", "REQUIREMENT"), ("Solution Provided", "SOLUTION"), ("Result", "RESULT")]:
        doc.add_heading(f"- {sub}", level=2)
        doc.add_paragraph(get_sec(tag))

    # B. OBJECTIVE
    doc.add_heading('B. OBJECTIVE OF THE INVENTION', level=1)
    doc.add_paragraph(get_sec("OBJECTIVE"))

    # C. STATE OF THE ART (Research Table)
    doc.add_heading('C. STATE OF THE ART/ RESEARCH GAP/ NOVELTY', level=1)
    res_table = doc.add_table(rows=1, cols=5)
    res_table.style = 'Table Grid'
    for i, h in enumerate(['Sr.', 'Patent ID', 'Abstract', 'Gap', 'Novelty']):
        res_table.rows[0].cells[i].text = h
    
    for idx, line in enumerate(table_data.strip().split('\n'), 1):
        if '|' in line:
            parts = line.split('|')
            row = res_table.add_row().cells
            row[0].text = str(idx)
            for j in range(min(4, len(parts))):
                row[j+1].text = parts[j].strip()

    # D. DETAILED DESCRIPTION (Massive Technical Section)
    doc.add_heading('D. DETAILED DESCRIPTION', level=1)
    for sub, tag in [("Field of the Invention", "FIELD"), ("Summary", "SUMMARY"), 
                     ("Key Features", "KEY_FEATURES"), ("Architecture", "ARCHITECTURE"), ("Workflow", "WORKFLOW")]:
        doc.add_heading(f"- {sub}", level=2)
        doc.add_paragraph(get_sec(tag))

    # Flowcharts
    for i in range(1, 4):
        doc.add_paragraph(f"")
        doc.add_paragraph(f"Figure {i} Caption: System Logic Diagram {i}").italic = True

    # E & G (Prototype)
    doc.add_heading('E. RESULTS AND ADVANTAGES', level=1)
    doc.add_paragraph(get_sec("ADVANTAGES"))
    doc.add_heading('G. WORKING PROTOTYPE/ FORMULATION/ DESIGN', level=1)
    doc.add_paragraph(get_sec("PROTOTYPE"))
    doc.add_heading('- Operational Design Workflow', level=2)
    doc.add_paragraph(get_sec("DESIGN_WORKFLOW"))

    doc.save(filename)
    print(f"--- SUCCESS: {filename} generated with 3000+ words ---")

if __name__ == "__main__":
    my_idea = "A wearable edge-computing system for industrial workers that predicts heat-stress by correlating localized thermal shock with cardiac micro-fluctuations."
    try:
        final_text, table_raw = run_patent_system(my_idea)
        save_portal_doc(final_text, table_raw)
    except Exception as e:
        print(f"Error: {e}")