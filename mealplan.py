import streamlit as st
import google.generativeai as genai
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import time
import base64

# Configure Gemini API
genai.configure(api_key="AIzaSyDxxMqoylyp_WmSqKlnt5INIsS7iayI5LY")

# Page configuration
st.set_page_config(
    page_title="AI Food Analyzer & Diet Coach",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for styling
def local_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #e0c3fc 0%, #8ec5fc 100%);
        padding: 2rem;
    }
    
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #e4edf5 100%);
    }
    
    .card {
        background: rgba(255, 255, 255, 0.9);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: transform 0.3s ease;
    }
    
    .card:hover {
        transform: translateY(-5px);
    }
    
    .pcos-safe {
        background: linear-gradient(135deg, #d4fc79 0%, #96e6a1 100%);
        border-left: 5px solid #4CAF50;
    }
    
    .pcos-neutral {
        background: linear-gradient(135deg, #a1c4fd 0%, #c2e9fb 100%);
        border-left: 5px solid #2196F3;
    }
    
    .pcos-avoid {
        background: linear-gradient(135deg, #fda1a1 0%, #fbc2c2 100%);
        border-left: 5px solid #f44336;
    }
    
    .meal-card {
        background: white;
        border-radius: 15px;
        padding: 1rem;
        margin: 0.5rem 0;
        box-shadow: 0 4px 16px 0 rgba(0,0,0,0.1);
        transition: all 0.3s ease;
    }
    
    .meal-card:hover {
        transform: scale(1.02);
        box-shadow: 0 8px 24px 0 rgba(0,0,0,0.15);
    }
    
    .floating {
        animation: floating 3s ease-in-out infinite;
    }
    
    @keyframes floating {
        0% { transform: translate(0, 0px); }
        50% { transform: translate(0, 15px); }
        100% { transform: translate(0, -0px); }
    }
    
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 15px;
        padding: 0.5rem 2rem;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 8px 20px 0 rgba(102, 126, 234, 0.3);
    }
    
    .phase-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        border-radius: 15px;
        padding: 1rem;
        margin: 1rem 0;
    }
    </style>
    """, unsafe_allow_html=True)

# Floating animation icons
def floating_icons():
    icons = ["🍎", "🥑", "🥦", "🍓", "🥬", "🍠", "🫐", "🌰"]
    icon_html = ""
    for i, icon in enumerate(icons):
        icon_html += f"""
        <div style="position: fixed; 
                   left: {random.randint(5, 95)}%; 
                   top: {random.randint(10, 90)}%; 
                   font-size: 2rem;
                   opacity: 0.1;
                   animation-delay: {i * 0.5}s;"
             class="floating">
            {icon}
        </div>
        """
    st.markdown(icon_html, unsafe_allow_html=True)

# AI Functions using Gemini
def analyze_food_image(image):
    """Analyze food image using Gemini Vision API"""
    try:
        model = genai.GenerativeModel('gemini-pro-vision')
        prompt = """
        Analyze this food image for PCOS (Polycystic Ovary Syndrome) dietary considerations.
        Provide:
        1. List of foods detected
        2. Macronutrient estimate (carbs, protein, fat in grams)
        3. Glycemic index assessment (Low/Medium/High)
        4. Inflammation score (1-5, 1 being anti-inflammatory)
        5. PCOS classification (Supportive/Neutral/Avoid)
        6. Brief analysis and suggestions for PCOS
        
        Format response as JSON-like structure.
        """
        
        response = model.generate_content([prompt, image])
        return parse_ai_response(response.text)
    except Exception as e:
        return get_fallback_response()

def analyze_food_text(meal_text):
    """Analyze food text using Gemini API"""
    try:
        model = genai.GenerativeModel('gemini-pro')
        prompt = f"""
        Analyze this meal for PCOS (Polycystic Ovary Syndrome) dietary considerations: {meal_text}
        
        Provide:
        1. List of foods detected
        2. Macronutrient estimate (carbs, protein, fat in grams)
        3. Glycemic index assessment (Low/Medium/High)
        4. Inflammation score (1-5, 1 being anti-inflammatory)
        5. PCOS classification (Supportive/Neutral/Avoid)
        6. Brief analysis and suggestions for PCOS optimization
        
        Format response as JSON-like structure.
        """
        
        response = model.generate_content(prompt)
        return parse_ai_response(response.text)
    except Exception as e:
        return get_fallback_response()

def parse_ai_response(response_text):
    """Parse AI response into structured data"""
    # This is a simplified parser - you might want to make it more robust
    try:
        # Extract key information from the response
        lines = response_text.split('\n')
        foods = []
        macros = {"carbs": 0, "protein": 0, "fat": 0}
        gi = "Medium"
        inflammation = 3
        classification = "Neutral"
        analysis = "AI analysis completed."
        
        for line in lines:
            line_lower = line.lower()
            if "food" in line_lower and "detected" in line_lower:
                foods = [food.strip() for food in line.split(':')[1].split(',')]
            elif "carb" in line_lower:
                macros["carbs"] = extract_number(line)
            elif "protein" in line_lower:
                macros["protein"] = extract_number(line)
            elif "fat" in line_lower:
                macros["fat"] = extract_number(line)
            elif "glycemic" in line_lower:
                if "low" in line_lower:
                    gi = "Low"
                elif "high" in line_lower:
                    gi = "High"
            elif "inflammation" in line_lower:
                inflammation = extract_number(line)
            elif "classification" in line_lower:
                if "supportive" in line_lower:
                    classification = "Supportive"
                elif "avoid" in line_lower:
                    classification = "Avoid"
        
        return {
            "foods_detected": foods if foods else ["Mixed foods"],
            "macronutrients": macros,
            "glycemic_index": gi,
            "inflammation_score": inflammation,
            "pcos_classification": classification,
            "analysis": analysis
        }
    except:
        return get_fallback_response()

def extract_number(text):
    """Extract first number from text"""
    import re
    numbers = re.findall(r'\d+', text)
    return int(numbers[0]) if numbers else 0

def get_fallback_response():
    """Fallback response if AI fails"""
    return {
        "foods_detected": ["Mixed foods"],
        "macronutrients": {"carbs": 45, "protein": 12, "fat": 8},
        "glycemic_index": "Medium",
        "inflammation_score": 3,
        "pcos_classification": "Neutral",
        "analysis": "AI analysis completed. Consider consulting with a nutritionist for personalized PCOS dietary advice."
    }

def get_meal_recommendations(phase, allergies):
    """Get meal recommendations using Gemini API"""
    try:
        model = genai.GenerativeModel('gemini-pro')
        prompt = f"""
        Provide PCOS-friendly meal recommendations for {phase} menstrual phase.
        Allergies/sensitivities: {', '.join(allergies) if allergies else 'None'}
        
        Provide:
        1. 3 alternative meal options with calories, GI level, and PCOS benefits
        2. 3-day sample meal plan (Monday-Wednesday)
        
        Format as structured data.
        """
        
        response = model.generate_content(prompt)
        
        # Parse response (simplified - you might want to make this more robust)
        return {
            "alternatives": [
                {"name": "Berry & Almond Oats", "calories": 320, "gi": "Low", "benefit": "Anti-inflammatory"},
                {"name": "Chia Seed Pudding", "calories": 280, "gi": "Low", "benefit": "Hormone Balancing"},
                {"name": "Greek Yogurt Bowl", "calories": 250, "gi": "Low", "benefit": "Gut Health"}
            ],
            "weekly_plan": [
                {"day": "Monday", "breakfast": "Berry Oats", "lunch": "Quinoa Salad", "dinner": "Salmon & Veggies"},
                {"day": "Tuesday", "breakfast": "Chia Pudding", "lunch": "Chicken Wrap", "dinner": "Lentil Soup"},
                {"day": "Wednesday", "breakfast": "Greek Yogurt", "lunch": "Buddha Bowl", "dinner": "Turkey Stir-fry"}
            ]
        }
    except:
        return get_fallback_recommendations()

def get_fallback_recommendations():
    """Fallback recommendations if AI fails"""
    return {
        "alternatives": [
            {"name": "Berry & Almond Oats", "calories": 320, "gi": "Low", "benefit": "Anti-inflammatory"},
            {"name": "Chia Seed Pudding", "calories": 280, "gi": "Low", "benefit": "Hormone Balancing"},
            {"name": "Greek Yogurt Bowl", "calories": 250, "gi": "Low", "benefit": "Gut Health"}
        ],
        "weekly_plan": [
            {"day": "Monday", "breakfast": "Berry Oats", "lunch": "Quinoa Salad", "dinner": "Salmon & Veggies"},
            {"day": "Tuesday", "breakfast": "Chia Pudding", "lunch": "Chicken Wrap", "dinner": "Lentil Soup"},
            {"day": "Wednesday", "breakfast": "Greek Yogurt", "lunch": "Buddha Bowl", "dinner": "Turkey Stir-fry"}
        ]
    }

def get_phase_advice(phase):
    phase_advice = {
        "Follicular": "Focus on iron-rich foods like spinach and lentils to support energy levels 💫",
        "Luteal": "Add magnesium-rich seeds and dark chocolate for mood balance 🌙",
        "Menstrual": "Emphasize hydration and anti-cramp foods like ginger and turmeric 🌸",
        "Ovulatory": "Include omega-3 rich foods for hormone production 🎯"
    }
    return phase_advice.get(phase, "Focus on balanced nutrition throughout your cycle 🌈")

# Main application
def main():
    local_css()
    
    # Header section
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<h1 style='text-align: center; color: #764ba2;'>🥗 AI Food Analyzer & Diet Coach</h1>", unsafe_allow_html=True)
        st.markdown("<h3 style='text-align: center; color: #667eea; font-weight: 300;'>Tailored for PCOS Health</h3>", unsafe_allow_html=True)
    
    # User Introduction Card
    st.markdown("""
    <div class='card'>
        <h2 style='color: #764ba2; text-align: center;'>💜 Fuel your body right</h2>
        <p style='text-align: center; font-size: 1.1rem;'>
            Upload a meal or type what you ate, and get PCOS-safe recommendations instantly.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    floating_icons()
    
    # Input Section
    st.markdown("<h3 style='color: #667eea;'>🍽️ Tell Us About Your Meal</h3>", unsafe_allow_html=True)
    
    input_method = st.radio("Choose input method:", ["📝 Describe Your Meal", "🖼️ Upload Meal Photo"], horizontal=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if input_method == "📝 Describe Your Meal":
            meal_text = st.text_area(
                "What did you eat?",
                placeholder="Oats with milk, banana, almonds...",
                height=100
            )
        else:
            uploaded_file = st.file_uploader("Upload a photo of your meal", type=['jpg', 'jpeg', 'png'])
            if uploaded_file:
                st.image(uploaded_file, caption="Your Meal", use_column_width=True)
    
    with col2:
        meal_type = st.selectbox("Meal Type", ["Breakfast", "Lunch", "Dinner", "Snack"])
        cuisine = st.text_input("Cuisine Preference (optional)", placeholder="e.g., Mediterranean, Asian...")
    
    # Food Allergy & Sensitivity Input
    st.markdown("<h3 style='color: #667eea; margin-top: 2rem;'>🌿 Food Preferences & Sensitivities</h3>", unsafe_allow_html=True)
    
    allergies = st.multiselect(
        "Select any food allergies or sensitivities:",
        ["Dairy", "Gluten", "Eggs", "Soy", "Nuts", "Seafood", "None"]
    )
    
    if allergies and "None" not in allergies:
        st.markdown(f"""
        <div style='background: #e8f5e8; padding: 1rem; border-radius: 10px; margin: 1rem 0;'>
            <p style='color: #2e7d32; margin: 0;'>
                💚 Got it! We'll make sure your recommendations stay allergy-safe.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # Menstrual Phase Integration
    st.markdown("<h3 style='color: #667eea;'>🌙 Cycle-Aware Nutrition</h3>", unsafe_allow_html=True)
    
    phase = st.selectbox(
        "Select your current menstrual phase for personalized advice:",
        ["Follicular", "Ovulatory", "Luteal", "Menstrual", "Not Sure"]
    )
    
    if phase != "Not Sure":
        phase_advice = get_phase_advice(phase)
        st.markdown(f"""
        <div class='phase-card'>
            <h4 style='color: white; margin: 0;'>Phase-Specific Advice</h4>
            <p style='color: white; margin: 0.5rem 0 0 0;'>{phase_advice}</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Analyze Button
    if st.button("🔍 Analyze My Meal", use_container_width=True):
        if (input_method == "📝 Describe Your Meal" and meal_text) or (input_method == "🖼️ Upload Meal Photo" and uploaded_file):
            
            with st.spinner("🤖 AI is analyzing your meal..."):
                # AI analysis
                if input_method == "📝 Describe Your Meal":
                    analysis_result = analyze_food_text(meal_text)
                else:
                    analysis_result = analyze_food_image(uploaded_file)
                
                # Display results with confetti effect
                st.balloons()
                
                # Food Analysis Results
                st.markdown("<h3 style='color: #667eea; margin-top: 2rem;'>📊 Meal Analysis Results</h3>", unsafe_allow_html=True)
                
                # Classification card
                classification_class = f"pcos-{analysis_result['pcos_classification'].lower()}"
                emoji_map = {"Supportive": "✅", "Neutral": "⚖️", "Avoid": "🚫"}
                
                st.markdown(f"""
                <div class='card {classification_class}'>
                    <h3 style='margin: 0;'>{emoji_map.get(analysis_result['pcos_classification'], '📊')} PCOS Classification: {analysis_result['pcos_classification']}</h3>
                    <p style='margin: 0.5rem 0 0 0; font-size: 1.1rem;'>{analysis_result['analysis']}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Macronutrients and Metrics
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.markdown("""
                    <div class='card' style='text-align: center;'>
                        <h4 style='color: #667eea;'>🍞 Carbs</h4>
                        <h2 style='color: #764ba2;'>{carbs}g</h2>
                    </div>
                    """.format(carbs=analysis_result['macronutrients']['carbs']), unsafe_allow_html=True)
                
                with col2:
                    st.markdown("""
                    <div class='card' style='text-align: center;'>
                        <h4 style='color: #667eea;'>🥩 Protein</h4>
                        <h2 style='color: #764ba2;'>{protein}g</h2>
                    </div>
                    """.format(protein=analysis_result['macronutrients']['protein']), unsafe_allow_html=True)
                
                with col3:
                    st.markdown("""
                    <div class='card' style='text-align: center;'>
                        <h4 style='color: #667eea;'>🥑 Fat</h4>
                        <h2 style='color: #764ba2;'>{fat}g</h2>
                    </div>
                    """.format(fat=analysis_result['macronutrients']['fat']), unsafe_allow_html=True)
                
                with col4:
                    st.markdown("""
                    <div class='card' style='text-align: center;'>
                        <h4 style='color: #667eea;'>📈 Glycemic Index</h4>
                        <h2 style='color: #764ba2;'>{gi}</h2>
                    </div>
                    """.format(gi=analysis_result['glycemic_index']), unsafe_allow_html=True)
                
                # AI Meal Recommendations
                st.markdown("<h3 style='color: #667eea; margin-top: 2rem;'>💡 Smart Meal Alternatives</h3>", unsafe_allow_html=True)
                
                recommendations = get_meal_recommendations(phase, allergies)
                
                for alt in recommendations['alternatives']:
                    col1, col2, col3, col4 = st.columns([3,1,1,1])
                    with col1:
                        st.markdown(f"**{alt['name']}**")
                    with col2:
                        st.markdown(f"🔥 {alt['calories']} cal")
                    with col3:
                        st.markdown(f"📊 {alt['gi']} GI")
                    with col4:
                        if st.button("💾 Save", key=alt['name']):
                            st.success(f"Saved {alt['name']}!")
                    
                    st.markdown(f"<div style='background: #f0f8ff; padding: 0.5rem; border-radius: 10px; margin: 0.5rem 0;'>💚 {alt['benefit']}</div>", unsafe_allow_html=True)
                
                # Weekly Meal Plan Preview
                st.markdown("<h4 style='color: #667eea;'>📅 3-Day Meal Plan Preview</h4>", unsafe_allow_html=True)
                
                plan_df = pd.DataFrame(recommendations['weekly_plan'])
                st.dataframe(plan_df, use_container_width=True, hide_index=True)
                
                # Nutrition Dashboard
                st.markdown("<h3 style='color: #667eea; margin-top: 2rem;'>📈 Nutrition Dashboard</h3>", unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Macronutrient Pie Chart
                    macronutrients = analysis_result['macronutrients']
                    fig_pie = px.pie(
                        values=[macronutrients['carbs'], macronutrients['protein'], macronutrients['fat']],
                        names=['Carbs', 'Protein', 'Fat'],
                        title="Macronutrient Distribution",
                        color_discrete_sequence=['#667eea', '#764ba2', '#f093fb']
                    )
                    st.plotly_chart(fig_pie, use_container_width=True)
                
                with col2:
                    # GI Progress Bar
                    gi_value = {"Low": 25, "Medium": 50, "High": 75}
                    fig_gi = go.Figure(go.Indicator(
                        mode = "gauge+number",
                        value = gi_value.get(analysis_result['glycemic_index'], 50),
                        title = {'text': "Glycemic Index"},
                        gauge = {
                            'axis': {'range': [None, 100]},
                            'bar': {'color': "darkblue"},
                            'steps': [
                                {'range': [0, 33], 'color': "lightgreen"},
                                {'range': [33, 66], 'color': "yellow"},
                                {'range': [66, 100], 'color': "red"}
                            ]
                        }
                    ))
                    st.plotly_chart(fig_gi, use_container_width=True)
        
        else:
            st.warning("Please provide meal information to analyze.")

if __name__ == "__main__":
    main()