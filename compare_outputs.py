
import ast
import time
import argparse
import networkx as nx

from schmidt_2edge import (
    is_2_edge_connected
)

def read_in_graphs(filepath):
    graphs = set()
    start_time = time.time()

    print(f"\nReading: {filepath}", flush=True)

    with open(filepath, "r", encoding="utf-8") as file:
        for line_num, line in enumerate(file, start=1):
            if not line.strip():
                continue

            graphs.add(line)

            if line_num % 100_000 == 0:
                print(
                    f"\rRead {line_num:,} lines | "
                    f"{len(graphs):,} unique graphs",
                    end="",
                    flush=True,
                )

    print(
        f"\nFinished reading {len(graphs):,} graphs "
        f"in {time.time() - start_time:.2f}s",
        flush=True,
    )

    return graphs


def parse_graph(graph_string):
    nodes, edges = ast.literal_eval(f"[{graph_string.strip()}]")

    G = nx.MultiGraph()
    G.add_nodes_from(nodes)
    G.add_edges_from(edges)

    return G


def parse_args():
    parser = argparse.ArgumentParser(
        description="Compare output from two different graph cache files"
    )

    parser.add_argument("--l", type=int, required=True)
    parser.add_argument("--dir1", type=str, required=True)
    parser.add_argument("--dir2", type=str, required=True)

    return parser.parse_args()


def main():
    args = parse_args()

    filepath1 = f"{args.dir1}/{args.l}.txt"
    filepath2 = f"{args.dir2}/{args.l}.txt"

    start_time = time.time()

    # Read files
    graph_set1 = read_in_graphs(filepath1)
    graph_set2 = read_in_graphs(filepath2)

    print("\n=== Comparing graph sets ===", flush=True)

    # Find exact string differences
    diff_set1 = graph_set1 - graph_set2
    diff_set2 = graph_set2 - graph_set1

    print(f"Set 1 unique differences: {len(diff_set1):,}")
    print(f"Set 2 unique differences: {len(diff_set2):,}")

    if not diff_set1 and not diff_set2:
        print("\n=== Graph files match! ===")
        return

    # Construct each graph only once
    print("\nConstructing NetworkX graphs...", flush=True)

    graphs1 = [(s, parse_graph(s)) for s in diff_set1]
    graphs2 = [(s, parse_graph(s)) for s in diff_set2]

    print("Finished constructing graphs.", flush=True)

    # Compare graphs
    unmatched1 = dict(graphs1)
    unmatched2 = dict(graphs2)

    total = len(graphs1) * len(graphs2)
    comparisons = 0
    matches = 0
    last_print = time.time()

    print(f"\nMaximum comparisons: {total:,}", flush=True)

    for g1_string, G1 in graphs1:

        for g2_string, G2 in list(unmatched2.items()):

            comparisons += 1

            if is_2_edge_connected(G1, G2):
                matches += 1
                unmatched1.pop(g1_string, None)
                unmatched2.pop(g2_string, None)
                break

            if comparisons % 1_000 == 0:
                now = time.time()
                elapsed = now - start_time

                print(
                    f"\rComparisons: {comparisons:,} | "
                    f"Matches: {matches:,} | "
                    f"Remaining: {len(unmatched1):,} / "
                    f"{len(unmatched2):,} | "
                    f"Elapsed: {elapsed:.1f}s",
                    end="",
                    flush=True,
                )

    print("\n\n=== Comparison complete ===", flush=True)

    print(f"Isomorphic matches: {matches:,}")
    print(f"Unmatched in set 1: {len(unmatched1):,}")
    print(f"Unmatched in set 2: {len(unmatched2):,}")
    print(f"Total elapsed: {time.time() - start_time:.2f}s")

    if unmatched1 or unmatched2:
        print("GRAPH SET 1:", list(unmatched1.keys()))
        print("GRAPH SET 2:", list(unmatched2.keys()))

        raise Exception(
            "There exist graphs that are not contained in both sets."
        )

    print("\n=== Graph files match! ===")


if __name__ == "__main__":
    main()
