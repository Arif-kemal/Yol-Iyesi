import networkx as nx

def Kontrol_Dijkstra(cizge,baslangic):
    n=len(cizge)
    graph=nx.DiGraph()#burda yönlü graph veriyoruz çünkü hazır graphı anlamıyor
    graph.add_nodes_from(range(n))#düğümleri ekliyor

    for dugum in range(n):
        for komsu,agirlik in cizge[dugum]:
            graph.add_edge(dugum,komsu,weight=agirlik)

    sonuc=nx.single_source_dijkstra_path_length(graph,baslangic)

    mesafe=[sonuc.get(i,float("inf")) for i in range(n)]

    return mesafe