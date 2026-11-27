
def diffusion(g, tr, num):

    isInfecting = True # flag to track if infection is still spreading
    step = 0 # current simulation step
    infected = 0 + num # total infected count starts with seeds
    nodes = g.vcount()
    edges = g.ecount()

    while isInfecting: # while infection is still spreading
        step += 1 # increment step
        new_infections = 0 # count of new infections for this step

        for v in range(0, nodes): # iterate all nodes
            if g.vs[v]["infected"] == 0: # if node is not infected and is present
                neighbors_list = g.neighbors(v, mode="all") # get all neighbors

                inf_nei = [] # list to hold infected neighbors

                for n in neighbors_list: # iterate neighbors
                    if g.vs[n]["infected"] == 1 and g.vs[n]["stepinfected"] < step:  # if neighbor is infected and was infected in a previous step
                        inf_nei.append(n) # add to infected neighbors list
                if len(inf_nei) != 0: # if there are infected neighbors

                     # calculate the percentage of infected neighbors
                    inf_percent = len(inf_nei) / len(neighbors_list)
                    if inf_percent >= tr: # if infected neighbor percentage meets threshold or exceeds it
                        # infect this node
                        g.vs[v]["infected"] = 1
                        g.vs[v]["stepinfected"] = step # mark infection step
                        new_infections += 1 # increment new infections count

        infected += new_infections # update total infected count
        print(f"  Step {step}: new_infections={new_infections}, total_infected={infected}") # print step summary

        if new_infections == 0 or infected == nodes: # if no new infections or all nodes infected
             # stop the simulation
            isInfecting = False

    return step, infected, nodes
