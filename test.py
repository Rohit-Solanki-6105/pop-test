# import requests
# import base64
# import time
# from gradio_client import Client, handle_file
# from huggingface_hub import InferenceClient


# HEADERS = {
#     "Authorization": f"Bearer {HF_TOKEN}",
#     "Content-Type": "application/json"
# }

# ROUTER = "https://router.huggingface.co/hf-inference/models"


# # ---------------------------
# # IMAGE (FLUX)
# # ---------------------------
# def generate_image(prompt):
#     print("🖼 Generating image...")

#     url = "https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell"

#     payload = {
#         "inputs": prompt,
#         "parameters": {
#             "num_inference_steps": 4
#         }
#     }

#     r = requests.post(url, headers=HEADERS, json=payload, timeout=90)

#     if r.status_code != 200:
#         raise Exception(r.text)

#     # 🔑 FLUX RETURNS RAW IMAGE BYTES (NOT JSON)
#     with open("output_image.png", "wb") as f:
#         f.write(r.content)

#     return "✅ Image saved as output_image.png"


# # ---------------------------
# # CODE (QWEN)
# # ---------------------------

# def generate_web_code(prompt):
#     print(f"💻 Generating web code for: {prompt}")

#     try:
#         client = InferenceClient(token=HF_TOKEN)
#         model = "meta-llama/Meta-Llama-3-8B-Instruct"

#         messages = [
#             {
#                 "role": "system",
#                 "content": (
#                     "You are a frontend developer. "
#                     "Output ONLY valid HTML and CSS. "
#                     "Do NOT include explanations, markdown, or comments."
#                 )
#             },
#             {"role": "user", "content": prompt}
#         ]

#         result = client.chat_completion(
#             model=model,
#             messages=messages,
#             temperature=0.2,
#             max_tokens=1000
#         )

#         # Robust content extraction
#         if "content" in result:
#             html_code = result["content"]
#         elif "choices" in result and len(result["choices"]) > 0:
#             html_code = result["choices"][0]["message"]["content"]
#         else:
#             return f"❌ Error: Unexpected response format: {result}"

#         # Save to file
#         with open("round2_web.html", "w", encoding="utf-8") as f:
#             f.write(html_code.strip())

#         return "✅ Code Round Success! Saved as 'round2_web.html'"

#     except Exception as e:
#         return f"❌ Error: {str(e)}"
    
# # ---------------------------
# # VIDEO (WAN 2.1)
# # ---------------------------
# import shutil
# import os
# def generate_video(image_path, prompt):
#     """
#     Converts a generated image into a video using Stable Video Diffusion.
#     image_path: Path to the .png/.jpg from Round 1
#     prompt: The user's description (used for logging/metadata)
#     """
#     print(f"🎥 Animating your image (ETA: 60-90s)...")
    
#     # The stable 2026 endpoint
#     SPACE_URL = "https://multimodalart-stable-video-diffusion.hf.space/" 
    
#     try:
#         # Initialize client with your HF_TOKEN
#         client = Client(SPACE_URL, token=HF_TOKEN)

#         # Trigger the animation
#         # We pass minimal arguments to avoid 'unexpected keyword' errors
#         result = client.predict(
#             image=handle_file(image_path),
#             seed=0,
#             randomize_seed=True,
#             api_name="/video"
#         )

#         # --- TUPLE UNPACKING LOGIC ---
#         # Result format: ({'video': 'path/to/vid.mp4', 'subtitles': None}, 12345678)
        
#         # 1. Get the dictionary from the first element of the tuple
#         if isinstance(result, (tuple, list)):
#             data_dict = result[0]
#         else:
#             data_dict = result

#         # 2. Extract the actual string path from the 'video' key
#         if isinstance(data_dict, dict) and 'video' in data_dict:
#             real_path = data_dict['video']
#         else:
#             # Emergency fallback: if it's already a string, use it
#             real_path = str(data_dict)

#         # 3. Final verification and save
#         if os.path.exists(real_path):
#             shutil.copy(real_path, "round3_video.mp4")
#             return "✅ Video Round Success! Saved as 'round3_video.mp4'"
#         else:
#             return f"❌ Error: File path {real_path} not found on system."

#     except Exception as e:
#         # Catching queue timeouts or API changes
#         return f"❌ Video Failed: {str(e)}"
    
# # ONE-TIME EVENT RUN
# # ---------------------------
# if __name__ == "__main__":
#     try:
#         # success
#         # print(generate_image(
#         #     "A futuristic digital art illustration of Surat city in 2050, neon skyline"
#         # ))

#         # time.sleep(2)

#         # success
#         # print(generate_web_code(
#         #     "A sleek dark-mode profile card with neon borders and hover animation"
#         # ))

#         # time.sleep(2)
#         image_path = "output_image.png"
#         print(generate_video(
#             image_path,
#             "A cinematic drone shot of a futuristic university campus at sunset"
#         ))

#     except Exception as e:
#         print("❌ EVENT FAILED:", e)
