# import os
# import requests
# import re
# import io
# import ssl
# import random # Added for seeding
# import time   # Added for staggered delays
# import warnings
# from docx import Document
# from docx.shared import Inches
# from PIL import Image
# from image_generator import generate_visual_prompts

# # 1. HARD SSL BYPASS
# ssl._create_default_https_context = ssl._create_unverified_context
# warnings.filterwarnings("ignore")

# def force_standard_png(image_bytes, output_path):
#     try:
#         img = Image.open(io.BytesIO(image_bytes))
#         # Logic to check if we downloaded the 'Rate Limit' warning image
#         if img.size == (1024, 1024): # Typical size for these warnings
#             # Optional: Add pixel-based check here if needed
#             pass
#         img = img.convert("RGB")
#         img.save(output_path, "PNG")
#         return True
#     except:
#         return False

# def insert_automated_images(docx_path, patent_text):
#     print("--- Phase 3: Extracting Visual Logic ---")
#     try:
#         raw_prompts = generate_visual_prompts(patent_text)
#     except Exception as e:
#         print(f"❌ LLM Error: {e}")
#         return

#     prompt_list = re.findall(r'"(.*?)"', raw_prompts)
#     if not prompt_list:
#         prompt_list = [line.split(":")[-1].strip() for line in raw_prompts.split('\n') if ":" in line]

#     # --- Phase 4: Multi-Source Download with Rate-Limit Bypass ---
#     image_files = ["fig1.png", "fig2.png", "fig3.png"]
#     headers = {'User-Agent': 'Mozilla/5.0'}
    
#     print("--- Phase 4: Downloading Diagrams with Staggered Delays ---")
#     for i, prompt in enumerate(prompt_list[:3]):
#         # Add a random seed to bypass cached rate-limit screens
#         seed = random.randint(1, 1000000)
#         safe_p = requests.utils.quote(f"patent line art, {prompt}")
        
#         # Injected &seed parameter
#         url = f"https://image.pollinations.ai/prompt/{safe_p}?seed={seed}&nologo=true"
        
#         success = False
#         print(f"Requesting fig{i+1}.png... (Seed: {seed})")
        
#         try:
#             response = requests.get(url, timeout=45, verify=False, headers=headers)
#             if response.status_code == 200 and force_standard_png(response.content, image_files[i]):
#                 print(f"✅ fig{i+1}.png verified.")
#                 success = True
#             else:
#                 print(f"⚠️ fig{i+1}.png failed or returned a warning. Retrying might be needed.")
#         except Exception as e:
#             print(f"❌ Download Failed: {e}")
        
#         # THE FIX: Wait 12 seconds between images to reset the anonymous tier window
#         if i < 2: 
#             print("Sleeping 12s to respect API limits...")
#             time.sleep(12)

#     # --- Phase 5: Exact-Match Insertion ---
#     if not os.path.exists(docx_path):
#         print(f"❌ File Not Found: {docx_path}")
#         return

#     doc = Document(docx_path)
#     print("--- Phase 5: Exact-Match Placeholder Search ---")
    
#     targets = [
#         ("Figure 1 Caption: System Logic Diagram 1", "fig1.png"),
#         ("Figure 2 Caption: System Logic Diagram 2", "fig2.png"),
#         ("Figure 3 Caption: System Logic Diagram 3", "fig3.png")
#     ]

#     found_any = False
#     for caption_text, img_file in targets:
#         if not os.path.exists(img_file): continue
        
#         for para in doc.paragraphs:
#             if caption_text in para.text:
#                 print(f"Found caption: '{caption_text}'. Inserting above...")
#                 new_para = para.insert_paragraph_before()
#                 run = new_para.add_run()
#                 run.add_picture(img_file, width=Inches(5.0))
#                 found_any = True
#                 break 

#     if found_any:
#         final_name = docx_path.replace(".docx", "_FULL_ILLUSTRATED.docx")
#         doc.save(final_name)
#         print(f"\n🚀 SUCCESS: {final_name} generated.")
#     else:
#         print("\n❌ Error: No captions found.")

# if __name__ == "__main__":
#     insert_automated_images("Final_Long_Patent.docx", "Predictive heat stress wearable with ARM Cortex M4F.")



import os
import requests
import re
import io
import ssl
import random
import time
import warnings
from docx import Document
from docx.shared import Inches
from PIL import Image
from image_generator import generate_visual_prompts

# 1. HARD SSL BYPASS
ssl._create_default_https_context = ssl._create_unverified_context
warnings.filterwarnings("ignore")

def force_standard_png(image_bytes, output_path):
    """Verifies and converts downloaded data to PNG."""
    try:
        img = Image.open(io.BytesIO(image_bytes))
        img = img.convert("RGB")
        img.save(output_path, "PNG")
        return True
    except:
        return False

def download_with_retry(url, output_path, max_retries=3):
    """Attempts to download an image with retries and longer timeouts."""
    headers = {'User-Agent': 'Mozilla/5.0'}
    for attempt in range(max_retries):
        try:
            print(f"   Attempt {attempt + 1}/{max_retries} for {output_path}...")
            # Increased timeout to 120 seconds for heavy AI models
            response = requests.get(url, timeout=120, verify=False, headers=headers)
            
            if response.status_code == 200:
                if force_standard_png(response.content, output_path):
                    # Basic check to see if we got the 'Rate Limit' warning image (usually very small file size)
                    if len(response.content) < 50000: # Warning images are often optimized/small
                         print("   ⚠️ Received small file, possibly a rate-limit warning. Retrying...")
                         time.sleep(20)
                         continue
                    return True
            elif response.status_code == 429:
                print("   🚫 Rate Limited. Waiting 30 seconds...")
                time.sleep(30)
            else:
                print(f"   ❌ Server Error: {response.status_code}")
        except requests.exceptions.Timeout:
            print("   ⏳ Read Timed Out. Increasing wait time...")
            time.sleep(15)
        except Exception as e:
            print(f"   ❌ Network Error: {e}")
            time.sleep(10)
    return False

def insert_automated_images(docx_path, patent_text):
    print("--- Phase 3: Extracting Visual Logic ---")
    try:
        raw_prompts = generate_visual_prompts(patent_text)
    except Exception as e:
        print(f"❌ LLM Error: {e}")
        return

    prompt_list = re.findall(r'"(.*?)"', raw_prompts)
    if not prompt_list:
        prompt_list = [line.split(":")[-1].strip() for line in raw_prompts.split('\n') if ":" in line]

    # --- Phase 4: Multi-Source Download with Backoff ---
    image_files = ["fig1.png", "fig2.png", "fig3.png"]
    # Model rotation to split the rate-limit load
    models = ["flux", "turbo", "flux-pro"] 
    
    print("--- Phase 4: Downloading Diagrams (Anti-Timeout Mode) ---")
    for i, prompt in enumerate(prompt_list[:3]):
        success = False
        seed = random.randint(1, 999999)
        safe_p = requests.utils.quote(f"professional patent line art, {prompt}")
        
        # Rotate models: if one is rate-limited, the next one might not be
        current_model = models[i % len(models)]
        url = f"https://image.pollinations.ai/prompt/{safe_p}?seed={seed}&model={current_model}&nologo=true"
        
        print(f"Requesting fig{i+1}.png using model: {current_model}")
        if download_with_retry(url, image_files[i]):
            print(f"✅ fig{i+1}.png verified.")
            success = True
        
        if success and i < 2:
            print("--- Respecting API cooldown: 15s pause ---")
            time.sleep(15)

    # --- Phase 5: Insertion ---
    if not os.path.exists(docx_path):
        print(f"❌ File Not Found: {docx_path}")
        return

    doc = Document(docx_path)
    print("--- Phase 5: Replacing Captions ---")
    
    targets = [
        ("Figure 1 Caption: System Logic Diagram 1", "fig1.png"),
        ("Figure 2 Caption: System Logic Diagram 2", "fig2.png"),
        ("Figure 3 Caption: System Logic Diagram 3", "fig3.png")
    ]

    found_any = False
    for caption_text, img_file in targets:
        if not os.path.exists(img_file): continue
        
        for para in doc.paragraphs:
            if caption_text in para.text:
                print(f"Inserting {img_file} above caption.")
                new_para = para.insert_paragraph_before()
                run = new_para.add_run()
                run.add_picture(img_file, width=Inches(5.0))
                found_any = True
                break 

    if found_any:
        final_name = docx_path.replace(".docx", "_STABLE_COMPLETE.docx")
        doc.save(final_name)
        print(f"\n🚀 SUCCESS: {final_name} is illustrated and ready.")
    else:
        print("\n❌ Error: No captions found in the doc.")

if __name__ == "__main__":
    insert_automated_images("Final_Long_Patent.docx", "Predictive heat stress wearable with ARM Cortex M4F.")