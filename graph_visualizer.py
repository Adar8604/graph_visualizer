import tempfile
import os

from pyvis.network import Network
import streamlit.components.v1 as components


class GraphVisualizer:

    def __init__(self):
        
        # Predefined professional flat color palette
        self.palette = [
            "#EE79A4", "#E5A8D9", "#BAA867", "#A8E6F0", 
            "#AAF2C9", "#FFC681", "#C7A2B0", "#8CB4E2",
            "#D0E6A5", "#FF9F80", "#C5A3FF", "#6DD5ED"
        ]
        
        # State to keep track of dynamically assigned colors
        self.assigned_colors = {}
        self.color_index = 0

    def get_color_for_label(self, label):
        """Assigns and remembers a color for any new label it encounters."""
        if label not in self.assigned_colors:
            self.assigned_colors[label] = self.palette[self.color_index % len(self.palette)]
            self.color_index += 1
        return self.assigned_colors[label]


    def show(self, neo4j_nodes, neo4j_edges):

        net = Network(
            height="800px",
            width="100%",
            bgcolor="#111111",
            font_color="white",
            notebook=False,
            directed=True
        )

        for node in neo4j_nodes:
            label = node["label"]
            props = node.get("properties", {})
            tooltip = ""
            for k, v in props.items():
                tooltip += f"{k} : {v}<br>"

            # Dynamically fetch color based on the label
            node_color = self.get_color_for_label(label)

            # Make the node slightly larger, logic could be applied here if needed
            size = 25 

            net.add_node(
                str(node["id"]),
                label=node["title"],
                title=tooltip,
                color=node_color,
                shape="dot",
                size=size,
                group=label
            )

        for edge in neo4j_edges:
            net.add_edge(
                str(edge["source"]),
                str(edge["target"]),
                label=edge["label"],
                color="#AAAAAA"
            )

        net.set_options("""
        {
          "physics": {
            "enabled": true,
            "barnesHut": {
              "gravitationalConstant": -12000,
              "centralGravity": 0.05,
              "springLength": 250,
              "springConstant": 0.04,
              "damping": 0.4
            },
            "solver": "barnesHut"
          },
          "nodes": {
            "font": {
              "size": 18,
              "color": "white"
            },
            "borderWidth": 4,
            "shadow": {
              "enabled": true,
              "color": "rgba(0,0,0,0.5)",
              "size": 10,
              "x": 2,
              "y": 2
            }
          },
          "edges": {
            "color": "#AAAAAA",
            "smooth": {
              "enabled": true,
              "roundness": 0.2
            },
            "shadow": false,
            "arrows": {
              "to": {
                "enabled": true,
                "scaleFactor": 1
              }
            },
            "font": {
              "size": 14,
              "color": "#DDDDDD",
              "align": "middle",
              "strokeWidth": 0,
              "strokeColor": "rgba(0,0,0,0.5)"
            }
          },
          "interaction": {
            "hover": true,
            "navigationButtons": true,
            "keyboard": true
          }
        }
        """)

        temp_file = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".html"
        )

        net.save_graph(temp_file.name)

        with open(temp_file.name, "r", encoding="utf-8") as HtmlFile:
            source_code = HtmlFile.read()

        os.unlink(temp_file.name)

        components.html(
            source_code,
            height=820,
            scrolling=True
        )