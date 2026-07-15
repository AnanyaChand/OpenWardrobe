import os, json
from dotenv import load_dotenv
from langchain_groq import ChatGroq
load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)
#filters wardrobe to get only bottom items-jeans,skirt,trousers
def suggest_bottoms(wardrobe, locked_top, occasion, rules):
    bottoms = [i for i in wardrobe if i["type"] == "bottom"]
    prompt = f"""Locked top: {json.dumps(locked_top)}
Available bottoms: {json.dumps(bottoms)}
Occasion: {occasion}
Rules: {rules}

Rank these bottoms best to worst for this top.
Return ONLY a JSON list, nothing else:
[
  {{"description": "item description", "reason": "why it works", "hex": "#hexcode"}},
  ...
]"""
#gets ranked  list from Groq. cleans and returns  as python list
    result = llm.invoke(prompt)
    text = result.content.strip()
    text = text.replace("```json","").replace("```","").strip()
    return json.loads(text)