import networkx as nx
import numpy as np
import copy
from typing import List, Tuple

print(np.__version__)

def normalize_zero(x: float, eps: float = 1e-12) -> float:
    return 0.0 if abs(x) < eps else x

def get_rounded_eigenvalue_str(eigvals, precision=5):
    rounded_strings = []
    for v in sorted(eigvals):
        real = normalize_zero(round(v.real, precision))
        imag = normalize_zero(round(v.imag, precision))

        if abs(imag) < 10**-precision:
            # Real value
            rounded_strings.append(f"{real:.{precision}f}")
        else:
            # Complex value
            rounded_strings.append(f"({real:.{precision}f} + {imag:.{precision}f}j)")
    return ", ".join(rounded_strings)

def get_sorted_duplicate_edge_count_str(nx_graph: nx.MultiGraph):
     # get the sorted order of repeated lines in the graph
    edge_dict = {}
    for edge in nx_graph.edges(data=False):
        edge_dict[edge] = edge_dict.get(edge, 0) + 1
    
    duplicate_edge_counts = list(edge_dict.values())
    duplicate_edge_counts.sort()

    return ", ".join([str(x) for x in duplicate_edge_counts])

def get_sorted_degree_str(nx_graph: nx.MultiGraph):
    sorted_degs = [i[1] for i in list(nx_graph.degree)]
    sorted_degs.sort()
    return ''.join(str(x) for x in sorted_degs)

def get_node_count_str(nx_graph: nx.MultiGraph):
    return nx_graph.number_of_nodes()

def get_sorted_eigenvalue_str(nx_graph: nx.MultiGraph):
    eig_val_arr = np.linalg.eigvals(nx.to_numpy_array(nx_graph))
    eig_val_arr.sort()
    return get_rounded_eigenvalue_str(eig_val_arr)

def generate_bubble_addition_graphs(nx_graph: nx.MultiGraph):
    nodes = list(nx_graph.nodes())
    new_node = len(nodes) + 1

    bubble_addition_graphs = []

    for node in nodes:
        G = copy.deepcopy(nx_graph)
        G.add_node(new_node)
        G.add_edges_from([(node, new_node), (node, new_node)])
        bubble_addition_graphs.append(G)

    return bubble_addition_graphs

def generate_new_edge_graphs(nx_graph: nx.MultiGraph):
    nodes = list(nx_graph.nodes())
    n = len(nodes)

    new_edge_graphs = []

    for i in range(1, n+1):
        for j in range(1, n+1):
            if i < j:
                G = copy.deepcopy(nx_graph)
                G.add_edges_from([(i,j)])
                new_edge_graphs.append(G)
    
    return new_edge_graphs

def generate_new_vertex_graphs(nx_graph: nx.MultiGraph):
    edges = list(nx_graph.edges(data=False))
    n = len(nx_graph.nodes)

    new_vertex_graphs = []
    
    for edge in edges:
        G = copy.deepcopy(nx_graph)
        G.remove_edges_from([edge])
        G.add_node(n+1)
        G.add_edges_from([(n+1, edge[0]), (n+1, edge[1])])
        new_vertex_graphs.append(G)

    return new_vertex_graphs

def is_1LR_graph(G: nx.MultiGraph):
    edges = G.edges()
    
    edge_dict = {}
    for edge in G.edges(data=False):
        edge_dict[edge] = edge_dict.get(edge, 0) + 1

    for edge in edges:
        if edge_dict[edge] == 1:
            G_copy = copy.deepcopy(G)
            G_copy.remove_edge(edge[0], edge[1])
            if not nx.is_connected(G_copy):
                return False
    return True

def get_file_line_count(filepath):
    count = 0
    with open(filepath, 'r') as f:
        for line in f:
            count += 1
    return count

def construct_graph(n, edges):
    return nx.Graph(edges)

def print_graph(G):
    print(G.nodes(), G.edges())