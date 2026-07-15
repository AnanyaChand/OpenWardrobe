#to handle converted text
import os, json
from dotenv import load_dotenv
from langchain_groq import ChatGroq
load_dotenv()

#sets up Groq LLM. same model as vision node but this handles text only — no images
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)

#auto outfit generation — no locked item
#takes wardrobe + occasion + vibe + RAG rules → picks best combo
def generate_outfit(wardrobe, occasion, vibe, rules):
    prompt = f"""You are a strict fashion stylist.
IMPORTANT RULES YOU MUST FOLLOW:
- For weddings: ONLY pair ethnic tops with ethnic bottoms. NEVER with cargo pants or jeans.
- If you see a full ethnic dress or lehenga in wardrobe, treat it as complete - no bottom needed.
- Cargo pants ONLY for casual occasions.
- Follow all fashion rules strictly.

Wardrobe: {json.dumps(wardrobe)}
Occasion: {occasion}
Vibe: {vibe}
Fashion rules: {rules}

Pick the BEST outfit combination from the wardrobe.
Return ONLY this JSON, nothing else:
{{
  "top": {{copy the exact item dict from wardrobe}},
  "bottom": {{copy the exact item dict from wardrobe}},
  "shoes": {{copy the exact item dict from wardrobe or null}},
  "score": 8,
  "reason": "one sentence why this outfit works"
}}"""

    result = llm.invoke(prompt)
    text = result.content.strip()
    text = text.replace("```json","").replace("```","").strip()
    return json.loads(text)

#locked item outfit generation
#user locks one item → agent builds rest around it
#if something missing from wardrobe → marks as missing for shopping links
def generate_outfit_for_locked_item(wardrobe, locked_item, occasion, vibe, rules):
    locked_type = locked_item["type"]

    # filter remaining wardrobe excluding the locked item type
    remaining = [i for i in wardrobe if i["type"] != locked_type]
    tops = [i for i in remaining if i["type"] == "top"]
    bottoms = [i for i in remaining if i["type"] == "bottom"]
    shoes = [i for i in remaining if i["type"] == "shoes"]

    prompt = f"""You are a fashion stylist.
The user has locked this item and MUST wear it: {json.dumps(locked_item)}
Occasion: {occasion}, Vibe: {vibe}
Fashion rules: {rules}

Available tops in wardrobe: {json.dumps(tops) if tops else "NONE"}
Available bottoms in wardrobe: {json.dumps(bottoms) if bottoms else "NONE"}
Available shoes in wardrobe: {json.dumps(shoes) if shoes else "NONE"}

Pick the BEST combination to go with the locked item from what is available.
If any category has NONE, set it to null and mark it as missing.

Return ONLY this JSON, nothing else:
{{
  "locked_item": {json.dumps(locked_item)},
  "top": {{item dict or null}},
  "bottom": {{item dict or null}},
  "shoes": {{item dict or null}},
  "top_missing": true or false,
  "bottom_missing": true or false,
  "shoes_missing": true or false,
  "missing_top_suggestion": "ideal top to buy e.g. white crop top casual",
  "missing_bottom_suggestion": "ideal bottom to buy e.g. black flared pants",
  "missing_shoes_suggestion": "ideal shoes to buy e.g. white sneakers casual",
  "score": 8,
  "reason": "one sentence why this outfit works"
}}"""

    result = llm.invoke(prompt)
    text = result.content.strip()
    text = text.replace("```json","").replace("```","").strip()
    return json.loads(text)

#generates Myntra and Amazon shopping links for missing items
def get_shopping_links(item_description):
    query = item_description.replace(" ", "+")
    myntra = f"https://www.myntra.com/{item_description.replace(' ', '-')}"
    amazon = f"https://www.amazon.in/s?k={query}"
    return {"myntra": myntra, "amazon": amazon}