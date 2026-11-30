"""
pagerank_engine.py
==================
Tashkent International University (TIU)
Chiziqli algebra va differensial tenglamalar fani
PBL 2-Loyiha: Qidiruv tizimlari asosi (Google PageRank).
Mavzu: Xos sonlar va xos vektorlar yordamida veb-saytlar tarmog'ining
       mantiqiy modelini tuzish va ularni reytinglash.

MUHIM MATEMATIK NAZARIYA:
--------------------------
1. Veb-tarmoq grafigi:
   Internetdagi N ta veb-sahifa yo'naltirilgan graf tugunlari (nodes),
   sahifalar orasidagi giperhavolalar (linklar) esa qirralar (edges) deb qaraladi.

2. Bog'lanishlar va Ehtimollik matritsasi (Markov zanjiri):
   Agar j-sahifadan chiquvchi L(j) ta havola bo'lsa, tasodifiy foydalanuvchi
   ushbu havolalardan birini tanlash ehtimoli: 1 / L(j).
   Stoxastik o'tish matritsasi M quyidagicha tuziladi:
       M[i, j] = 1 / L(j), agar j -> i ga havola bo'lsa
       M[i, j] = 0, aks holda.

3. Tasodifiy sayohatchi modeli va Damping factor (d = 0.85):
   Foydalanuvchi 85% ehtimol bilan havolalar bo'yicha ketadi, 15% ehtimol bilan
   ixtiyoriy boshqa sayt manzilini yozib o'tadi (teleportatsiya).
   Google matritsasi (G):
       G = d * M + ((1 - d) / N) * E
   bu yerda E — barcha elementlari 1 bo'lgan (N x N) matritsa.

4. Xos sonlar va Xos vektorlar (Perron-Frobenius Teoremasi):
   Google matritsasi G uchun xos vektor tenglamasi:
       G * r = lambda * r
   G ustun-stoxastik va musbat matritsa bo'lgani uchun, uning eng katta
   xos qiymati AYNAN lambda = 1 ga teng bo'ladi!
   Ushbu lambda = 1 ga mos keluvchi xos vektor r (statsionar vektor)
   har bir saytning PageRank ballini bildiradi!
"""

import numpy as np
import json

class PageRankEngine:
    """
    PageRank algoritmini xos sonlar, xos vektorlar va
    quvvat iteratsiyasi (Power Iteration) usullari orqali hisoblovchi sinf.
    """

    def __init__(self, damping_factor=0.85):
        # Damping factor: odatda 0.85 (Google standarti)
        self.damping_factor = damping_factor
        
        # Saytlar ro'yxati: [{'id': 0, 'name': 'google.com', 'category': 'Search'}, ...]
        self.nodes = []
        
        # Havolalar (qirralar) ro'yxati: [{'source': 0, 'target': 1}, ...]
        self.links = []
        
        # Hisoblangan natijalar
        self.pagerank_scores = {}
        self.iteration_history = []
        self.transition_matrix = None
        self.google_matrix = None
        self.eigenvalue = 1.0

    def set_network(self, nodes, links):
        """
        1-QADAM: Tarmoq tugunlari (saytlar) va ular orasidagi havolalarni o'rnatish.
        """
        self.nodes = nodes
        self.links = links
        self.pagerank_scores = {}
        self.iteration_history = []

    def build_matrices(self):
        """
        2-QADAM: Chiziqli algebra matritsalarini qurish:
        1. Adjacency (Qo'shnilik) matritsasi
        2. M (Stoxastik o'tish) matritsasi
        3. G (Google) matritsasi
        """
        N = len(self.nodes)
        if N == 0:
            return None, None, None

        # Sayt ID larini 0 dan N-1 gacha indekslarga xaritalash
        id_to_idx = {node['id']: idx for idx, node in enumerate(self.nodes)}

        # A) Qo'shnilik matritsasi: A[i, j] = 1 (agar j -> i havola bo'lsa)
        A = np.zeros((N, N), dtype=np.float64)
        out_degrees = np.zeros(N, dtype=np.int32)

        for link in self.links:
            src = id_to_idx.get(link['source'])
            dst = id_to_idx.get(link['target'])
            if src is not None and dst is not None and src != dst:
                A[dst, src] = 1.0
                out_degrees[src] += 1

        # B) Stoxastik o'tish matritsasi (M):
        # Har bir ustun yig'indisi 1 ga teng bo'lishi shart (ehtimolliklar yig'indisi)
        M = np.zeros((N, N), dtype=np.float64)
        for j in range(N):
            if out_degrees[j] > 0:
                # Agar saytdan chiquvchi havolalar bo'lsa, ularga teng taqsimlanadi
                M[:, j] = A[:, j] / out_degrees[j]
            else:
                # Dangling node (tupik sayt): hech qayerga havola bermasa,
                # barcha saytlarga teng ehtimollikda o'tiladi (1 / N)
                M[:, j] = 1.0 / N

        # C) Google matritsasi (G):
        # G = d * M + ((1 - d) / N) * E
        d = self.damping_factor
        E = np.ones((N, N), dtype=np.float64)
        G = d * M + ((1.0 - d) / N) * E

        self.transition_matrix = M
        self.google_matrix = G
        return A, M, G

    def compute_pagerank_power_iteration(self, max_iter=100, tol=1e-6):
        """
        3-QADAM: Quvvat iteratsiyasi (Power Iteration) usuli orqali
        statsionar xos vektorni hisoblash.
        
        Formula: r_{t+1} = G * r_t
        Har bir qadamda vektor yangilanadi va o'zgarish tol dan kamayguncha davom etadi.
        """
        N = len(self.nodes)
        if N == 0:
            return {}, []

        A, M, G = self.build_matrices()
        d = self.damping_factor

        # Boshlang'ich vektor: barcha saytlar bir xil ehtimollikda (1 / N)
        r = np.ones(N, dtype=np.float64) / N
        self.iteration_history = [r.copy()]

        for step in range(1, max_iter + 1):
            # Yangi vektor: r_new = d * M * r + (1 - d) / N
            r_new = d * (M @ r) + ((1.0 - d) / N)
            
            # Normalizatsiya (ehtimolliklar yig'indisi 1 bo'lishini ta'minlash)
            r_new = r_new / np.sum(r_new)
            
            self.iteration_history.append(r_new.copy())
            
            # Yaqinlashuv xatoligini tekshirish (L1 norma)
            diff = np.sum(np.abs(r_new - r))
            r = r_new
            if diff < tol:
                break

        # Natijalarni sayt ID lari bo'yicha lug'atga yig'amiz
        scores = {}
        for idx, node in enumerate(self.nodes):
            scores[node['id']] = {
                'id': node['id'],
                'name': node.get('name', f"Sayt {node['id']}"),
                'url': node.get('url', f"https://site{node['id']}.uz"),
                'category': node.get('category', 'Umumiy'),
                'score': float(r[idx]),
                'percent': float(r[idx] * 100.0),
                'in_links': int(np.sum(A[idx, :])),
                'out_links': int(np.sum(A[:, idx]))
            }

        self.pagerank_scores = scores
        return scores, self.iteration_history

    def compute_pagerank_eigenvectors(self):
        """
        4-QADAM: Aniq algebraik xos vektorlar usuli (numpy.linalg.eig).
        Bu to'g'ridan-to'g'ri G * r = 1 * r tenglamasini xos vektor topish orqali yechadi.
        """
        N = len(self.nodes)
        if N == 0:
            return {}

        _, _, G = self.build_matrices()
        
        # Xos sonlar va xos vektorlarni topamiz
        eigenvalues, eigenvectors = np.linalg.eig(G)
        
        # Eng katta xos son lambda = 1 ga eng yaqin bo'lgan indeksni topamiz
        idx_max = np.argmin(np.abs(eigenvalues - 1.0))
        self.eigenvalue = float(np.real(eigenvalues[idx_max]))
        
        # Unga mos keluvchi xos vektor
        dominant_vector = np.real(eigenvectors[:, idx_max])
        
        # Vektorni manfiy bo'lsa musbatga o'girib, yig'indisini 1 ga keltiramiz
        if np.sum(dominant_vector) < 0:
            dominant_vector = -dominant_vector
        dominant_vector = dominant_vector / np.sum(dominant_vector)

        eig_scores = {}
        for idx, node in enumerate(self.nodes):
            eig_scores[node['id']] = float(dominant_vector[idx])

        return eig_scores

    @staticmethod
    def get_preset_network(preset_name="google_mini"):
        """
        Test va demonstratsiya uchun tayyor veb-tarmoq modellari.
        """
        if preset_name == "google_mini":
            # 8 ta saytdan iborat realistik internet modeli
            nodes = [
                {'id': 0, 'name': 'Google Qidiruv', 'url': 'google.com', 'category': 'Qidiruv', 'color': '#4285F4'},
                {'id': 1, 'name': 'Wikipedia Entsiklopediya', 'url': 'wikipedia.org', 'category': 'Entsiklopediya', 'color': '#E056FD'},
                {'id': 2, 'name': 'YouTube Video Portal', 'url': 'youtube.com', 'category': 'Video/Media', 'color': '#FF0000'},
                {'id': 3, 'name': 'TIU Universitet Sayti', 'url': 'tiu.edu.uz', 'category': 'Ta\'lim', 'color': '#00B894'},
                {'id': 4, 'name': 'IT Dasturchilar Forumi', 'url': 'devforum.uz', 'category': 'Hamjamiyat', 'color': '#F39C12'},
                {'id': 5, 'name': 'Texnologiyalar Yangiliklari', 'url': 'technews.uz', 'category': 'Yangiliklar', 'color': '#0984E3'},
                {'id': 6, 'name': 'Shaxsiy Blog (Dasturchi)', 'url': 'ibrohim.dev', 'category': 'Blog', 'color': '#6C5CE7'},
                {'id': 7, 'name': 'Onlayn Do\'kon', 'url': 'shop.uz', 'category': 'Savdo', 'color': '#E17055'}
            ]
            links = [
                # Wikipedia ga juda ko'p saytlar havola beradi (u yuqori reyting oladi)
                {'source': 0, 'target': 1},
                {'source': 4, 'target': 1},
                {'source': 5, 'target': 1},
                {'source': 6, 'target': 1},
                # Google ga deyarli hamma havola beradi
                {'source': 1, 'target': 0},
                {'source': 3, 'target': 0},
                {'source': 4, 'target': 0},
                {'source': 7, 'target': 0},
                # YouTube
                {'source': 0, 'target': 2},
                {'source': 1, 'target': 2},
                {'source': 6, 'target': 2},
                # TIU ta'lim saytiga blog va forumlar
                {'source': 4, 'target': 3},
                {'source': 6, 'target': 3},
                # Yangiliklar
                {'source': 0, 'target': 5},
                {'source': 4, 'target': 5},
                # Shaxsiy blog
                {'source': 4, 'target': 6},
                # Savdo do'koni
                {'source': 0, 'target': 7},
                {'source': 5, 'target': 7}
            ]
            return nodes, links

        elif preset_name == "spider_trap":
            # 4 ta saytli "Tuzoqli tarmoq" (Spider Trap ko'rsatish uchun)
            nodes = [
                {'id': 0, 'name': 'A (Oddiy sayt)', 'url': 'site-a.com', 'category': 'Oddiy'},
                {'id': 1, 'name': 'B (Oddiy sayt)', 'url': 'site-b.com', 'category': 'Oddiy'},
                {'id': 2, 'name': 'C (Tuzoq sayt - o\'ziga havola beradi)', 'url': 'trap.com', 'category': 'Tuzoq'},
                {'id': 3, 'name': 'D (Oddiy sayt)', 'url': 'site-d.com', 'category': 'Oddiy'}
            ]
            links = [
                {'source': 0, 'target': 1},
                {'source': 1, 'target': 2},
                {'source': 2, 'target': 2}, # O'ziga o'zi havola beradi
                {'source': 3, 'target': 2}
            ]
            return nodes, links
            
        else:
            # Oddiy 4 ta saytli siklli tarmoq
            nodes = [
                {'id': 0, 'name': 'Sayt 1', 'url': 'site1.com'},
                {'id': 1, 'name': 'Sayt 2', 'url': 'site2.com'},
                {'id': 2, 'name': 'Sayt 3', 'url': 'site3.com'},
                {'id': 3, 'name': 'Sayt 4', 'url': 'site4.com'}
            ]
            links = [
                {'source': 0, 'target': 1},
                {'source': 1, 'target': 2},
                {'source': 2, 'target': 0},
                {'source': 3, 'target': 0}
            ]
            return nodes, links
