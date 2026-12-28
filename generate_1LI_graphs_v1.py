import networkx as nx
import os
import ast
import time
from datetime import timedelta

from graph_helpers_v1 import *

def can_add_graph_to_file(nx_graph: nx.MultiGraph, graph_dict, key):
    if key not in graph_dict:
        return True

    for graph in graph_dict[key]:
        if nx.is_isomorphic(graph, nx_graph):
            return False

    return True

def get_graph_dict_key(nx_graph: nx.MultiGraph):
    
    node_count = get_node_count_str(nx_graph)
    deg_str =  get_sorted_degree_str(nx_graph)
    duplicate_edge_counts = get_sorted_duplicate_edge_count_str(nx_graph)
    eig_val_str = get_sorted_eigenvalue_str(nx_graph)

    return f"{node_count}{deg_str}{duplicate_edge_counts}{eig_val_str}"

def add_graphs_to_cache(graphs, dict, cache):
    for g in graphs:
        index = get_graph_dict_key(g)

        if can_add_graph_to_file(g, dict, index):
            cache.append(g)
            dict.setdefault(index, []).append(g)

def write_graphs(graphs: List[nx.MultiGraph], filepath: str):
    print(f"Writing generated graphs to {filepath}\n")
    with open(filepath, "w") as file:
        for g in graphs:
            nodes = g.nodes()
            edges = g.edges(data=False)
            output_str = f"{nodes}, {edges}\n"
            file.write(output_str)
    file.close()

def read_in_graphs(filepath):
    print(f"Reading in graphs from file: {filepath}")
    nx_graphs = []

    with open(filepath) as file:
        while line := file.readline():
            graph_data = ast.literal_eval(f"[{line.rstrip()}]")
            nodes, lines = graph_data
            G = nx.MultiGraph()
            G.add_nodes_from(nodes)
            G.add_edges_from(lines)
            nx_graphs.append(G)
    
    return nx_graphs

def main():

    ### user input section

    l = int(input("Generate all 1LI graphs with l value: "))

    start_time = time.time()
    l_filepath = f"graph_cache/{l}.txt"
    
    if os.path.exists(l_filepath):
        overwrite = input(f"File: {l_filepath} already exists. Would you like to overwrite? y/n ")

        while overwrite != "y" and overwrite != "n":
            overwrite = input(f"Invalid input. Would you like to overwrite {{l_filepath}}? y/n ")

        # end program if user specifies no overwrite
        if overwrite == "n":
            return

    print(f"Constructing new file for l = {l}\n")

    ### load in data

    l_1_filepath = f"graph_cache/{l-1}.txt"
    l_1_graphs = read_in_graphs(l_1_filepath)
    
    l_2_filepath = f"graph_cache/{l-2}.txt"
    l_2_graphs = read_in_graphs(l_2_filepath)
    
    l_graphs = []
    graph_dict = {}

    print(f"======================== Generating graphs from {len(l_2_graphs)} l_2 graphs ========================")
    l_2_counter = 1
    for graph in l_2_graphs:

        print(f"Processing l_2 Graph #{l_2_counter}\n")

        bubble_addition_graphs = generate_bubble_addition_graphs(graph)  
        add_graphs_to_cache(bubble_addition_graphs, graph_dict, l_graphs)

        l_2_counter += 1

    print(f"======================== Generating graphs from {len(l_1_graphs)} l_1 graphs ========================")
    l_1_counter = 1
    for graph in l_1_graphs:

        print(f"Processing l_1 Graph #{l_1_counter}\n\n")

        new_edge_graphs = generate_new_edge_graphs(graph)
        add_graphs_to_cache(new_edge_graphs, graph_dict, l_graphs)
        
        new_vertex_graphs = generate_new_vertex_graphs(graph)
        add_graphs_to_cache(new_vertex_graphs, graph_dict, l_graphs)

        l_1_counter += 1
    
    write_graphs(l_graphs, l_filepath)

    end_time = time.time()
    process_time = end_time - start_time
    elapsed_time = timedelta(seconds=process_time)

    print(f"Graph generation complete. The output file is located at {l_filepath}")
    print(f"     Graphs created: {len(l_graphs)}")
    print(f"     Process time: {elapsed_time}")

if __name__ == "__main__":
    main()
