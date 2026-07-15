#It takes an image as input, extracts its visual features, and returns a structured JSON object describing the item.
import json, os, time
#PIL opens image files
from PIL import Image
#io handles image bytes in memory
import io
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
#converts image to text format so we can send it to Groq API
import base64

#to securely access your GROQ_API_KEY
load_dotenv()

# cache file — stores results of already analyzed photos
CACHE_FILE = "data/wardrobe_cache.json"

def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r") as f:
            return json.load(f)
    return {}

def save_cache(cache):
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f)

#defines a function that takes an image file and returns a dictionary with clothing details
def analyze_photo(image_file) -> dict:
    # check cache first — no API call if already analyzed
    cache = load_cache()
    filename = image_file.name if hasattr(image_file, 'name') else str(image_file)

    if filename in cache:
        print(f"Using cached result for {filename}")
        return cache[filename]

    img = Image.open(image_file).convert("RGB")
    #saves the image into memory(not disk) as jpeg bytes.
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG")
    img_bytes = buffer.getvalue()
    #converts image bytes into text
    img_b64 = base64.b64encode(img_bytes).decode("utf-8")

    #two parts:-
    #text instruction telling Groq what to do
    #actual image as base64(text)
    message = HumanMessage(content=[
        {"type": "text", "text": """Look at this clothing item.
Return ONLY this JSON, nothing else:
{
  "type": "top or bottom or dress or shoes or accessory",
  "color": "main color name",
  "hex": "#hexcode",
  "style": "casual or formal or ethnic or sporty",
  "description": "one line description"
}"""},
        {"type": "image_url",
         "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}
    ])

    #uses Groq's vision-capable model.sends the message with image and you get back a response
    vision_llm = ChatGroq(model="meta-llama/llama-4-scout-17b-16e-instruct")
    result = vision_llm.invoke([message])

    #convert json string to python dictionary
    text = result.content.strip()
    # remove markdown backticks if model added them
    text = text.replace("```json", "").replace("```", "").strip()

    # sometimes model returns a list instead of dict - fix it
    parsed = json.loads(text)
    if isinstance(parsed, list):
        parsed = parsed[0]

    # save to cache so same photo is never analyzed again
    cache[filename] = parsed
    save_cache(cache)
    print(f"Analyzed and cached: {filename}")

    # wait 2 seconds between photos to avoid rate limit
    time.sleep(2)

    return parsed