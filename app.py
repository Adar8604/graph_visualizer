import streamlit as st

from graph_service import GraphService
from graph_visualizer import GraphVisualizer

st.set_page_config(
    page_title="KYC Link Analysis",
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

st.title("🔗 KYC Link Analysis")

# ---------------------------------------------------
# Sidebar
# ---------------------------------------------------

with st.sidebar:

    st.header("Upload Excel")

    uploaded_file = st.file_uploader(
        "Choose Excel",
        type=["xlsx"]
    )

    if st.button("Import Data"):

        if uploaded_file is not None:

            with st.spinner("Importing..."):

                stats = service.import_excel(uploaded_file)

            st.success("Import Complete")

            st.write(stats)

# ---------------------------------------------------
# Statistics
# ---------------------------------------------------

stats = service.statistics()

c1, c2, c3, c4 = st.columns(4)

c1.metric("Customers", stats["Customer"])
c2.metric("PAN", stats["PAN"])
c3.metric("Accounts", stats["Account"])
c4.metric("Mobiles", stats["Mobile"])

c1, c2, c3, c4 = st.columns(4)

c1.metric("Emails", stats["Email"])
c2.metric("UPI", stats["UPI"])
c3.metric("Address", stats["Address"])
c4.metric("IFSC", stats["IFSC"])

st.divider()

# ---------------------------------------------------
# Search
# ---------------------------------------------------

col1, col2 = st.columns([3,1])

with col1:

    search = st.text_input(
        "Search",
        placeholder="PAN / Mobile / Email / Account"
    )

with col2:

    depth = st.selectbox(

        "Hop Depth",

        [

            1,
            2,
            3,
            4,
            5,
            6

        ],

        index=0

    )

# ---------------------------------------------------
# Graph
# ---------------------------------------------------

if st.button("Search"):

    if search.strip() == "":

        st.warning("Enter a value")

    else:

        with st.spinner("Searching..."):

            nodes, edges = service.search(search, depth)

        if len(nodes) == 0:

            st.error("No Results Found")

        else:

            st.success(
                f"Found {len(nodes)} Nodes and {len(edges)} Relationships"
            )

            visualizer.show(nodes, edges)