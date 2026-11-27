import random

def ranking(g, n, p):
    if n == 'R':  # random
        bl = random.sample(range(p), p)
    elif n == 'D':  # degree
        bl = sorted(range(p), key=lambda i: g.degree(i, mode='ALL'), reverse=True)
    elif n == 'PG':  # pagerank
        bl = sorted(range(p), key=lambda i: g.pagerank()[i], reverse=True)
    elif n == 'EV':  # eigenvector
        bl = sorted(range(p), key=lambda i: g.eigenvector_centrality()[i], reverse=True)
    else:  # k-core
        bl = sorted(range(p), key=lambda i: g.coreness()[i], reverse=True)
    '''
    else:
        par = {'net': net, 'ran': n}

        q2 = "Select rjs from Variables.ranking_data where net = %(net)s and ran = %(ran)s" % par
        cur.execute(q2)
        result = cur.fetchone()

        bl = json.loads(result[0])'''

    return bl