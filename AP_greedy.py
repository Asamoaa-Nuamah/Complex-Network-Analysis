from igraph import * # import igraph library for graph operations
import random
import math

def add_bots_AP_greedy(
    g,
    num_new_bots,
    m,
    threshold,
    trials_global=50,
):
    # --- lokalny helper: 2 kroki LT na *_sym, a potem czyszczenie *_sym ---
    def simulate_two_steps_inplace_local(g_local, threshold_local):
        n_local = g_local.vcount()

        # 1) kopiujemy stan z infected/stepinfected do *_sym
        for v in range(n_local):
            if "infected" not in g_local.vs.attributes():
                g_local.vs[v]["infected"] = 0
            if "stepinfected" not in g_local.vs.attributes():
                g_local.vs[v]["stepinfected"] = 0

            g_local.vs[v]["infected_sym"] = g_local.vs[v]["infected"]
            g_local.vs[v]["stepinfected_sym"] = g_local.vs[v]["stepinfected"]

        # 2) dwa kroki LT na *_sym
        for step in (1, 2, 3, 4):
            new_infected = []

            for i in range(n_local):
                if g_local.vs[i]["infected_sym"] == 0:
                    neighbors = g_local.neighbors(i)
                    if not neighbors:
                        continue

                    inf_nei = [
                        nb for nb in neighbors
                        if g_local.vs[nb]["infected_sym"] == 1 and
                           g_local.vs[nb]["stepinfected_sym"] < step
                    ]

                    if inf_nei:
                        inf_percent = len(inf_nei) / len(neighbors)
                        if inf_percent >= threshold_local:
                            new_infected.append(i)

            for v in new_infected:
                g_local.vs[v]["infected_sym"] = 1
                g_local.vs[v]["stepinfected_sym"] = step

        # 3) liczba zainfekowanych w *_sym
        infected_total = sum(1 for v in g_local.vs if v["infected_sym"] == 1)

        # 4) czyszczenie *_sym
        for v in range(n_local):
            g_local.vs[v]["infected_sym"] = 0
            g_local.vs[v]["stepinfected_sym"] = 0

        return infected_total

    # --- baseline: ile infekcji po 2 krokach BEZ paczki botów ---
    g_baseline = g.copy()
    base_infected = simulate_two_steps_inplace_local(g_baseline, threshold)

    old_n = g.vcount()              # liczba węzłów bez botów
    B = num_new_bots               # liczba botów
    R_total = B * m                # całkowity budżet krawędzi botów

    # --- KROK 1: liczymy needed(v) i budujemy zbiór kandydatów C ---
    needed = [0] * old_n
    candidates = []  # C

    for v in range(old_n):
        if g.vs[v]["infected"] == 1:
            continue  # seedy / już zainfekowane nas tu nie interesują

        deg_v = g.degree(v)
        if deg_v == 0:
            continue

        # liczba zainfekowanych sąsiadów (z seedów / wcześniej zakażonych)
        neigh = g.neighbors(v)
        a_v = sum(1 for nb in neigh if g.vs[nb]["infected"] == 1)

        required = max(0, math.ceil(threshold * deg_v) - a_v)

        # interesują nas węzły, które są w "zasięgu" paczki botów
        if 1 <= required <= B:
            needed[v] = required
            candidates.append(v)

    best_score = -1
    best_targets_for_all_bots = None   # lista: [ [t1..], [t1..], ... ] dla kolejnych botów

    # --- pętla po konfiguracjach paczki botów ---
    for _trial in range(trials_global):
        g_trial = g.copy()

        # dodajemy wszystkie boty (na razie bez krawędzi)
        bot_indices = []
        for b in range(B):
            idx = g_trial.vcount()
            g_trial.add_vertices(1)
            g_trial.vs[idx]["name"] = idx
            g_trial.vs[idx]["infected"] = 1
            g_trial.vs[idx]["stepinfected"] = 0
            bot_indices.append(idx)

        # --- jeśli nie ma kandydatów, fallback: czysty random jak wcześniej ---
        if not candidates:
            targets_for_all = []
            edges_to_add = []

            for b, bot_idx in enumerate(bot_indices):
                if old_n <= m:
                    targets = list(range(old_n))
                else:
                    targets = random.sample(range(old_n), m)

                targets_for_all.append(targets)
                for t in targets:
                    edges_to_add.append((bot_idx, t))

            g_trial.add_edges(edges_to_add)

        else:
            # --- KROK 2: wybieramy zbiór S ⊆ C, tak aby suma needed(v) ≤ B*m ---
            cand_shuffled = candidates[:]
            random.shuffle(cand_shuffled)

            S = []
            R_left = R_total

            for v in cand_shuffled:
                r_v = needed[v]
                if r_v <= R_left:
                    S.append(v)
                    R_left -= r_v
                if R_left <= 0:
                    break

            # --- KROK 3: rozdzielamy krawędzie botów do węzłów z S ---
            targets_for_all = [[] for _ in range(B)]
            edges_to_add = []

            # pojemność każdego bota (ile krawędzi może jeszcze dostać)
            bot_cap = [m] * B
            # dla kontroli multikrawędzi: (bot, v) nie powtarza się
            assigned_pairs = set()

            # przetasuj S, żeby było losowo
            S_shuffled = S[:]
            random.shuffle(S_shuffled)

            for v in S_shuffled:
                required = needed[v]
                if required <= 0:
                    continue

                # dostępni boty, którzy mają jeszcze pojemność i nie są jeszcze podłączeni do v
                available_bots = [
                    b for b in range(B)
                    if bot_cap[b] > 0 and (b, v) not in assigned_pairs
                ]

                if not available_bots:
                    continue

                # jeśli botów jest mniej niż required, bierzemy maksymalnie, ile się da
                num_to_assign = min(required, len(available_bots))
                # losowo wybieramy num_to_assign botów
                chosen_bots = random.sample(available_bots, num_to_assign)

                for b in chosen_bots:
                    bot_idx = bot_indices[b]
                    targets_for_all[b].append(v)
                    edges_to_add.append((bot_idx, v))
                    bot_cap[b] -= 1
                    assigned_pairs.add((b, v))

            # jeśli coś jeszcze zostało w budżecie botów (bot_cap > 0),
            # można ewentualnie dorzucić losowe krawędzie do innych węzłów,
            # ale na razie zostawiamy jak jest (czysty efekt "needed").

            if edges_to_add:
                g_trial.add_edges(edges_to_add)

        # --- liczymy score paczki ---
        infected_after = simulate_two_steps_inplace_local(g_trial, threshold)
        score = infected_after - base_infected

        if score > best_score:
            best_score = score
            best_targets_for_all_bots = []
            # odtwarzamy konfigurację z g_trial:
            # tu łatwiej po prostu skopiować targets_for_all z danego trialu
            # więc upewnij się, że zmienna targets_for_all jest ustawiona w obu gałęziach
            # (random fallback i candidates != []). Powyżej już tak jest.
            for lst in targets_for_all:
                best_targets_for_all_bots.append(list(lst))

    # --- dodajemy paczkę botów NA SERIO do oryginalnego grafu g ---
    start_idx = g.vcount()
    for b in range(num_new_bots):
        idx = g.vcount()
        g.add_vertices(1)
        g.vs[idx]["name"] = idx
        g.vs[idx]["infected"] = 1
        g.vs[idx]["stepinfected"] = 0

    # boty mają indeksy start_idx .. start_idx + num_new_bots - 1
    edges_real = []
    for b in range(num_new_bots):
        bot_idx_real = start_idx + b
        targets = best_targets_for_all_bots[b]
        for t in targets:
            edges_real.append((bot_idx_real, t))

    if edges_real:
        g.add_edges(edges_real)