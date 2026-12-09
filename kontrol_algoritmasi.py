import networkx as nx

def Kontrol_Dijkstra(cizge,baslangic):
    n=len(cizge)
    yonlu_cizge=nx.DiGraph()
    yonlu_cizge.add_nodes_from(range(n))
    for dugum in range(n):
        for komsu,agirlik in cizge[dugum]:
            yonlu_cizge.add_edge(dugum,komsu,weight=agirlik)
    sonuc=nx.single_source_dijkstra_path_length(yonlu_cizge,baslangic)#sanırım böyel çağrılıyor
    mesafe=[sonuc.get(i,float("inf")) for i in range(n)]

    return mesafe
