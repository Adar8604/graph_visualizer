import streamlit as st
import pandas as pd

from graph_service import GraphService
from graph_visualizer import GraphVisualizer

st.set_page_config(
    page_title="Dynamic Graph Analysis",
    layout="wide"
)

# ---------------------------------------------------
# Services
# ---------------------------------------------------

if "service" not in st.session_state:
    st.session_state.service = GraphService()

if "visualizer" not in st.session_state:
    st.session_state.visualizer = GraphVisualizer()

service = st.session_state.service
visualizer = st.session_state.visualizer

# ---------------------------------------------------
# Title
# ---------------------------------------------------

st.title("🔗 Dynamic Graph Analysis")

# ---------------------------------------------------
# Sidebar
# ---------------------------------------------------

with st.sidebar:
    st.header("Upload Dataset")
    
    uploaded_file = st.file_uploader(
        "Choose Excel",
        type=["xlsx"]
    )

    if uploaded_file is not None:
        # Read file into dataframe here
        df = pd.read_excel(uploaded_file)
        
        st.success(f"Loaded {len(df)} rows")
        
        # Dynamic Root Selection
        columns = df.columns.tolist()
        root_col = st.selectbox(
            "Select Root (Central) Column", 
            options=columns,
            help="This column will act as the central node. All other columns will connect to it."
        )

        if st.button("Import Data"):
            with st.spinner("Importing into Neo4j..."):
                stats = service.import_excel(df, root_col)
            st.success("Import Complete")

# ---------------------------------------------------
# Statistics (Dynamic)
# ---------------------------------------------------

stats = service.statistics()

if stats:
    # Remove relationships from the dict to display separately
    rel_count = stats.pop("Relationships", 0)
    
    st.subheader("Database Metrics")
    st.write(f"**Total Relationships:** {rel_count}")
    
    # Create dynamic columns (4 per row) for the metric cards
    cols = st.columns(4)
    idx = 0
    for label, count in stats.items():
        cols[idx % 4].metric(label, count)
        idx += 1

st.divider()

# ---------------------------------------------------
# Search
# ---------------------------------------------------

col1, col2 = st.columns([3,1])

with col1:
    search = st.text_input(
        "Universal Search",
        placeholder="Enter any value (e.g. ID, Email, Phone)..."
    )

with col2:
    depth = st.selectbox(
        "Hop Depth",
        [1, 2, 3, 4, 5, 6],
        index=0
    )

# ---------------------------------------------------
# Graph
# ---------------------------------------------------

if st.button("Search Graph"):
    if search.strip() == "":
        st.warning("Enter a value to search")
    else:
        with st.spinner("Searching Connections..."):
            nodes, edges = service.search(search, depth)

        if len(nodes) == 0:
            st.error("No Results Found")
        else:
            st.success(f"Found {len(nodes)} Nodes and {len(edges)} Relationships")
            visualizer.show(nodes, edges)