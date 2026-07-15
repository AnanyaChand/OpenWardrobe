#langgraph
from typing import TypedDict, Optional
from dotenv import load_dotenv
#imports langgraph's graph builder and end marker.End tells langgraph where the flow stops
from langgraph.graph import StateGraph, END
from nodes.rag_node import get_fashion_rules
from nodes.outfit_node import generate_outfit, generate_outfit_for_locked_item, get_shopping_links
load_dotenv()

#defines the shared state-like a shared notebook.every node reads
#from this and writes back to it.TypedDict means every key has a defined type so no typos
class FashionState(TypedDict):
    gender: str
    occasion: str
    vibe: str
    wardrobe: list
    fashion_rules: str
    outfit: Optional[dict]
    locked_item: Optional[dict]      # the item user wants to lock (top/bottom/shoes)
    try_on_image: Optional[str]
    locked_top: Optional[dict]
    suggested_bottoms: list

#wraps get_fashion_rules as a LangGraph node. reads occasion/vibe/gender from state.
#writes fashion_rules back to state
def rag_node(state):
    rules = get_fashion_rules(
        state["occasion"], state["vibe"], state["gender"])
    return {**state, "fashion_rules": rules}

#if user locked an item, this node builds outfit around it
#if nothing locked, skips entirely and lets outfit_node handle it
def locked_item_node(state):
    if not state.get("locked_item"):
        return state

    outfit = generate_outfit_for_locked_item(
        state["wardrobe"],
        state["locked_item"],
        state["occasion"],
        state["vibe"],
        state["fashion_rules"]
    )

    #generate shopping links for any missing items
    shopping = {}
    if outfit.get("top_missing") and outfit.get("missing_top_suggestion"):
        shopping["top"] = get_shopping_links(outfit["missing_top_suggestion"])
    if outfit.get("bottom_missing") and outfit.get("missing_bottom_suggestion"):
        shopping["bottom"] = get_shopping_links(outfit["missing_bottom_suggestion"])
    if outfit.get("shoes_missing") and outfit.get("missing_shoes_suggestion"):
        shopping["shoes"] = get_shopping_links(outfit["missing_shoes_suggestion"])

    outfit["shopping_links"] = shopping
    return {**state, "outfit": outfit}

#same pattern — reads from state, calls outfit generator, writes outfit back to state.
#skips if locked_item_node already set the outfit
def outfit_node(state):
    if state.get("locked_item") and state.get("outfit"):
        return state
    outfit = generate_outfit(
        state["wardrobe"], state["occasion"],
        state["vibe"], state["fashion_rules"])
    return {**state, "outfit": outfit}

#builds the actual graph.adds all nodes.connects rag → locked_item → outfit.
#compile() locks the graph and makes it ready to run
graph = StateGraph(FashionState)
graph.add_node("rag", rag_node)
graph.add_node("locked_item", locked_item_node)
graph.add_node("outfit", outfit_node)
graph.set_entry_point("rag")
graph.add_edge("rag", "locked_item")
graph.add_edge("locked_item", "outfit")
graph.add_edge("outfit", END)
agent = graph.compile()

if __name__ == "__main__":
    result = agent.invoke({
        "gender": "female",
        "occasion": "college fest",
        "vibe": "trendy",
        "wardrobe": [
            {"type":"top","color":"purple","hex":"#C7B8EA",
             "style":"formal","description":"purple button down shirt"},
            {"type":"bottom","color":"blue","hex":"#1E3A5F",
             "style":"casual","description":"dark blue jeans"},
            {"type":"shoes","color":"black","hex":"#1A1A1A",
             "style":"casual","description":"black sneakers"}
        ],
        "fashion_rules": "",
        "outfit": None,
        "try_on_image": None,
        "locked_item": None,
        "locked_top": None,
        "suggested_bottoms": []
    })
    print(result["outfit"])