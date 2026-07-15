import streamlit as st
import sys, os
sys.path.append(".")
from nodes.vision_node import analyze_photo
from agent import agent
from nodes.customize_node import suggest_bottoms

st.set_page_config(page_title="OpenWardrobe", page_icon="👗", layout="wide")
st.title("👗 OpenWardrobe — your personal AI stylist")

# STEP 1: Gender
# radio button to select gender — changes mannequin shape and outfit suggestions
gender = st.radio("Who are we styling?",
                  ["Female 👩", "Male 👨"], horizontal=True)
gender_val = "female" if "Female" in gender else "male"

# STEP 2: Occasion + Vibe
# occasion tells RAG which fashion rules to fetch from Pinecone
# vibe tells Groq what style to generate
col1, col2 = st.columns(2)
with col1:
    occasion = st.selectbox("Occasion", [
        "College fest", "Job interview", "Wedding",
        "Casual day", "Date night", "Birthday party"
    ])
with col2:
    vibe = st.selectbox("Your vibe", [
        "Trendy", "Minimal", "Boho", "Streetwear", "Ethnic"
    ])

# STEP 3: Upload clothes
# each uploaded photo is sent to Gemini Vision via vision_node
# returns color, type, hex, description for each item
# saved to disk so try-on API can access it later
st.markdown("### Upload your clothes")
files = st.file_uploader(
    "Upload photos of each clothing item",
    accept_multiple_files=True,
    type=["jpg", "jpeg", "png"]
)

wardrobe = []
if files:
    cols = st.columns(len(files))
    for i, f in enumerate(files):
        with st.spinner(f"Reading {f.name}..."):
            # analyze_photo calls Gemini Vision and returns structured JSON
            item = analyze_photo(f)
            item["filename"] = f.name
            # save photo to disk for later use
            filepath = f"data/{f.name}"
            with open(filepath, "wb") as out:
                out.write(f.getbuffer())
            item["filepath"] = filepath
            wardrobe.append(item)
        with cols[i]:
            st.image(f, width=80)
            st.caption(item["description"])

# STEP 4: Lock any item (optional)
# user can lock any item from wardrobe
# agent will build outfit around it
# if matching items not found in wardrobe → shopping links shown
locked_item = None
if wardrobe:
    st.markdown("### Style around a specific item? (optional)")
    # build dropdown with all wardrobe items
    all_labels = ["No — auto style everything"] + [
        f"{i['type'].upper()} — {i['description']}" for i in wardrobe
    ]
    choice = st.selectbox("Lock an item", all_labels)
    if choice != "No — auto style everything":
        # get the actual item dict from wardrobe
        idx = all_labels.index(choice) - 1
        locked_item = wardrobe[idx]
        st.info(f"Styling around: {locked_item['description']}")

# STEP 5: Run agent
# agent.invoke() triggers LangGraph:
# rag_node → locked_item_node → outfit_node → END
if wardrobe and st.button("✨ Style me!"):
    with st.spinner("Finding your best outfit..."):
        result = agent.invoke({
            "gender": gender_val,
            "occasion": occasion,
            "vibe": vibe.lower(),
            "wardrobe": wardrobe,
            "fashion_rules": "",       # filled by rag_node
            "outfit": None,            # filled by outfit_node or locked_item_node
            "try_on_image": None,
            "locked_item": locked_item, # None if user didn't lock anything
            "locked_top": None,
            "suggested_bottoms": []
        })

    outfit = result["outfit"]
    # save to session state so customize section can access it later
    st.session_state["outfit"] = outfit
    st.session_state["rules"] = result["fashion_rules"]
    st.session_state["wardrobe"] = wardrobe
    st.session_state["gender"] = gender_val

    st.markdown("### ✨ Your outfit")
    col1, col2 = st.columns([1, 1])

    with col1:
        # show top photo if available
        top_file = outfit["top"].get("filepath", "") if outfit.get("top") else ""
        if top_file and os.path.exists(top_file):
            st.image(top_file, caption=outfit["top"]["description"], width=200)

        # show bottom photo if available
        bottom_file = outfit["bottom"].get("filepath", "") if outfit.get("bottom") else ""
        if bottom_file and os.path.exists(bottom_file):
            st.image(bottom_file, caption=outfit["bottom"]["description"], width=200)

        # show shoes photo if available
        if outfit.get("shoes") and outfit["shoes"].get("filepath"):
            shoes_file = outfit["shoes"]["filepath"]
            if os.path.exists(shoes_file):
                st.image(shoes_file, caption=outfit["shoes"]["description"], width=200)

    with col2:
        # show outfit details on the right side
        if outfit.get("top"):
            st.markdown(f"**Top:** {outfit['top']['description']}")
        if outfit.get("bottom"):
            st.markdown(f"**Bottom:** {outfit['bottom']['description']}")
        if outfit.get("shoes"):
            st.markdown(f"**Shoes:** {outfit['shoes']['description']}")
        st.success(f"Score: {outfit['score']}/10")
        st.info(outfit["reason"])

        # show shopping links only if locked_item_node detected missing items
        if outfit.get("shopping_links") and outfit["shopping_links"]:
            st.markdown("---")
            st.markdown("**Missing items — buy here:**")
            links = outfit["shopping_links"]
            if "top" in links:
                st.markdown(f"Top: {outfit.get('missing_top_suggestion','')}")
                st.markdown(f"[Myntra]({links['top']['myntra']}) | [Amazon]({links['top']['amazon']})")
            if "bottom" in links:
                st.markdown(f"Bottom: {outfit.get('missing_bottom_suggestion','')}")
                st.markdown(f"[Myntra]({links['bottom']['myntra']}) | [Amazon]({links['bottom']['amazon']})")
            if "shoes" in links:
                st.markdown(f"Shoes: {outfit.get('missing_shoes_suggestion','')}")
                st.markdown(f"[Myntra]({links['shoes']['myntra']}) | [Amazon]({links['shoes']['amazon']})")

# STEP 6: Customize
# only shows after outfit is generated
# user can keep top and swap bottom — calls customize_node
if "outfit" in st.session_state:
    st.markdown("---")
    st.markdown("### 🎨 Want to customize?")
    if st.checkbox("Keep the top, change the bottom"):
        with st.spinner("Finding matching bottoms..."):
            # suggest_bottoms calls Groq to rank available bottoms
            suggestions = suggest_bottoms(
                st.session_state["wardrobe"],
                st.session_state["outfit"]["top"],
                occasion,
                st.session_state["rules"]
            )
        # display each suggestion with color dot and reason
        for s in suggestions:
            col1, col2 = st.columns([0.1, 0.9])
            with col1:
                st.markdown(
                    f"<div style='width:20px;height:20px;border-radius:50%;"
                    f"background:{s.get('hex','#888')}'></div>",
                    unsafe_allow_html=True
                )
            with col2:
                st.write(f"**{s['description']}** — {s['reason']}")