import networkx as nx
import copy
import graph_helpers_v1 as gh
import itertools
import generate_1LI_graphs_v1 as gen
import copy

# (i) Form the union of the elements of S2, S3, ... , Sl, and delete all graphs with more than l edges in it.

# (ii) To each graph in the resulting list with k ≤ l edges add (l − k) edges in all possible ways 
# between existing vertices.

# (iii) In the resulting list delete all graphs which are not 1 LI.

def print_graph(G):
    print("\n")
    print("G", G)
    print("nodes:", G.nodes())
    print("edges:", G.edges())

def test_1LI(G):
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

def add_all_possible_edges(G, l):
    k = l - len(G.edges()) # k is the number of edges we need to add

    if k == 0: 
        return [G]
    
    possible_edges = list(itertools.combinations(G.nodes(), 2)) #2 is to designate two nodes which make up 1 edge

    new_edge_graphs = []
    new_edges_lists = []
    
    if len(possible_edges) == 1:
        new_edges_lists.append(possible_edges * k)

    else:
        new_edges_lists = list(itertools.combinations_with_replacement(possible_edges, k))

    for el in new_edges_lists:

        G_copy = copy.deepcopy(G)

        G_copy.add_edges_from(el)
        new_edge_graphs.append(G_copy)  

    return new_edge_graphs


def main():
    l = int(input("Generate all 1LI graphs from simple connected graphs for l: "))
    
    dir = 'simple_connected'
    # output_file = open('simple_connected/6_output.txt', "w")
    filepaths = [f"{dir}/{i}.txt" for i in range(2, l+1)]
    
    # (1a) Form the union of the elements of S2, S3, . . . , Sl

    # transform graphs into nx graphs, and remove any with > l edges
    scg = set()

    for f in filepaths:
        with open(f) as file:
            for _, line in enumerate(file, 1):
                g = nx.from_graph6_bytes(line.encode("utf-8"))
                G = nx.MultiGraph(g)

                # (1b) delete all graphs with more than l edges in it
                if len(G.edges()) <= l:
                    scg.add(G)

    new_edge_graphs = []

    for G in scg:
        # (2) to each graph, add l-k edges in all possible ways
        all_possible_edge_graphs = add_all_possible_edges(G, l)
        for graph in all_possible_edge_graphs:
            # (3a) delete all graphs which are not 1LI
            
            if test_1LI(graph):
                new_edge_graphs.append(graph)

    graph_dict = {}
    graph_results = []

    for G in new_edge_graphs:
        index = gen.get_graph_dict_key(G)

        if gen.can_add_graph_to_file(G, graph_dict, index):
            graph_results.append(G)
            graph_dict.setdefault(index, []).append(G)

    gen.write_graphs(graph_results, f"{dir}_results/{l}.txt")
    
    return


if __name__ == "__main__":
    main()
