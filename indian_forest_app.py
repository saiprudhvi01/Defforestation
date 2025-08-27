import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_folium import folium_static
import folium
from datetime import datetime, timedelta
import numpy as np
from fpdf import FPDF
import base64
from io import BytesIO
import json
import sys
import joblib

# Add utils to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.afforestation_model import AfforestationPredictor

# Set page config
st.set_page_config(
    page_title="Indian Forest Monitoring",
    page_icon="🌳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for the application
st.markdown("""
<style>
/* ====== Global Styles ====== */
.stApp {
    background: linear-gradient(135deg, #f0fdf4, #d9f99d);
    font-family: 'Poppins', sans-serif;
    color: #2d2d2d !important;
}

/* ====== Main container ====== */
.main .block-container {
    background: #ffffff;
    border-radius: 16px;
    padding: 2rem 3rem;
    margin: 2rem;
    box-shadow: 0 6px 18px rgba(0,0,0,0.1);
    position: relative;
}

/* ====== Headings ====== */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Poppins', sans-serif;
    font-weight: 700;
    color: #1b5e20 !important;
    text-shadow: 0px 1px 2px rgba(0,0,0,0.1);
}

/* ====== Metric Styling ====== */
[data-testid="stMetricValue"] {
    color: #2e7d32 !important;
    font-size: 26px;
    font-weight: 700;
}

/* ====== Buttons ====== */
.stButton>button {
    background: linear-gradient(90deg, #2e7d32, #66bb6a);
    color: white !important;
    border-radius: 8px;
    border: none;
    padding: 0.6rem 1.5rem;
    font-weight: 600;
    box-shadow: 0px 4px 8px rgba(0,0,0,0.15);
    transition: all 0.3s ease;
}
.stButton>button:hover {
    transform: translateY(-2px);
    box-shadow: 0px 6px 12px rgba(0,0,0,0.25);
}

/* ====== Sidebar ====== */
section[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 2px solid #e0e0e0;
}
section[data-testid="stSidebar"] .stRadio > label {
    color: #2e7d32 !important;
    font-weight: 600;
}

/* ====== Input Fields ====== */
.stTextInput>div>div>input,
.stSelectbox>div>div>div>div {
    background-color: #f9f9f9 !important;
    border: 1px solid #c8e6c9 !important;
    border-radius: 8px;
    color: #2d2d2d !important;
}
.stSlider label {font-weight: 600; color: #2e7d32;}

/* ====== Expander (Cards) ====== */
.streamlit-expanderHeader {
    background: #e8f5e9;
    color: #1b5e20 !important;
    border-radius: 8px;
    font-weight: 600;
}
.streamlit-expanderContent {
    background: #ffffff;
    border-left: 3px solid #81c784;
    padding: 1rem;
    border-radius: 0 0 8px 8px;
}

/* ====== Progress Bar ====== */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #2e7d32, #66bb6a);
    border-radius: 10px;
}

/* ====== Footer ====== */
footer, footer * {
    color: #777 !important;
    font-size: 0.85rem;
    text-align: center;
}
    
    /* Improve form elements */
    .stTextInput>div>div>input,
    .stSelectbox>div>div>div>div {
        background-color: white !important;
        border: 1px solid #ddd;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Sample data generation
def generate_forest_data():
    """Generate sample forest data for Indian regions"""
    regions = ['Western Ghats', 'Eastern Ghats', 'Northeast India', 'Central India']
    years = list(range(2010, 2024))
    
    # Endangered species data
    endangered_species = {
        'Western Ghats': ['Lion-tailed Macaque', 'Nilgiri Tahr', 'Malabar Civet'],
        'Eastern Ghats': ['Indian Pangolin', 'Sloth Bear', 'Indian Giant Squirrel'],
        'Northeast India': ['One-horned Rhino', 'Hoolock Gibbon', 'Clouded Leopard'],
        'Central India': ['Bengal Tiger', 'Indian Wolf', 'Barasingha']
    }
    
    # Afforestation projects
    projects = {
        'Western Ghats': 'Sahyadri Reforestation Initiative',
        'Eastern Ghats': 'Eastern Ghats Greening Project',
        'Northeast India': 'Green Northeast Mission',
        'Central India': 'Central India Afforestation Drive'
    }
    
    data = []
    for region in regions:
        base_forest = np.random.uniform(50000, 200000)
        base_defor_rate = np.random.uniform(0.5, 2.0)
        
        for year in years:
            variation = np.random.normal(1, 0.1)
            defor_rate = max(0.1, base_defor_rate * variation)
            
            # Add weather impact
            if year >= 2020:  # More extreme weather in recent years
                weather_impact = np.random.choice([0.9, 1, 1.1, 1.2], p=[0.3, 0.4, 0.2, 0.1])
                defor_rate *= weather_impact
            
            data.append({
                'Year': year,
                'Region': region,
                'Forest_Area': int(base_forest * (1 - defor_rate/100) ** (year-2010)),
                'Deforestation_Rate': defor_rate,
                'Rainfall': np.random.normal(1200, 300) * (1 + 0.05 * (year-2010)/10),  # Slight increase over years
                'Temperature': np.random.normal(25, 5) + 0.1 * (year-2010),  # Gradual warming
                'Species_Count': len(endangered_species[region]),
                'Project': projects[region],
                'Project_Start': 2020 if year >= 2020 else None,
                'Trees_Planted': int(np.random.uniform(1000, 10000)) if year >= 2020 else 0
            })
    
    return pd.DataFrame(data), endangered_species

# Create sample data
df, endangered_species = generate_forest_data()

# Indian forest regions with coordinates
INDIAN_FORESTS = {
    'Western Ghats': {'lat': 10.0, 'lon': 76.5, 'color': 'green'},
    'Eastern Ghats': {'lat': 15.5, 'lon': 80.0, 'color': 'darkgreen'},
    'Northeast India': {'lat': 25.0, 'lon': 93.0, 'color': 'lightgreen'},
    'Central India': {'lat': 22.0, 'lon': 81.0, 'color': 'darkblue'}
}

def create_india_map():
    """Create a Folium map of Indian forest regions"""
    m = folium.Map(location=[20.5937, 78.9629], zoom_start=5)
    
    for name, loc in INDIAN_FORESTS.items():
        folium.Marker(
            [loc['lat'], loc['lon']],
            popup=name,
            icon=folium.Icon(color=loc['color'], icon='tree')
        ).add_to(m)
    
    return m

def create_download_link(val, filename):
    """Generate a download link for files"""
    b64 = base64.b64encode(val)  # val looks like b'...'
    return f'<a href="data:application/octet-stream;base64,{b64.decode()}" download="{filename}">Download {filename}</a>'

def generate_pdf_report(region, data):
    """Generate a PDF report for a region"""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, f'{region} Forest Report', 0, 1, 'C')
    pdf.ln(10)
    
    # Add some data to PDF
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 10, f'Forest Area: {data["Forest_Area"]:,.0f} sq km', 0, 1)
    pdf.cell(0, 10, f'Deforestation Rate: {data["Deforestation_Rate"]:.2f}%', 0, 1)
    pdf.cell(0, 10, f'Endangered Species: {len(endangered_species.get(region, []))}', 0, 1)
    
    # Save to bytes
    return pdf.output(dest='S').encode('latin-1')

def show_home():
    """Display the home page"""
    st.title("🌳 Indian Forest Monitoring System")
    st.markdown("### Track and predict deforestation across India's major forest regions")
    
    # Display map with interactive elements
    st.markdown("### 🌍 Interactive Forest Map")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Create map with layer control
        m = create_india_map()
        folium.LayerControl().add_to(m)
        folium_static(m, width=800, height=500)
    
    with col2:
        st.markdown("#### 🌿 Quick Stats")
        st.metric("Total Forest Cover", "713,789 km²", "+1.1% from 2019")
        st.metric("Annual Deforestation", "1,393 km²", "-23.6% from 2019")
        st.metric("Carbon Stock", "7,204 million tonnes", "+0.8% from 2019")
        
        # Quick actions
        st.markdown("#### 🚀 Quick Actions")
        if st.button("🌦️ View Weather Impact"):
            st.session_state.page = "🌦️ Weather Impact"
        if st.button("📊 Analyze Data"):
            st.session_state.page = "📊 Analysis"
    
    # Add a fun fact
    with st.expander("💡 Did You Know?"):
        st.write("India's forests absorb about 11% of the country's total greenhouse gas emissions annually!")
        st.image("https://source.unsplash.com/800x300/?indian,forest", 
                caption="India's diverse forest ecosystems")
        
    # Forest Knowledge Quiz
    st.markdown("### 🌱 Test Your Forest Knowledge")
    
    # Quiz questions and answers
    quiz_questions = [
        {
            "question": "Which of these animals is NOT native to Indian forests?",
            "options": ["Bengal Tiger", "Asiatic Lion", "Polar Bear", "Indian Elephant"],
            "correct": 2,
            "explanation": "Polar bears are native to the Arctic region, not India."
        },
        {
            "question": "Which Indian state has the highest forest cover percentage?",
            "options": ["Kerala", "Arunachal Pradesh", "Madhya Pradesh", "Mizoram"],
            "correct": 3,
            "explanation": "Mizoram has the highest forest cover percentage (around 85%) among Indian states."
        },
        {
            "question": "The Western Ghats are often called what?",
            "options": ["The Green Wall of India", "The Blue Mountains", "The Sahyadri Mountains", "The Emerald Forest"],
            "correct": 2,
            "explanation": "The Western Ghats are also known as the Sahyadri Mountains."
        },
        {
            "question": "Which of these is a major threat to Indian forests?",
            "options": ["Urbanization", "Illegal logging", "Climate change", "All of the above"],
            "correct": 3,
            "explanation": "Indian forests face multiple threats including urbanization, illegal logging, and climate change."
        },
        {
            "question": "What percentage of India's geographical area is covered by forests?",
            "options": ["15-20%", "21-25%", "26-30%", "31-35%"],
            "correct": 1,
            "explanation": "As per the India State of Forest Report 2021, forest cover is about 24.62% of India's geographical area."
        }
    ]
    
    # Initialize session state for quiz
    if 'current_question' not in st.session_state:
        st.session_state.current_question = 0
    if 'score' not in st.session_state:
        st.session_state.score = 0
    
    # Display current question
    current = st.session_state.current_question % len(quiz_questions)
    question = quiz_questions[current]
    
    st.markdown(f"**Question {current + 1}:** {question['question']}")
    
    # Display options
    user_answer = st.radio("Select your answer:", 
                          question['options'], 
                          key=f"q{current}")
    
    # Check answer
    if st.button("Submit Answer"):
        if question['options'].index(user_answer) == question['correct']:
            st.session_state.score += 1
            st.success(f"✅ Correct! {question['explanation']}")
        else:
            st.error(f"❌ Incorrect! {question['explanation']}")
        
        # Move to next question after a delay
        st.session_state.current_question += 1
        if st.session_state.current_question < len(quiz_questions):
            st.rerun()
    
    # Show score if all questions are answered
    if st.session_state.current_question >= len(quiz_questions):
        st.balloons()
        st.success(f"🎉 Quiz Complete! Your score: {st.session_state.score}/{len(quiz_questions)}")
        if st.button("🔄 Take Quiz Again"):
            st.session_state.current_question = 0
            st.session_state.score = 0
            st.rerun()

def show_analysis():
    """Display data analysis"""
    st.title("📊 Data Analysis")
    
    # Region selector
    selected_regions = st.multiselect(
        "Select regions:",
        options=df['Region'].unique(),
        default=df['Region'].unique()[:2]
    )
    
    if not selected_regions:
        st.warning("Please select at least one region")
        return
    
    # Filter data
    filtered = df[df['Region'].isin(selected_regions)]
    
    # Time series plot
    st.markdown("### Deforestation Trends")
    fig = px.line(
        filtered, 
        x='Year', 
        y='Deforestation_Rate',
        color='Region',
        title='Annual Deforestation Rate (%)'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Scatter plot
    st.markdown("### Climate Impact")
    fig = px.scatter(
        filtered,
        x='Rainfall',
        y='Deforestation_Rate',
        color='Region',
        size='Temperature',
        hover_data=['Year'],
        title='Rainfall vs Deforestation Rate'
    )
    st.plotly_chart(fig, use_container_width=True)

def show_prediction():
    """Display prediction interface"""
    st.title("🔮 Deforestation Prediction")
    
    # Input form
    with st.form("prediction_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            region = st.selectbox("Select Region", options=df['Region'].unique())
            rainfall = st.slider("Annual Rainfall (mm)", 500, 3000, 1200)
            
        with col2:
            temperature = st.slider("Average Temperature (°C)", 15, 35, 25)
            forest_area = st.number_input("Current Forest Area (sq km)", 
                                        min_value=1000, 
                                        max_value=500000,
                                        value=100000)
        
        if st.form_submit_button("Predict Deforestation"):
            # Simple prediction model (for demonstration)
            risk_factor = (temperature / 30) * (1 / (rainfall / 1000))
            prediction = min(5, max(0.1, risk_factor * 2.5))  # Cap between 0.1% and 5%
            
            st.metric("Predicted Annual Deforestation Rate", 
                     f"{prediction:.2f}%")
            
            # Show impact over 10 years
            years = list(range(2024, 2034))
            forest_areas = [forest_area * ((100 - prediction) / 100) ** i for i in range(10)]
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=years,
                y=forest_areas,
                mode='lines+markers',
                name='Projected Forest Area'
            ))
            
            fig.update_layout(
                title="10-Year Forest Area Projection",
                xaxis_title="Year",
                yaxis_title="Forest Area (sq km)",
                showlegend=True
            )
            
            st.plotly_chart(fig, use_container_width=True)

def show_wildlife():
    """Show wildlife tracking information"""
    st.title("🦁 Wildlife Tracker")
    
    # Wildlife image mapping with direct URLs
    wildlife_images = {
        'Lion-tailed Macaque': 'https://imgs.search.brave.com/_6h6X6z-HWRkOkAeS4B9xf7WDVScueb4aSHJ1zWUO90/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9tZWRp/YS5pc3RvY2twaG90/by5jb20vaWQvNTE1/NDgwODI2L3Bob3Rv/L3dpbGQtbGlvbi10/YWlsZWQtbWFjYXF1/ZS5qcGc_cz02MTJ4/NjEyJnc9MCZrPTIw/JmM9NUtCSk9IMl9S/TzFQejQ5WjRSRkpu/QVN2NkxUR1A1Tlhi/aTd3NE1aWHZUcz0',
        'Nilgiri Tahr': 'https://imgs.search.brave.com/BVZWkbUf3gun8YGCJiiVMsw-eI4HQ_GWa5Ff8dXlKyg/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9tZWRp/YS5pc3RvY2twaG90/by5jb20vaWQvNTI1/OTU2MzU1L3Bob3Rv/L25pbGdpcmktdGFo/ci13aWxkLWdvYXQt/aWJleC5qcGc_cz02/MTJ4NjEyJnc9MCZr/PTIwJmM9cGRqdVkw/UjVOU05XN1RqTzAx/dVNsTmowcGpKbl9X/TmtlamRDbklyNVhN/TT0',
        'Malabar Civet': 'https://imgs.search.brave.com/KLe7QzFy-H2L_CsoULDUmCT1Ml6HWWfRH-Un7793Q4Y/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9wcmV2/aWV3LnJlZGQuaXQv/ZjFqcXZuZ251dTQy/MS5qcGc_d2lkdGg9/NjQwJmNyb3A9c21h/cnQmYXV0bz13ZWJw/JnM9NDBhOTZiMDU0/YmMxYzdkYmI2Njgz/OTNhMGQzZTYyNmFj/OTBhMzJkMQ',
        'Indian Pangolin': 'https://imgs.search.brave.com/TzH8Uiq6xzPYYpxLthEPw-O_Nr5c1cBvC0GnlACM9Q8/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9tZWRp/YS5pc3RvY2twaG90/by5jb20vaWQvNTEy/NzA0OTU0L3Bob3Rv/L3BhbmdvbGluLXNl/YXJjaGluZy1mb3It/YW50cy5qcGc_cz02/MTJ4NjEyJnc9MCZr/PTIwJmM9cGdfR2hm/cm1Pd3dkcmR3Qk5h/RU4yLTRSMVZsdWh4/WDNWcmVBdEczbU9qYz0',
        'Sloth Bear': 'https://imgs.search.brave.com/V8XfUzJIFORFQZAlsqnnss9LkCGrdJvl10nt4MwuWC0/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9ibG9n/cy5tdXR1YWxvZm9t/YWhhLmNvbS93a25l/d3Nyb29tL2ZpbGVz/LzIwMjQvMDEvc2xv/dGgtYmVhci1jbG9z/ZXVwLTEwMjR4NTA4/LmpwZw',
        'Indian Giant Squirrel': 'https://imgs.search.brave.com/cGZujvGCFCK3h1EqbrsKjAgvi28XN-02VftslMKBNtc/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9tZWRp/YS5pc3RvY2twaG90/by5jb20vaWQvMTc3/Mjc2MDk4Mi9waG90/by90aGUtaW5kaWFu/LWdpYW50LXNxdWly/cmVsLW9yLW1hbGFi/YXItZ2lhbnQtc3F1/aXJyZWwuanBnP3M9/NjEyeDYxMiZ3PTAm/az0yMCZjPUhPLTh5/eXhoUmZlUzFBUTFE/LUh0Z1pmRWtaeGw4/VjQyM1lJaEV2dEc3/NnM9',
        'One-horned Rhino': 'https://imgs.search.brave.com/cvHDMn5V5Gf0NHyyvnKqKL2NxbLY3v4qYUSb-FcY_jg/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly93d3cu/a2F6aXJhbmdhbmF0/aW9uYWxwYXJrb25s/aW5lLmluL2Fzc2V0/cy9pbWcvb25lLWhv/cm5lZC1yaGluby5q/cGc',
        'Hoolock Gibbon': 'https://imgs.search.brave.com/T_sLeYzbYMw6HhRwq7Ky5O6MBTSSxxLdRoZsjnStBM8/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9tZWRp/YS5pc3RvY2twaG90/by5jb20vaWQvMTg0/MjkzNzk5L3Bob3Rv/L3lvdW5nLWxhci1n/aWJib24tcnVubmlu/Zy1vdmVyLWEtbG9nLmpwZz9zPTYxMng2/MTImdz0wJms9MjAm/Yz03bl9EM0MxM1pV/bGpiajczMjllaTZv/UU1ydkx2XzJBa1At/MGVfQnhuVkJB',
        'Clouded Leopard': 'https://imgs.search.brave.com/OMh5IBD-3RPzrLZgVa_yDughdO6BC6IDhjU5q1jOFA4/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9tZWRp/YS5nZXR0eWltYWdl/cy5jb20vaWQvNTE0/ODk3NjAyL3Bob3Rv/L3dpbGQtY2F0cy5q/cGc_cz02MTJ4NjEy/Jnc9MCZrPTIwJmM9/aWlPNkJWdUhOa2Vz/dzZ4aTZMWVp6NUNa/MVh4LTRIdk5FRnBC/TFVDRERlMD0',
        'Bengal Tiger': 'https://imgs.search.brave.com/IWzLSwE3jCG5OfX-AhqrGVqWNDP2Kr91sgOl_RBFdpk/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9tZWRp/YS5nZXR0eWltYWdl/cy5jb20vaWQvNjg3/ODI0NzgwL3Bob3Rv/L3RpZ2VyLXBvcnRy/YWl0LmpwZz9zPTYx/Mng2MTImdz0wJms9/MjAmYz0zb0N6UUFh/UnNScmtIU0hEMlc3/X0czRVFsQzlWaVdQ/LW9YSWdwSk5pUER3',
        'Indian Wolf': 'https://imgs.search.brave.com/rjx51D6UQrSfITPbkSf1OxaeyAHdt6apA-at7CrrNAE/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9tZWRp/YS5pc3RvY2twaG90/by5jb20vaWQvMTQ2/NjM1NTAzNi9waG90/by90aGUtaW5kaWFu/LXdvbGYuanBnP3M9/NjEyeDYxMiZ3PTAm/az0yMCZjPWZPTGlu/TG82S1RUeF9qUTZM/NlBSdXJRLVZhcWZH/ZnAtRnZrcE9YbjU1/NFk9',
        'Barasingha': 'https://imgs.search.brave.com/JQM_O1vvX2-8RQfxwTuuGkTeJ8eUUgUZEM5cwnhSqdk/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9tZWRp/YS5pc3RvY2twaG90/by5jb20vaWQvODM1/ODgyNzI0L3Bob3Rv/L2luZGlhbi1iYXJh/c2luZ2hhLW9yLXN3/YW1wLWRlZXIuanBn/P3M9NjEyeDYxMiZ3/PTAmaz0yMCZjPUZX/OFZvaHd3RUFGcE5H/Wi1SdEJCa1ZzV0RU/d1JnNmY0VEc5djg2/Z05NVk09',
        'default': 'https://imgs.search.brave.com/IWzLSwE3jCG5OfX-AhqrGVqWNDP2Kr91sgOl_RBFdpk/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9tZWRp/YS5nZXR0eWltYWdl/cy5jb20vaWQvNjg3/ODI0NzgwL3Bob3Rv/L3RpZ2VyLXBvcnRy/YWl0LmpwZz9zPTYx/Mng2MTImdz0wJms9/MjAmYz0zb0N6UUFh/UnNScmtIU0hEMlc3_X0czRVFsQzlWaVdQLW9YSWdwSk5pUER3'
    }
    
    selected_region = st.selectbox("Select Region", options=df['Region'].unique())
    
    if selected_region:
        st.markdown(f"### 🏞️ {selected_region} - Endangered Species")
        
        # Show species cards in a 2-column layout
        cols = st.columns(2)
        for i, species in enumerate(endangered_species.get(selected_region, [])):
            with cols[i % 2]:
                with st.expander(f"🦏 {species}", expanded=True):
                    # Create a container for the image with fixed height
                    image_placeholder = st.empty()
                    
                    # Get the image URL
                    image_url = wildlife_images.get(species, wildlife_images['default'])
                    
                    # Use HTML to display the image with better control
                    st.markdown(
                        f'<div style="display: flex; justify-content: center; margin: 10px 0;">'
                        f'<img src="{image_url}" style="max-width: 100%; max-height: 200px; object-fit: cover; border-radius: 8px;">'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                    
                    # Add caption
                    st.caption(f"{species} in {selected_region}")
                    
                    # Conservation status
                    status = np.random.choice(['Critically Endangered', 'Endangered', 'Vulnerable'])
                    progress = {
                        'Critically Endangered': np.random.randint(20, 50),
                        'Endangered': np.random.randint(50, 70),
                        'Vulnerable': np.random.randint(70, 90)
                    }
                    st.progress(progress[status] / 100, 
                              f"Conservation Status: {status} ({progress[status]}% secure)")
        
        # Conservation efforts
        st.markdown("### 🛡️ Conservation Efforts")
        project = df[df['Region'] == selected_region]['Project'].iloc[0]
        st.info(f"**Active Project:** {project}")
        st.metric("Trees Planted (2020-2023)", f"{df[df['Region'] == selected_region]['Trees_Planted'].sum():,}")

def show_weather_impact():
    """Show weather impact on forests"""
    st.title("🌦️ Weather Impact on Forests")
    
    selected_region = st.selectbox("Select Region", 
                                 options=df['Region'].unique(),
                                 key='weather_region')
    
    if selected_region:
        region_df = df[df['Region'] == selected_region]
        
        # Temperature impact
        st.markdown("### 🌡️ Temperature Trends")
        fig = px.line(
            region_df, 
            x='Year', 
            y='Temperature',
            title=f'Temperature Trend in {selected_region}'
        )
        st.plotly_chart(fig, use_container_width=True, key=f'temp_chart_{selected_region}')
        
        # Rainfall impact
        st.markdown("### 🌧️ Rainfall Patterns")
        fig = px.bar(
            region_df, 
            x='Year', 
            y='Rainfall',
            title=f'Annual Rainfall in {selected_region} (mm)'
        )
        st.plotly_chart(fig, use_container_width=True, key=f'rainfall_chart_{selected_region}')
        
        # Impact on deforestation
        st.markdown("### 📊 Weather Impact on Deforestation")
        fig = px.scatter(
            region_df,
            x='Temperature',
            y='Deforestation_Rate',
            size='Rainfall',
            color='Year',
            hover_data=['Year'],
            title=f'Weather Impact in {selected_region} (Size = Rainfall)'
        )
        st.plotly_chart(fig, use_container_width=True, key=f'impact_chart_{selected_region}')

def initialize_predictor():
    """Initialize the afforestation predictor"""
    if 'predictor' not in st.session_state:
        st.session_state.predictor = AfforestationPredictor()
        
        # Generate and train on sample data if model doesn't exist
        if not os.path.exists('models/afforestation_model.joblib'):
            with st.spinner('Training prediction model...'):
                regions = ['Western Ghats', 'Eastern Ghats', 'Northeast India', 'Central India']
                sample_data = st.session_state.predictor.generate_sample_data(regions)
                st.session_state.predictor.train_model(sample_data)
    
    return st.session_state.predictor

def show_afforestation():
    """Show afforestation projects with advanced prediction features"""
    st.title("🌱 Afforestation Analysis & Prediction")
    
    # Initialize predictor
    predictor = initialize_predictor()
    
    # Project images mapping with reliable image URLs
    project_images = {
        'Western Ghats': 'https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=800',
        'Eastern Ghats': 'https://blog-content.ixigo.com/wp-content/uploads/2016/06/shutterstock_274056443.jpg',  # User-provided Eastern Ghats image
        'Northeast India': 'https://images.unsplash.com/photo-1587474260584-136574528ed5?w=800',  # Updated URL for Northeast India
        'Central India': 'https://images.unsplash.com/photo-1447752875215-b2761acb3c5d?w=800',
        'default': 'https://images.unsplash.com/photo-1429087969512-1e85aab26813?w=800'
    }
    
    # Local fallback images (stored in assets/ folder)
    local_images = {
        'Western Ghats': 'assets/western_ghats.jpg',
        'Eastern Ghats': 'assets/eastern_ghats.jpg',
        'Northeast India': 'assets/northeast_india.jpg',
        'Central India': 'assets/central_india.jpg',
        'default': 'assets/default_forest.jpg'
    }
    
    # Project descriptions
    project_descriptions = {
        'Western Ghats': "Focusing on restoring the rich biodiversity of the Western Ghats through native species plantation.",
        'Eastern Ghats': "Addressing soil erosion and water conservation through strategic afforestation.",
        'Northeast India': "Protecting and expanding the unique rainforest ecosystems of Northeast India.",
        'Central India': "Creating green corridors to connect fragmented tiger habitats and restore degraded forests."
    }
    
    # Show project cards
    for region in df['Region'].unique():
        region_data = df[df['Region'] == region].iloc[0]
        
        with st.expander(f"🌲 {region}", expanded=True):
            cols = st.columns([1, 2])
            
            with cols[0]:
                # Display project image with multiple fallback options
                col1, col2 = st.columns([2, 3])
                with col1:
                    image_shown = False
                    
                    # Try loading from URL first
                    if not image_shown:
                        try:
                            st.image(project_images.get(region, project_images['default']),
                                   use_container_width=True,
                                   caption=f"Afforestation Project in {region}")
                            image_shown = True
                        except:
                            pass
                    
                    # If URL fails, try local image
                    if not image_shown:
                        try:
                            local_path = local_images.get(region, local_images['default'])
                            st.image(local_path,
                                   use_container_width=True,
                                   caption=f"{region} Forest Region")
                            image_shown = True
                        except:
                            pass
                    
                    # If all else fails, show a placeholder
                    if not image_shown:
                        st.warning("Could not load project image.")
                        st.image("https://images.unsplash.com/photo-1429087969512-1e85aab26813?w=800",
                               use_container_width=True,
                               caption="Forest Conservation Project")
                
                with col2:
                    st.markdown("### 🌱 Custom Prediction")
                    with st.form(key=f'prediction_form_{region}'):
                        st.markdown("#### Enter Environmental Factors")
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            soil = st.slider("Soil Fertility (0-1)", 0.0, 1.0, 0.5, 0.1, key=f'soil_{region}')
                            rain = st.slider("Annual Rainfall (mm)", 500, 3000, 1500, 100, key=f'rain_{region}')
                            temp = st.slider("Avg Temperature (°C)", 15.0, 35.0, 25.0, 0.5, key=f'temp_{region}')
                            
                        with col2:
                            elev = st.slider("Elevation (m)", 0, 3000, 500, 100, key=f'elev_{region}')
                            slope = st.slider("Slope (degrees)", 0, 60, 15, 1, key=f'slope_{region}')
                            pop_density = st.slider("Population Density (per km²)", 10, 2000, 200, 10, key=f'pop_{region}')
                        
                        predict_btn = st.form_submit_button("Predict Suitability")
                        
                        if predict_btn:
                            with st.spinner('Analyzing...'):
                                input_data = {
                                    'soil_fertility': soil,
                                    'rainfall': rain,
                                    'temperature': temp,
                                    'elevation': elev,
                                    'slope': slope,
                                    'existing_vegetation': 0.3,
                                    'population_density': pop_density,
                                    'distance_to_water': 5.0  # Default value
                                }
                                
                                try:
                                    score = predictor.predict_suitability(input_data)
                                    st.success(f"Predicted Suitability Score: {score:.2f}/1.0")
                                    
                                    # Show interpretation
                                    if score > 0.7:
                                        st.info("✅ Excellent: This area is highly suitable for afforestation")
                                    elif score > 0.5:
                                        st.info("👍 Good: This area is suitable for afforestation")
                                    elif score > 0.3:
                                        st.info("⚠️ Moderate: This area may require additional interventions")
                                    else:
                                        st.warning("❌ Challenging: This area has limited suitability for afforestation")
                                        
                                except Exception as e:
                                    st.error(f"Error in prediction: {str(e)}")
                
                # Quick stats
                st.markdown("### 📊 Project Stats")
                st.metric("Area Covered", f"{np.random.randint(500, 2000):,} hectares")
                st.metric("Local Employment Generated", f"{np.random.randint(50, 300):,} jobs")
                st.metric("Biodiversity Index", f"+{np.random.randint(5, 15)}%")
            
            with cols[1]:
                st.markdown(f"### {region_data['Project']}")
                st.markdown(project_descriptions[region])
                
                # Project details in columns
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("#### 📍 Location")
                    st.markdown(f"- Region: {region}")
                    st.markdown(f"- Start Year: 2020")
                    st.markdown(f"- Projected Duration: 10 years")
                    
                    # Native species planted
                    st.markdown("#### 🌳 Native Species")
                    species = {
                        'Western Ghats': ["Teak", "Sandalwood", "Rosewood", "Bamboo"],
                        'Eastern Ghats': ["Sal", "Arjun", "Neem", "Bamboo"],
                        'Northeast India': ["Gamhar", "Hollong", "Agar", "Bamboo"],
                        'Central India': ["Teak", "Sal", "Mahua", "Bamboo"]
                    }
                    for s in species[region]:
                        st.markdown(f"- {s}")
                
                with col2:
                    # Current progress
                    st.markdown("#### 📈 Progress")
                    target_trees = 50000
                    current_trees = region_data['Trees_Planted']
                    progress = min(100, int((current_trees / target_trees) * 100))
                    
                    # Progress and metrics in columns
                    col1, col2 = st.columns(2)
                    with col1:
                        # Progress bar with animation
                        st.metric("Plantation Target", f"{progress}% Complete")
                        st.progress(progress / 100)
                        st.caption(f"{current_trees:,} of {target_trees:,} trees planted")
                    
                    with col2:
                        # Impact metrics
                        co2_absorbed = current_trees * 21.8  # kg CO2 per tree per year
                        st.metric("🌱 Annual CO2 Absorption", f"{co2_absorbed:,.0f} kg/year")
                        st.metric("💧 Water Conservation", f"{current_trees * 100:,.0f} liters/day")
                        st.metric("🌳 Biodiversity Index", f"{min(100, int(40 + (progress * 0.6)))}/100")
                    
                    # Suitability Analysis
                    st.markdown("#### 🌱 Suitability Analysis")
                
                    # Generate region data for prediction
                    region_data = {
                        'soil_fertility': np.random.uniform(0.4, 0.9),
                        'rainfall': np.random.normal(1500, 300),
                        'temperature': np.random.normal(25, 5),
                        'elevation': np.random.uniform(100, 2000),
                        'slope': np.random.uniform(0, 30),
                        'existing_vegetation': np.random.uniform(0.1, 0.8),
                        'population_density': np.random.uniform(50, 1000),
                        'distance_to_water': np.random.uniform(0.1, 20),
                    }
                
                    # Calculate suitability score
                    suitability_score = predictor.predict_suitability(region_data)
                
                    # Display score with color coding
                    score_color = "#2ecc71" if suitability_score > 0.6 else "#f39c12" if suitability_score > 0.3 else "#e74c3c"
                    
                    # Determine the message based on score
                    if suitability_score > 0.7:
                        message = "Excellent area for afforestation!"
                    elif suitability_score > 0.5:
                        message = "Good potential for afforestation"
                    elif suitability_score > 0.3:
                        message = "Moderate potential, may require additional interventions"
                    else:
                        message = "Challenging conditions for afforestation"
                    
                    # Create the HTML
                    html_content = f"""
                    <div style='background-color:#f8f9fa; padding:15px; border-radius:10px; margin:10px 0;'>
                        <h4 style='margin:0 0 10px 0;'>Afforestation Suitability Score</h4>
                        <div style='background-color:#ecf0f1; height:30px; border-radius:5px; margin-bottom:10px;'>
                            <div style='background-color:{score_color}; width:{suitability_score*100}%; height:100%; 
                                        border-radius:5px; display:flex; align-items:center; justify-content:center; 
                                        color:white; font-weight:bold;'>{suitability_score:.1f}/1.0</div>
                        </div>
                        <p style='margin:5px 0; font-size:0.9em;'>{message}</p>
                    </div>
                    """
                    st.markdown(html_content, unsafe_allow_html=True)
                
                    # Future Projections
                    st.markdown("#### 📊 5-Year Projections")
                    with st.spinner('Generating predictions...'):
                        future = predictor.generate_future_predictions(region)
                        
                        # Create tabs for different visualizations
                        tab1, tab2, tab3 = st.tabs(["Tree Growth", "CO₂ Sequestration", "Suitability Trend"])
                        
                        with tab1:
                            fig = px.line(
                                future, 
                                x='year', 
                                y='predicted_trees',
                                title=f'Predicted Tree Growth - {region}',
                                labels={'year': 'Year', 'predicted_trees': 'Number of Trees'}
                            )
                            st.plotly_chart(fig, use_container_width=True, key=f'tree_growth_{region}')
                        
                        with tab2:
                            fig = px.area(
                                future,
                                x='year',
                                y='co2_sequestration',
                                title=f'Predicted CO₂ Sequestration - {region}',
                                labels={'year': 'Year', 'co2_sequestration': 'CO₂ Sequestration (kg/year)'}
                            )
                            st.plotly_chart(fig, use_container_width=True, key=f'co2_sequestration_{region}')
                        
                        with tab3:
                            fig = px.line(
                                future,
                                x='year',
                                y='suitability_score',
                                title=f'Predicted Suitability Trend - {region}',
                                labels={'year': 'Year', 'suitability_score': 'Suitability Score (0-1)'}
                            )
                            fig.update_yaxes(range=[0, 1])
                            st.plotly_chart(fig, use_container_width=True, key=f'suitability_trend_{region}')
                
                    # Generate report button
                    if st.button(f"📄 Generate Report for {region}", key=f"report_{region}"):
                        pdf = generate_pdf_report(region, region_data)
                        st.markdown(create_download_link(pdf, f"{region}_forest_report.pdf"), 
                                  unsafe_allow_html=True)
                
                st.markdown("---")

# Main app
st.sidebar.title("🌲 Navigation")
page = st.sidebar.radio("Go to", [
    "🏠 Home", 
    "📊 Analysis", 
    "🔮 Prediction",
    "🦁 Wildlife",
    "🌦️ Weather Impact",
    "🌱 Afforestation"
])

if page == "🏠 Home":
    show_home()
elif page == "📊 Analysis":
    show_analysis()
elif page == "🔮 Prediction":
    show_prediction()
elif page == "🦁 Wildlife":
    show_wildlife()
elif page == "🌦️ Weather Impact":
    show_weather_impact()
elif page == "🌱 Afforestation":
    show_afforestation()

# Add some styling
st.markdown("""
<style>
    .main {background-color: #f8f9fa;}
    .stButton>button {width: 100%;}
    .stTextInput>div>div>input {background-color: #f0f2f6;}
    
    /* Card styling */
    .card {
        background-color: white;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #888;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #555;
    }
    
    /* Custom tooltips */
    .tooltip {
        position: relative;
        display: inline-block;
    }
    
    .tooltip .tooltiptext {
        visibility: hidden;
        width: 200px;
        background-color: #333;
        color: #fff;
        text-align: center;
        border-radius: 6px;
        padding: 5px;
        position: absolute;
        z-index: 1;
        bottom: 125%;
        left: 50%;
        transform: translateX(-50%);
        opacity: 0;
        transition: opacity 0.3s;
    }
    
    .tooltip:hover .tooltiptext {
        visibility: visible;
        opacity: 1;
    }
</style>
""", unsafe_allow_html=True)

# Add a footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; font-size: 0.9em;">
    <p>🌍 Indian Forest Monitoring System | Made with ❤️ for a Greener India</p>
    <p>ℹ️ Data is simulated for demonstration purposes</p>
</div>
""", unsafe_allow_html=True)
