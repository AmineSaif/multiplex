import networkx as nx
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import math
from itertools import combinations

class GraphVisualizer:
    def __init__(self, G: nx.Graph, layers: list):
        """
        Initializes the GraphVisualizer with a NetworkX graph and its layers.
        """
        self.G = G
        self.layers = layers
        self.edge_colors = self.generate_edge_colors()
        self.inter_layer_colors = self.generate_inter_layer_colors()
        self.pos = self.layered_layout(layer_gap=6, scale=2)

    def generate_edge_colors(self):
        """
        Generates a base color for each layer using Plotly's qualitative palette.
        """
        base_colors = px.colors.qualitative.Plotly
        return {layer: base_colors[i % len(base_colors)] for i, layer in enumerate(self.layers)}

    def generate_inter_layer_colors(self):
        """
        Generates colors for inter-layer interactions using the Dark2 palette.
        """
        inter_layer_pairs = list(combinations(sorted(self.layers), 2))
        palette = px.colors.qualitative.Dark2
        color_dict = {}
        for i, pair in enumerate(inter_layer_pairs):
            color_dict[pair] = palette[i % len(palette)]
        return color_dict

    def layered_layout(self, layer_gap=6, scale=2):
        """
        Computes a layout by positioning nodes by layer.
        """
        pos = {}
        for idx, layer in enumerate(self.layers):
            nodes_in_layer = [n for n in self.G.nodes() if self.G.nodes[n]['layer'] == layer]
            if nodes_in_layer:
                subG = self.G.subgraph(nodes_in_layer)
                sub_pos = nx.circular_layout(subG, scale=scale)
                xs = [p[0] for p in sub_pos.values()]
                ys = [p[1] for p in sub_pos.values()]
                centroid = (np.mean(xs), np.mean(ys))

                # Calcul de la rotation pour éloigner chaque couche
                angle = idx * (math.pi / 6)
                cos_a = math.cos(angle)
                sin_a = math.sin(angle)

                for n in nodes_in_layer:
                    x, y = sub_pos[n]
                    x_centered = x - centroid[0]
                    y_centered = y - centroid[1]
                    x_rotated = x_centered * cos_a - y_centered * sin_a
                    y_rotated = x_centered * sin_a + y_centered * cos_a
                    new_x = x_rotated
                    new_y = y_rotated + idx * layer_gap
                    pos[n] = (new_x, new_y)

        # Si certains nœuds n'ont pas de position (cas extrême), on les fixe arbitrairement à (0, 0)
        for n in self.G.nodes():
            if n not in pos:
                pos[n] = (0, 0)

        return pos

    def add_opacity(self, color, opacity):
        """
        Converts a hex or rgb color to rgba format with the specified opacity.
        """
        if color.startswith("#"):
            r = int(color[1:3], 16)
            g = int(color[3:5], 16)
            b = int(color[5:7], 16)
            return f"rgba({r}, {g}, {b}, {opacity})"
        if color.startswith("rgb("):
            inside = color[4:-1]
            parts = inside.split(",")
            if len(parts) == 3:
                return f"rgba({parts[0].strip()}, {parts[1].strip()}, {parts[2].strip()}, {opacity})"
        return color

    def generate_background_shapes_and_annotations(self, margin_x=0.8, margin_y=0.8, layer_names=None):
        """
        Creates a background rectangle and annotation for each layer.
        """
        centers = {}
        local_dims = {}
        for layer in self.layers:
            layer_positions = [self.pos[n] for n in self.G.nodes() if self.G.nodes[n]['layer'] == layer]
            if layer_positions:
                xs = [p[0] for p in layer_positions]
                ys = [p[1] for p in layer_positions]
                center_x = np.mean(xs)
                center_y = np.mean(ys)
                width = (max(xs) - min(xs)) + 2 * margin_x
                height = (max(ys) - min(ys)) + 2 * margin_y
                centers[layer] = (center_x, center_y)
                local_dims[layer] = (width, height)
        
        if local_dims:
            global_width = max(width for width, _ in local_dims.values())
            global_height = max(height for _, height in local_dims.values())
        else:
            global_width = global_height = 1

        background_shapes = []
        layer_annotations = []
        layer_rectangles = {}

        for layer in self.layers:
            if layer in centers:
                center_x, center_y = centers[layer]
                x0 = center_x - global_width / 2
                x1 = center_x + global_width / 2
                y0 = center_y - global_height / 2
                y1 = center_y + global_height / 2
                layer_rectangles[layer] = (x0, y0, x1, y1)
                bg_color = "rgba(200,200,200,0.5)"
                background_shapes.append(dict(
                    type="rect",
                    xref="x",
                    yref="y",
                    x0=x0,
                    y0=y0,
                    x1=x1,
                    y1=y1,
                    fillcolor=bg_color,
                    opacity=0.5,
                    layer="below",
                    line=dict(width=0)
                ))
                annotation_text = (f"{layer_names.get(str(layer), layer)}"
                                   if layer_names is not None else f"Couche {layer}")
                layer_annotations.append(dict(
                    x=x1 - 0.2,
                    y=y1 - 0.2,
                    text=annotation_text,
                    showarrow=False,
                    font=dict(size=14, color="black"),
                    xanchor="right",
                    yanchor="top"
                ))
        return background_shapes, layer_annotations, layer_rectangles

    def group_edges_by_interaction(self, layer_names=None):
        """
        Groups graph edges into intra-layer and inter-layer interactions.
        """
        edge_groups = {}
        edge_group_labels = {}
        edge_group_colors = {}

        for u, v, data in self.G.edges(data=True):
            if u[1] == v[1]:
                group_key = f"intra_{u[1]}"
                group_label = (f"Intra-layer interaction - {layer_names.get(str(u[1]), u[1])}"
                               if layer_names is not None else f"Intra-layer interaction - Layer {u[1]}")
                color = "darkgray"
            else:
                layers_sorted = sorted([u[1], v[1]], key=lambda x: int(x))
                group_key = f"inter_{layers_sorted[0]}_{layers_sorted[1]}"
                group_label = (
                    f"Inter-layer interaction - "
                    f"{layer_names.get(str(layers_sorted[0]), layers_sorted[0])} "
                    f"and {layer_names.get(str(layers_sorted[1]), layers_sorted[1])}"
                    if layer_names is not None
                    else f"Inter-layer interaction - Layer {layers_sorted[0]} and Layer {layers_sorted[1]}"
                )
                color = self.inter_layer_colors.get((layers_sorted[0], layers_sorted[1]),
                                                    "rgba(100,100,100,0.6)")
            if group_key not in edge_groups:
                edge_groups[group_key] = {"x": [], "y": [], "hover": []}
                edge_group_labels[group_key] = group_label
                edge_group_colors[group_key] = color

            x0, y0 = self.pos[u]
            x1, y1 = self.pos[v]
            edge_groups[group_key]["x"] += [x0, x1, None]
            edge_groups[group_key]["y"] += [y0, y1, None]
            edge_groups[group_key]["hover"] += [
                (f"{self.G.nodes[u]['label']} (Layer "
                 f"{layer_names.get(str(self.G.nodes[u]['layer']), self.G.nodes[u]['layer'])}"
                 f")" if layer_names else f"{self.G.nodes[u]['label']} (Layer {self.G.nodes[u]['layer']})"),
                (f"{self.G.nodes[v]['label']} (Layer "
                 f"{layer_names.get(str(self.G.nodes[v]['layer']), self.G.nodes[v]['layer'])}"
                 f")" if layer_names else f"{self.G.nodes[v]['label']} (Layer {self.G.nodes[v]['layer']})"),
                None
            ]

        return edge_groups, edge_group_labels, edge_group_colors

    def create_edge_traces(self, edge_groups, edge_group_labels, edge_group_colors):
        """
        Creates Plotly traces for edges based on the grouped interactions.
        IMPORTANT: On donne un legendgroup différent à chaque type d'arêtes (group_key)
        pour que le clic sur la légende n'affecte QUE ce groupe.
        """
        edge_traces = []
        for group_key, data_dict in edge_groups.items():
            trace = go.Scatter(
                x=data_dict["x"],
                y=data_dict["y"],
                mode="lines",
                line=dict(width=2, color=edge_group_colors[group_key]),
                hoverinfo="text",
                text=data_dict["hover"],
                name=edge_group_labels[group_key],
                legendgroup=group_key,  # <<--- CHANGEMENT ICI
                legendrank=1
            )
            edge_traces.append(trace)
        return edge_traces

    def create_node_trace(self, base_size=10, scale_factor=20, seeds=None, layer_names=None):
        """
        Creates a Plotly node trace with sizes scaled by node scores.
        Les labels des nœuds seront ajoutés ultérieurement via des annotations.
        """
        node_x, node_y, node_hover, node_sizes, node_symbols = [], [], [], [], []
        for n in self.G.nodes():
            x, y = self.pos[n]
            node_x.append(x)
            node_y.append(y)
            label = self.G.nodes[n]['label']
            layer = self.G.nodes[n]['layer']
            score = self.G.nodes[n].get('score', 0)
            size = base_size + scale_factor * score
            node_sizes.append(size)

            # Construction du hover pour chaque nœud
            neighbors = [
                (f"{self.G.nodes[neighbor]['label']} (Layer "
                 f"{layer_names.get(str(self.G.nodes[neighbor]['layer']), self.G.nodes[neighbor]['layer'])})"
                 if layer_names else f"{self.G.nodes[neighbor]['label']} (Layer {self.G.nodes[neighbor]['layer']})")
                for neighbor in self.G.neighbors(n)
            ]
            neighbors_text = "<br>".join([f"• {nbr}" for nbr in neighbors]) if neighbors else "Aucun"
            node_hover.append(
                f"<b>{label}</b><br>Layer : {layer}<br>Score : {score:.2f}"
                f"<br><br>Neighbors :<br>{neighbors_text}"
            )

            # Symbol différent si c'est un seed
            if seeds and any((seed == n) or (isinstance(seed, str) and seed == label) for seed in seeds):
                node_symbols.append("square")
            else:
                node_symbols.append("circle")

        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers",
            hoverinfo="text",
            hovertext=node_hover,
            marker=dict(
                size=node_sizes,
                color="lightblue",
                line=dict(width=2, color="darkblue"),
                symbol=node_symbols
            ),
            name="Nœuds",
            showlegend=False
        )
        return node_trace

    def assemble_figure(self, edge_traces, node_trace, background_shapes, layer_annotations,
                        output_file, seeds=None, params=None, layer_names=None):
        """
        Assemble the final figure with edges, nodes, shapes and annotations.
        """
        fig = go.Figure(data=edge_traces + [node_trace])
        
        # Si on souhaite faire apparaître "Seeds" dans la légende :
        if seeds:
            dummy_seed_trace = go.Scatter(
                x=[None],
                y=[None],
                mode="markers",
                marker=dict(
                    size=12,
                    symbol="square",
                    color="lightblue",
                    line=dict(width=2, color="darkblue")
                ),
                legendgroup="seeds",  # Pour ne pas impacter toutes les arêtes
                legendrank=1,
                showlegend=True,
                name="Seeds"
            )
            fig.add_trace(dummy_seed_trace)

        if params is not None and len(params) > 0:
            separator_trace = go.Scatter(
                x=[None],
                y=[None],
                mode="markers",
                marker=dict(size=0, color="white", opacity=0.0),
                showlegend=True,
                legendgroup="params",
                legendrank=2,
                name="<b>─── Parameters ───</b>"
            )
            fig.add_trace(separator_trace)

            for key, value in params.items():
                if key.lower() == "seeds" and isinstance(value, (list, tuple)):
                    for i, seed in enumerate(value):
                        if i == 0:
                            param_str = f"• {key} : {seed}"
                        else:
                            param_str = f"   {seed}"
                        param_trace = go.Scatter(
                            x=[None],
                            y=[None],
                            mode="markers",
                            marker=dict(size=0, color="white", opacity=0.0),
                            showlegend=True,
                            legendgroup="params",
                            legendrank=2,
                            name=param_str
                        )
                        fig.add_trace(param_trace)
                else:
                    param_str = f"• {key} : {value}"
                    param_trace = go.Scatter(
                        x=[None],
                        y=[None],
                        mode="markers",
                        marker=dict(size=0, color="white", opacity=0.0),
                        showlegend=True,
                        legendgroup="params",
                        legendrank=2,
                        name=param_str
                    )
                    fig.add_trace(param_trace)

# TODO : modify to count the missing seeds for multi patient, works only on single patient for now:
        """ if seeds:
            missing_seeds = []
            for seed in seeds:
                found = False
                for n in self.G.nodes():
                    label = self.G.nodes[n].get('label', '')
                    if seed == n or (isinstance(seed, str) and seed == label):
                        found = True
                        break
                if not found:
                    missing_seeds.append(seed)
            if missing_seeds:
                missing_header_trace = go.Scatter(
                    x=[None],
                    y=[None],
                    mode="markers",
                    marker=dict(size=0, color="white", opacity=0.0),
                    showlegend=True,
                    legendgroup="params",
                    legendrank=2,
                    name="<b>Missing seeds :</b>"
                )
                fig.add_trace(missing_header_trace)
                for missing in missing_seeds:
                    missing_seed_trace = go.Scatter(
                        x=[None],
                        y=[None],
                        mode="markers",
                        marker=dict(size=0, color="white", opacity=0.0),
                        showlegend=True,
                        legendgroup="params",
                        legendrank=2,
                        name=f"• {missing}"
                    )
                    fig.add_trace(missing_seed_trace) """

        # Check for missing layers if 'layer_names' is provided
        if layer_names is not None:
            existing_layers_str = [str(l) for l in self.layers]
            missing_layers = [ly for ly in layer_names.keys()
                              if ly not in existing_layers_str]
            if missing_layers:
                missing_layers_header = go.Scatter(
                    x=[None],
                    y=[None],
                    mode="markers",
                    marker=dict(size=0, color="white", opacity=0.0),
                    showlegend=True,
                    legendgroup="params",
                    legendrank=2,
                    name="<b>Missing layers :</b>"
                )
                fig.add_trace(missing_layers_header)
                for ml in missing_layers:
                    missing_layer_trace = go.Scatter(
                        x=[None],
                        y=[None],
                        mode="markers",
                        marker=dict(size=0, color="white", opacity=0.0),
                        showlegend=True,
                        legendgroup="params",
                        legendrank=2,
                        name=f"• {ml}"
                    )
                    fig.add_trace(missing_layer_trace)

        # Layout principal
        fig.update_layout(
            shapes=background_shapes,
            annotations=layer_annotations,
            title="<b>Interactive Multiplex Graph</b>",
            title_x=0.5,
            hovermode="closest",
            autosize=True,
            margin=dict(b=50, t=60, l=50, r=50),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            plot_bgcolor="white",
            legend=dict(
                title="Types of interaction",
                bordercolor="Black",
                borderwidth=1,
                orientation="v",
                yanchor="top",
                y=1.0,
                xanchor="left",
                x=1.02
            )
        )

        # Ajouter l'annotation (label) de chaque nœud
        for n in self.G.nodes():
            x, y = self.pos[n]
            label = self.G.nodes[n]['label']
            node_annotation = dict(
                x=x,
                y=y,
                xref="x",
                yref="y",
                text=label,
                showarrow=False,
                font=dict(color="black", size=12),
                bgcolor="rgba(255,255,255,0.8)",
                bordercolor="black",
                borderwidth=1,
                yshift=10 
            )
            fig.add_annotation(node_annotation)

        # Sauvegarde aux formats html et png
        fig.write_html(output_file, include_plotlyjs="cdn")
        fig.write_image(output_file.replace('.html', '.png'))
        print(f"Interactive graph successfully generated! Open '{output_file}' in a browser.")
        return fig

    def create_interactive_graph(self, output_file, seeds=None, params=None, layer_names=None):
        """
        Constructs and saves the interactive graph by calling all the necessary methods.
        """
        background_shapes, layer_annotations, _ = self.generate_background_shapes_and_annotations(
            layer_names=layer_names
        )
        edge_groups, edge_group_labels, edge_group_colors = self.group_edges_by_interaction(
            layer_names=layer_names
        )
        node_trace = self.create_node_trace(
            seeds=seeds,
            layer_names=layer_names
        )
        edge_traces = self.create_edge_traces(
            edge_groups,
            edge_group_labels,
            edge_group_colors
        )
        return self.assemble_figure(
            edge_traces,
            node_trace,
            background_shapes,
            layer_annotations,
            output_file,
            seeds=seeds,
            params=params,
            layer_names=layer_names
        )
