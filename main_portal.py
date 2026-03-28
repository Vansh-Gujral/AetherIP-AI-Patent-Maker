import time
import os
from patent_crew import run_patent_system, save_portal_doc
from doc_illustrator import insert_automated_images

def execute_full_patent_workflow(idea):
    print("\n🚀 STEP 1 & 2: Research, Drafting, and Humanizing...")
    try:
        # This now uses the 'fallback' logic so it won't return 'pending verification'
        final_text, table_data = run_patent_system(idea)
    except Exception as e:
        print(f"❌ Error in drafting: {e}")
        return

    print("\n🚀 STEP 3: Saving Initial Document...")
    temp_filename = "Portal_Draft.docx"
    save_portal_doc(final_text, table_data, temp_filename)

    # THE FIX: Wait 60 seconds to reset your Groq TPM limit before Phase 4
    print("\n⏳ COOLING DOWN: Waiting 60s for API quota reset...")
    time.sleep(60)

    print("\n🚀 STEP 4 & 5: Generating AI Diagrams and Finalizing...")
    try:
        insert_automated_images(temp_filename, final_text)
    except Exception as e:
        print(f"❌ Image Step Failed: {e}")

    print("\n✅ PIPELINE COMPLETE.")

if __name__ == "__main__":
    idea = "Wearable edge-computing for industrial heat-stress prediction."
    execute_full_patent_workflow(idea)