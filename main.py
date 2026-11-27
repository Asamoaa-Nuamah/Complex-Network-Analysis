from igraph import Graph
import os
import csv

from config import (
    out_fname, myFields, seed_fractions, thresholds,
    seed_strategy, p_node, p_edges, add_strategy,
    ws_beta, rep, folder_path, networks
)
from add_nodes import add_new_nodes_with_strategy
from ranking import ranking
from AP_greedy import add_bots_AP_greedy
from diffusion import diffusion

def main():
    # open output file and write header
    with open(out_fname, 'w', newline='') as outFile:
        writer = csv.DictWriter(outFile, fieldnames=myFields)  # uses python's CSV module to create each row as a dictionary
        writer.writeheader()  # creates the header row in the CSV file

    for net in networks:  # networks numbered 1..2
        #net = i  # network ID
        filename = f"{net}.txt"  # network file name
        file_path = os.path.join(folder_path, filename)  # full path to network file
        print("Processing:", file_path)  # shows which file is being processed

        if not os.path.exists(file_path):  # check if file exists
            print("  File not found, skipping:", file_path)  # if file does not exist, skip to next
            continue

        g = Graph.Read_Edgelist(file_path, directed=False)  # read graph from edge list file
        start_nodes = g.vcount()  # number of nodes
        start_edges = g.ecount()  # number of edges
        avg_degree = round((sum(g.degree()) / start_nodes if start_nodes > 0 else 0))
        deg = g.degree()
        print("min degree:", min(deg), " max degree:", max(deg), " avg degree:", avg_degree)

        for v in range(0, start_nodes):  # iterate all nodes
            g.vs[v]["name"] = v  # set node name
            g.vs[v]["stepinfected"] = 0  # step when node got infected
            g.vs[v]["infected"] = 0  # infection status (0=not infected, 1=infected)
            g.vs[v]["infected_sym"] = 0
            g.vs[v]["stepinfected_sym"] = 0

        # loop over parameter combinations; create one CSV per combination

        count = 1

        while count <= rep:

            print(count)

            for ss in seed_strategy:

                ranking_list = ranking(g, ss, start_nodes)
                print( 'seed startegy: ', ss)

                for pn in p_node:  # node presence probability

                    new_nodes = round(pn * start_nodes)
                    # new_nodes = round(((pn*100)/(100 - (pn*100)))*start_nodes)
                    print('new nodes: ', new_nodes)

                    for pe in p_edges:

                        new_edges = round(start_edges * pe)
                        print('new edges: ', new_edges)
                        for sf in seed_fractions:  # seed fraction

                            num = round(sf * start_nodes)  # number of seed nodes to start with based on seed fraction
                            spreaders = ranking_list[:num]  # select top-degree nodes as seeds
                            print("Seeds:", num)  # print selected seed nodes

                            if spreaders:
                                seed_deg = g.degree(spreaders)
                                avg_seed_deg = round(sum(seed_deg) / len(seed_deg))
                            else:
                                avg_seed_deg = 0.0

                            print("Seeds avg degree:", avg_seed_deg)

                            for tr in thresholds:  # threshold

                                print('threshold: ', tr)

                                for ads in add_strategy:

                                    if ads == 'WS':
                                        beta = ws_beta
                                    else:
                                        beta = [None]
                                    print(ads)

                                    for wsb in beta:

                                        if ads == 'WS':
                                            wb = wsb
                                        else:
                                            wb = 0.0
                                        print(wb)

                                        for s in spreaders:  # mark seed nodes as infected
                                            g.vs[s]["stepinfected"] = 0  # step 0 for seeds
                                            g.vs[s]["infected"] = 1  # mark as infected

                                        if ads == 'AP':

                                            add_bots_AP_greedy(g, new_nodes, new_edges, tr)

                                        else:

                                            add_new_nodes_with_strategy(g, new_nodes, new_edges, ads, wb)

                                        step, infected, nodes = diffusion(g, tr, num)

                                        idn = f"{net}{int(pe * 100)}{int(pn * 100)}{int(wb * 100)}{int(sf * 100)}{int(tr * 100)}{count}"  # unique experiment ID
                                        result = {  # prepare result row as a dictionary
                                            'ID': idn,
                                            'Sym': count,
                                            'graph': filename,
                                            'add_strategy': ads,
                                            'WS_Beta': wb,
                                            'seed_strategy': ss,
                                            'seed_pr': sf,
                                            'nodes_pr': pn,
                                            'edges_pr': pe,
                                            'threshold': tr,
                                            'steps': step,
                                            'inf': infected,
                                            'pr_inf': round(((infected / start_nodes) * 100),
                                                            2) if start_nodes > 0 else 0
                                            # infection coverage percentage
                                        }

                                        # append result row into the CSV for this parameter combo
                                        with open(out_fname, 'a',
                                                  newline='') as outFile:  # open output file in append mode
                                            writer = csv.DictWriter(outFile,
                                                                    fieldnames=myFields)  # uses python's CSV module to create each row as a dictionary
                                            writer.writerow(result)  # write the result row

                                        for v in range(0, nodes):  # iterate all nodes
                                            g.vs[v]["stepinfected"] = 0  # step when node got infected
                                            g.vs[v]["infected"] = 0  # infection status (0=not infected, 1=infected)

                                        g.delete_vertices(range(start_nodes, nodes))

                                        print(
                                            f"  Finished {filename}: infected={infected}/{nodes}, output->{out_fname}")  # print summary of results
            count += 1

if __name__ == "__main__":
    main()

from visual_charts import generate_all_charts

print("Generating charts...")
generate_all_charts("LT_EXP.csv")
print("Charts saved in /charts/")

