import streamlit as st
import pandas as pd

from graph_service import GraphService
from graph_visualizer import GraphVisualizer

st.set_page_config(
    page_title="Large Scale KYC Link Analysis",
    layout="wide"
)

# ---------------------------------------------------
# Services Initialization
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

st.title("🛡️ GraphTrace")
st.caption("Entity resolution & network graph analysis for financial data")

# ---------------------------------------------------
# Sidebar - Multi File Upload
# ---------------------------------------------------

with st.sidebar:
    st.header("Upload Datasets")
    
    uploaded_files = st.file_uploader(
        "Choose Excel or CSV files",
        type=["xlsx", "csv"],
        accept_multiple_files=True
    )

    if uploaded_files:
        st.info(f"📁 {len(uploaded_files)} file(s) selected")
        
        # Read header from first file to detect columns dynamically
        first_file = uploaded_files[0]
        if first_file.name.endswith('.csv'):
            sample_df = pd.read_csv(first_file, nrows=5)
        else:
            sample_df = pd.read_excel(first_file, nrows=5)

        first_file.seek(0)
        columns = sample_df.columns.tolist()
        
        # 1. Select the Root
        root_col = st.selectbox(
            "Select Root (Central) Column", 
            options=columns,
            help="This column acts as the primary hub for linking attributes."
        )

        # 2. Select the Attributes to keep (defaults to all except root)
        available_attributes = [c for c in columns if c != root_col]
        
        selected_attributes = st.multiselect(
            "Select Attribute Columns to Link",
            options=available_attributes,
            default=available_attributes,
            help="Remove columns you do not want mapped in the graph (e.g., generic addresses, names)."
        )

        clear_existing = st.checkbox("Clear existing database before import", value=False)

        if st.button("Import"):
            if not selected_attributes:
                st.error("Please select at least one attribute column to link.")
            else:
                if clear_existing:
                    with st.spinner("Clearing Database..."):
                        service.clear_db()

                # Define exactly which columns to keep for processing
                columns_to_keep = [root_col] + selected_attributes

                # Step 1: Create indexes on dynamic columns (only the selected ones)
                service.prepare_indexes(columns_to_keep)

                # Step 2: Iterate through all uploaded files and process in chunks
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                chunk_size = 20000  # 20k rows per batch
                total_files = len(uploaded_files)

                for file_idx, file in enumerate(uploaded_files):
                    status_text.text(f"Processing {file.name} ({file_idx + 1}/{total_files})...")
                    
                    if file.name.endswith('.csv'):
                        # Streaming CSV chunks directly
                        for chunk in pd.read_csv(file, chunksize=chunk_size):
                            # Filter chunk to only include selected columns before sending to backend
                            filtered_chunk = chunk[columns_to_keep]
                            service.process_chunk(filtered_chunk, root_col)
                    else:
                        # Reading Excel file in chunks
                        full_df = pd.read_excel(file)
                        num_chunks = (len(full_df) // chunk_size) + 1
                        for i in range(num_chunks):
                            chunk = full_df.iloc[i * chunk_size : (i + 1) * chunk_size]
                            if not chunk.empty:
                                # Filter chunk to only include selected columns before sending to backend
                                filtered_chunk = chunk[columns_to_keep]
                                service.process_chunk(filtered_chunk, root_col)

                    progress_bar.progress((file_idx + 1) / total_files)

                st.success("Import Complete!")

# ---------------------------------------------------
# Statistics Display
# ---------------------------------------------------

stats = service.statistics()

if stats:
    rel_count = stats.pop("Relationships", 0)
    
    st.subheader("Database Metrics")
    st.write(f"**Total Relationships:** {rel_count:,}")
    
    cols = st.columns(4)
    idx = 0
    for label, count in stats.items():
        cols[idx % 4].metric(label, f"{count:,}")
        idx += 1

st.divider()

# ---------------------------------------------------
# Search & Visualization
# ---------------------------------------------------

col1, col2 = st.columns([3, 1])

with col1:
    search = st.text_input(
        "Universal Search",
        placeholder="Enter value..."
    )

with col2:
    depth = st.selectbox(
        "Hop Depth",
        [1, 2, 3, 4, 5, 6],
        index=0
    )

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