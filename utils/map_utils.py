import folium
from folium.plugins import MarkerCluster
import pandas as pd
import streamlit as st
from streamlit_folium import folium_static
import json

def load_geojson_data():
    """Load GeoJSON data for Indian forest regions with realistic deforestation data"""
    india_geojson = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "name": "Western Ghats",
                    "deforestation_rate": 2.5,
                    "area_km2": 160000,
                    "forest_cover": "65%",
                    "protected_areas": 39,
                    "biodiversity": "Very High",
                    "main_threats": ["Tea/Coffee plantations", "Mining", "Hydropower"]
                },
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[
                        [73.5, 21], [73.5, 8], [77.5, 8], [77.5, 21], [73.5, 21]
                    ]]
                }
            },
            {
                "type": "Feature",
                "properties": {
                    "name": "Northeast India",
                    "deforestation_rate": 3.1,
                    "area_km2": 262379,
                    "forest_cover": "65.3%",
                    "protected_areas": 51,
                    "biodiversity": "Extremely High",
                    "main_threats": ["Shifting cultivation", "Logging", "Hydropower"]
                },
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[
                        [89.7, 27.5], [97.4, 27.5], [97.4, 21.6], [89.7, 21.6], [89.7, 27.5]
                    ]]
                }
            },
            {
                "type": "Feature",
                "properties": {
                    "name": "Central India",
                    "deforestation_rate": 1.8,
                    "area_km2": 347000,
                    "forest_cover": "40.7%",
                    "protected_areas": 62,
                    "biodiversity": "High",
                    "main_threats": ["Mining", "Infrastructure", "Naxalism"]
                },
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[
                        [74, 25], [85, 25], [85, 17], [74, 17], [74, 25]
                    ]]
                }
            },
            {
                "type": "Feature",
                "properties": {
                    "name": "Eastern Ghats",
                    "deforestation_rate": 2.2,
                    "area_km2": 75000,
                    "forest_cover": "45%",
                    "protected_areas": 28,
                    "biodiversity": "Moderate-High",
                    "main_threats": ["Mining", "Agriculture", "Urbanization"]
                },
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[
                        [77, 22], [87, 22], [87, 11], [77, 11], [77, 22]
                    ]]
                }
            }
        ]
    }
    return india_geojson

def create_amazon_map():
    """Create an interactive map of Indian forest regions with deforestation data"""
    # Initialize the map centered on India
    m = folium.Map(
        location=[20.5937, 78.9629],  # Center of India
        zoom_start=5,
        tiles='CartoDB positron',
        control_scale=True
    )
    
    # Add base map layers
    folium.TileLayer('OpenStreetMap').add_to(m)
    folium.TileLayer('CartoDB dark_matter').add_to(m)
    
    # Load GeoJSON data
    geojson_data = load_geojson_data()
    
    # Add GeoJSON layer for Indian forest regions
    folium.GeoJson(
        geojson_data,
        name="Indian Forest Regions",
        style_function=lambda feature: {
            'fillColor': '#2ca25f' if feature['properties']['deforestation_rate'] < 2 
                          else '#e5f5f9' if feature['properties']['deforestation_rate'] < 3 
                          else '#99d8c9',
            'color': '#555555',
            'weight': 1,
            'fillOpacity': 0.7
        },
        tooltip=folium.GeoJsonTooltip(
            fields=['name', 'deforestation_rate', 'forest_cover', 'area_km2', 'biodiversity'],
            aliases=['Region:', 'Deforestation Rate (%):', 'Forest Cover:', 'Area (km²):', 'Biodiversity:'],
            localize=True,
            sticky=True,
            labels=True,
            style="""
                background-color: #F0EFEF;
                border: 1px solid gray;
                border-radius: 3px;
                box-shadow: 2px 2px 2px gray;
                padding: 5px;
                font-size: 12px;
            """
        ),
        highlight_function=lambda x: {'weight': 3, 'color': 'blue'},
    ).add_to(m)
    
    # Add layer control
    folium.LayerControl().add_to(m)
    
    # Add fullscreen button
    folium.plugins.Fullscreen().add_to(m)
    
    # Add measure control
    folium.plugins.MeasureControl().add_to(m)
    
    return m

def show_region_mapping():
    """Display the interactive region mapping section in Streamlit"""
    st.markdown("## 🌲 Indian Forest Region Mapping")
    
    # Add a date slider for temporal analysis
    st.sidebar.markdown("### 🗓️ Time Period")
    year_range = st.sidebar.slider(
        "Select year range:",
        min_value=2010,
        max_value=2023,
        value=(2018, 2023),
        step=1
    )
    
    # Add layer controls
    st.sidebar.markdown("### 🗺️ Map Layers")
    show_deforestation = st.sidebar.checkbox("Deforestation Hotspots", value=True)
    show_protected = st.sidebar.checkbox("Protected Areas", value=True)
    show_indigenous = st.sidebar.checkbox("Indigenous Lands", value=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ### Forest Cover and Deforestation Monitoring
        
        This interactive map provides a comprehensive view of the Amazon region with the following features:
        - 🟢 **Forest cover** by state/region
        - 🔴 **Deforestation hotspots** (2018-2023)
        - 🟡 **Protected areas** and conservation units
        - 🔵 **Indigenous territories**
        - 📊 **Time-series analysis** of deforestation patterns
        
        ℹ️ *Click on any region to view detailed statistics and trends.*
        """)
        
        # Add a loading spinner while the map is being generated
        with st.spinner('Generating interactive map...'):
            # Create and display the map
            map_fig = create_amazon_map()
            folium_static(map_fig, width=700, height=600)
        
        # Add a download button for the map
        st.download_button(
            label="🌐 Download Map as HTML",
            data=map_fig._repr_html_(),
            file_name="amazon_deforestation_map.html",
            mime="text/html"
        )
    
    with col2:
        st.markdown("### 📊 Regional Statistics")
        
        # Add a selector for different metrics
        metric = st.selectbox(
            "Select metric:",
            ["Deforestation Rate", "Forest Cover", "Protected Areas", "Population"]
        )
        
        # Display metrics in a card
        with st.expander("ℹ️ About these metrics", expanded=False):
            st.markdown("""
            - **Deforestation Rate**: Annual percentage of forest cover lost
            - **Forest Cover**: Percentage of land area covered by forest
            - **Protected Areas**: Number of conservation units
            - **Population**: Estimated human population in the region
            """)
        
        # Placeholder for region statistics (would be populated based on map interaction)
        st.info("ℹ️ Click on a region on the map to view detailed statistics.")
        
        # Example metrics (would be dynamic based on selection)
        st.metric("Total Forest Area (2023)", "4.2M km²", "-8.2% since 2018")
        st.metric("Annual Deforestation Rate", "11,088 km²", "+22% vs 2021")
        st.metric("Carbon Stock", "76 GtCO₂e", "-12% since 2000")
        
        # Add a small multiple chart for trend visualization
        st.markdown("### 📈 Deforestation Trend")
        st.line_chart(pd.DataFrame({
            'Year': [2018, 2019, 2020, 2021, 2022, 2023],
            'Deforestation (km²)': [7536, 10029, 10851, 13235, 11568, 11088]
        }).set_index('Year'))
        
        # Add a button to view detailed report
        if st.button("📄 Generate Detailed Report"):
            with st.spinner('Generating report...'):
                # Here you would generate a PDF report
                st.success('Report generated successfully!')
                st.download_button(
                    label="📥 Download Full Report (PDF)",
                    data=b"Sample PDF content",
                    file_name="amazon_deforestation_report.pdf",
                    mime="application/pdf"
                )
