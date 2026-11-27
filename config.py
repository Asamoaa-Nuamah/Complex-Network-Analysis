
out_fname = f"LT_EXP.csv" # output file name
myFields = ['ID', 'Sym', 'graph', 'add_strategy', 'WS_Beta', 'seed_strategy', 'seed_pr', 'nodes_pr', 'edges_pr', 'threshold', 'steps', 'inf', 'pr_inf']  # CSV header fields

# parameters: two lists . 2x2 => 4 combinations
#seed_fractions = [0, 0.01, 0.05, 0.1, 0.15, 0.2, 0.25]       # first parameter ( seed fraction)
seed_fractions = [0, 0.01, 0.02]
#thresholds = [0.1, 0.25, 0.5, 0.75, 0.9]                     # second parameter (threshold)
thresholds = [0.5]
#seed_strategy = ['R', 'D', 'EV', 'KC', 'PG']                 # seeding strategies
seed_strategy = ['EV']
#p_node = [0, 0.01, 0.05, 0.1, 0.15, 0.2, 0.25]      # by what percentage are we expanding the network
p_node = [0, 0.01, 0.02]
#p_edges = [0.01, 0.01, 0.05, 0.1, 0.15, 0.2, 0.25]          # what percentage of the network do we connect to
p_edges = [0.1]
#add_strategy = ['WS', 'ER', 'BA', 'AP']                            # strategies for adding new nodes
add_strategy = ['AP']
#ws_beta = [0.1, 0.25, 0.5, 0.75, 0.9]                        # beta foe ws simulations
ws_beta = [0.5]
rep = 1                                                   # repetitions

# folder with network edge lists
folder_path = "./sieci/"
networks = range(1, 2)