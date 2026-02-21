import streamlit as st
import google.generativeai as genai
import openai
from PIL import Image
import time

# --- Page Configuration ---
# This must be the very first Streamlit command called
st.set_page_config(
    page_title="StyleSense | AI Fashion Stylist",
    page_icon="👗",
    layout="wide"
)

# --- Custom Styling ---
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3em;
        background-color: #ff4b4b;
        color: white;
        font-weight: bold;
        border: none;
    }
    .stButton>button:hover {
        background-color: #ff3333;
        border: none;
        color: white;
    }
    .reportview-container .main .block-container {
        padding-top: 2rem;
    }
    h1, h2, h3 {
        color: #333;
    }
    </style>
    """, unsafe_allow_html=True)

# --- AI Logic Functions ---
def get_gemini_recommendation(api_key, image, user_prompt):
    """Processes the image and prompt using Gemini 1.5 Flash."""
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Exponential backoff/retry logic for stability
        for attempt in range(3):
            try:
                response = model.generate_content([user_prompt, image])
                return response.text
            except Exception as e:
                if attempt == 2:
                    raise e
                time.sleep(2)
    except Exception as e:
        return f"**Error with Gemini API:** {str(e)}"

def get_openai_refinement(api_key, context):
    """Uses GPT-4 to refine the fashion advice with professional tips."""
    try:
        client = openai.OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {"role": "system", "content": "You are a world-class professional fashion consultant and luxury stylist."},
                {"role": "user", "content": f"Based on this fashion analysis, provide 3 specific styling 'Pro-Tips' to elevate the look further: {context}"}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"**Note:** OpenAI refinement unavailable. {str(e)}"

# --- Main App Logic Wrap ---
def main():
    # --- Sidebar: Configuration ---
    with st.sidebar:
        st.title("⚙️ Settings")
        st.info("Provide your API keys to enable the AI stylist features.")
        
        # Input for API keys
        gemini_key = st.text_input("Gemini API Key", type="password", help="Get this from Google AI Studio")
        openai_key = st.text_input("OpenAI API Key (Optional)", type="password", help="Used for premium styling tips")
        
        st.divider()
        st.write("### 📝 How to use")
        st.caption("1. Select your location (Country/State).")
        st.caption("2. Choose the specific occasion.")
        st.caption("3. Upload a photo for style inspiration.")
        st.caption("4. Click 'Generate' to get AI-powered advice.")

    # --- Main Application Interface ---
    st.title("✨ StyleSense: AI Fashion Recommender")
    st.markdown("Your personal Generative AI-powered fashion assistant.")
    st.markdown("---")

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.header("📍 1. Your Context")
        
        c1, c2 = st.columns(2)
        with c1:
            country = st.selectbox("Country", ["India", "USA", "UK", "France", "UAE", "Japan", "Australia", "Italy"])
        with c2:
            state = st.text_input("State/City", placeholder="e.g. New York, Mumbai")
        
        occasion = st.selectbox("Occasion", [
            "Traditional Wedding", "Formal Gala/Black Tie", "Business/Corporate", 
            "Casual Brunch", "Date Night", "Night Out / Clubbing", 
            "Gym/Activewear", "Summer Vacation/Beach", "Festival"
        ])
        
        st.header("📸 2. Upload Inspiration")
        uploaded_file = st.file_uploader("Upload a style photo or a selfie for analysis", type=["jpg", "jpeg", "png"])
        
        if uploaded_file:
            img = Image.open(uploaded_file)
            st.image(img, caption="Reference Style", use_container_width=True)

    with col2:
        st.header("👗 3. AI Recommendations")
        
        if st.button("Generate My Personalized Look"):
            if not gemini_key:
                st.error("⚠️ Please enter your Gemini API Key in the sidebar to proceed.")
            elif not uploaded_file:
                st.warning("📸 Please upload an image so the AI can analyze your style.")
            else:
                with st.spinner("Our AI stylist is curating your perfect outfit..."):
                    # Construct the prompt
                    analysis_prompt = f"""
                    Act as a professional high-end fashion stylist. 
                    Context: The user is in {state}, {country} attending a {occasion}.
                    
                    Based on the uploaded image, please provide:
                    1. **Style Analysis**: Analyze the vibe, colors, and fit of the uploaded photo.
                    2. **Selective Dress Code**: Recommend a specific outfit (Top, Bottom, Outerwear, Footwear) for a {occasion} in {state}.
                    3. **Local & Seasonal Adaptation**: Ensure the recommendation fits the typical local climate and cultural norms of {country}.
                    4. **Color Palette & Accessories**: Suggest a cohesive color scheme and 2-3 accessories.
                    """
                    
                    # Call Gemini
                    result = get_gemini_recommendation(gemini_key, img, analysis_prompt)
                    
                    if "Error" in result:
                        st.error(result)
                    else:
                        st.success("Analysis Complete!")
                        st.markdown(result)
                        
                        # Call OpenAI if key is present
                        if openai_key:
                            st.divider()
                            st.subheader("💎 Expert Stylist Pro-Tips")
                            tips = get_openai_refinement(openai_key, result)
                            st.info(tips)

    st.divider()
    st.caption("Powered by Gemini 1.5 Flash & GPT-4. StyleSense © 2024")

if __name__ == "__main__":
    main()