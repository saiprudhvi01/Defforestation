import folium
from streamlit_folium import folium_static
import streamlit as st
import pandas as pd
import numpy as np

# Indian forest regions with approximate coordinates and sample data
INDIAN_FORESTS = {
    'Western Ghats': {
        'location': [10.0, 76.5],
        'area_km2': 160000,
        'biodiversity': 'Very High',
        'threat_level': 'High',
        'defor_rate': 0.8,
        'color': 'darkgreen'
    },
    'Eastern Ghats': {
        'location': [15.5, 80.0],
        'area_km2': 75000,
        'biodiversity': 'High',
        'threat_level': 'Medium',
        'defor_rate': 0.5,
        'color': 'green'
    },
    'Northeast India': {
        'location': [25.0, 93.0],
        'area_km2': 262379,
        'biodiversity': 'Extremely High',
        'threat_level': 'Very High',
        'defor_rate': 1.2,
        'color': 'darkred'
    },
    'Central India': {
        'location': [22.0, 81.0],
        'area_km2': 347000,
        'biodiversity': 'Medium',
        'threat_level': 'Medium',
        'defor_rate': 0.6,
        'color': 'orange'
    },
    'Himalayan Foothills': {
        'location': [30.0, 79.0],
        'area_km2': 490000,
        'biodiversity': 'High',
        'threat_level': 'Low',
        'defor_rate': 0.3,
        'color': 'lightgreen'
    }
}

def create_india_forest_map():
    """Create a Folium map centered on India with forest regions"""
    # Center on India
    m = folium.Map(location=[20.5937, 78.9629], zoom_start=5, tiles='OpenStreetMap')
    
    # Add forest regions
    for name, data in INDIAN_FORESTS.items():
        folium.CircleMarker(
            location=data['location'],
            radius=np.sqrt(data['area_km2']/1000),  # Scale marker size by area
            popup=f"""
            <b>{name}</b><br>
            Area: {data['area_km2']:,.0f} km²<br>
            Biodiversity: {data['biodiversity']}<br>
            Threat Level: {data['threat_level']}<br>
            Deforestation Rate: {data['defor_rate']}%/year
            """,
            color=data['color'],
            fill=True,
            fill_color=data['color'],
            fill_opacity=0.6
        ).add_to(m)
    
    # Add legend
    legend_html = """
    <div style="position: fixed; 
                bottom: 50px; left: 50px; width: 180px; height: 150px; 
                border:2px solid grey; z-index:9999; font-size:14px;
                background-color:white;
                padding: 10px;
                border-radius: 5px;">
      <p style="margin:0;"><b>Forest Legend</b></p>
      <p style="margin:2px;">
        <span style="background:darkgreen; width:15px; height:15px; 
                     display:inline-block; margin-right:5px;"></span>Very High
      </p>
      <p style="margin:2px;">
        <span style="background:green; width:15px; height:15px; 
                     display:inline-block; margin-right:5px;"></span>High
      </p>
      <p style="margin:2px;">
        <span style="background:orange; width:15px; height:15px; 
                     display:inline-block; margin-right:5px;"></span>Medium
      </p>
      <p style="margin:2px;">
        <span style="background:lightgreen; width:15px; height:15px; 
                     display:inline-block; margin-right:5px;"></span>Low
      </p>
    </div>
    """
    
    return m, legend_html

def show_region_mapping():
    """Display the interactive map with Indian forest regions"""
    st.markdown("### Interactive Map of Indian Forest Regions")
    st.markdown("""
    This map shows the major forest regions of India. Click on the markers to see details about each region.
    The size of the marker represents the relative size of the forest area.
    """)
    
    # Create and display the map
    m, legend = create_india_forest_map()
    folium_static(m, width=800, height=600)
    st.components.v1.html(legend, height=200)
    
    # Add region selector for detailed view
    selected_region = st.selectbox(
        "Select a region for detailed analysis:",
        list(INDIAN_FORESTS.keys())
    )
    
    if selected_region:
        region_data = INDIAN_FORESTS[selected_region]
        st.markdown(f"### {selected_region} - Forest Details")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Total Area", f"{region_data['area_km2']:,.0f} km²")
            st.metric("Biodiversity", region_data['biodiversity'])
            
        with col2:
            st.metric("Threat Level", region_data['threat_level'])
            st.metric("Annual Deforestation Rate", f"{region_data['defor_rate']}%")
        
        # Add a simple prediction based on current rate
        years = st.slider("Project deforestation over years:", 1, 50, 10)
        future_loss = (region_data['area_km2'] * (1 - (1 - region_data['defor_rate']/100) ** years))
        remaining_forest = region_data['area_km2'] - future_loss
        
        st.metric(
            f"Projected forest loss in {years} years",
            f"{future_loss:,.0f} km²",
            delta=f"{region_data['defor_rate']}% annual loss"
        )
        
        # Show a simple progress bar
        st.markdown("**Forest Cover Projection**")
        current_pct = 100
        future_pct = (remaining_forest / region_data['area_km2']) * 100
        
        col1, col2 = st.columns([1, 3])
        with col1:
            st.metric("Current", f"{current_pct:.1f}%")
            st.metric("Future", f"{future_pct:.1f}%")
        with col2:
            st.progress(int(current_pct))
            st.progress(int(future_pct))
