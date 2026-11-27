import random


def add_new_nodes_with_strategy(
    g,
    num_new_nodes,
    m,
    strategy,
    ws_beta,
):
    strategy = strategy.upper()

    if strategy == "BA":
        deg_list = []
        for v in range(g.vcount()):
            d = g.degree(v)
            if d > 0:
                deg_list.extend([v] * d)

    for _ in range(num_new_nodes):
        new_idx = g.vcount()
        g.add_vertices(1)

        # intialise LT attributes for the new node
        g.vs[new_idx]["name"] = new_idx
        g.vs[new_idx]["infected"] = 1
        g.vs[new_idx]["stepinfected"] = -1
        g.vs[new_idx]["infected_sym"] = 0
        g.vs[new_idx]["stepinfected_sym"] = 0

        possible_targets = list(range(new_idx))
        targets = set()

        if strategy == "ER":
            # losowe m węzłów z całej sieci
            if len(possible_targets) <= m:
                targets = set(possible_targets)
            else:
                targets = set(random.sample(possible_targets, m))

        elif strategy == "BA":
            # preferencyjny wybór po degree (deg_list na pewno nie jest puste)
            while len(targets) < m:
                cand = random.choice(deg_list)
                if cand not in targets:
                    targets.add(cand)

        elif strategy == "WS":
            # Watts–Strogatz-like: lokalne + rewiring z prawdop. ws_beta
            center = random.choice(possible_targets)
            neigh = g.neighbors(center)

            local_candidates = list(neigh)
            if center not in local_candidates:
                local_candidates.append(center)

            if len(local_candidates) < m:
                remaining = [v for v in possible_targets if v not in local_candidates]
                if remaining:
                    extra = random.sample(
                        remaining,
                        min(m - len(local_candidates), len(remaining))
                    )
                    local_candidates.extend(extra)

            if len(local_candidates) <= m:
                chosen_local = local_candidates
            else:
                chosen_local = random.sample(local_candidates, m)

            for v in chosen_local:
                if random.random() < ws_beta:
                    new_v = random.choice(possible_targets)
                    targets.add(new_v)
                else:
                    targets.add(v)

        else:
            raise ValueError("strategy musi być jedną z: 'ER', 'BA', 'WS'.")

        g.add_edges([(new_idx, t) for t in targets])

        if strategy == "BA":
            # aktualizacja deg_list – cele + nowy węzeł
            for t in targets:
                deg_list.append(t)
            deg_list.extend([new_idx] * len(targets))