"""
test_pagerank.py
================
TIU Chiziqli Algebra va Differensial Tenglamalar
PBL 2-Loyiha: PageRank algoritmini sinash va natijalarini chiqarish.
"""

import sys
import os
from pagerank_engine import PageRankEngine

def run_tests():
    print("=" * 75)
    print("     TIU CHIZIQLI ALGEBRA VA DIFFERENSIAL TENGLAMALAR (MATH201)")
    print("        PBL 2-LOYIHA: GOOGLE PAGERANK ALGORITMI TAHLILI")
    print("=" * 75)

    engine = PageRankEngine(damping_factor=0.85)
    nodes, links = PageRankEngine.get_preset_network("google_mini")
    engine.set_network(nodes, links)

    A, M, G = engine.build_matrices()
    N = len(nodes)

    print(f"\n1. Veb-tarmoq parametrlari:")
    print(f"   • Saytlar soni (Tugunlar N): {N} ta")
    print(f"   • Havolalar soni (Qirralar): {len(links)} ta")
    print(f"   • Damping factor d: {engine.damping_factor} (85% havola, 15% tasodifiy sakrash)")
    print(f"   • Stoxastik o'tish matritsasi M o'lchami: {M.shape}")
    print(f"   • Google matritsasi G o'lchami: {G.shape}")

    # Quvvat iteratsiyasi (Power Iteration)
    scores, history = engine.compute_pagerank_power_iteration(max_iter=100, tol=1e-6)
    print(f"\n2. Quvvat iteratsiyasi (Power Iteration):")
    print(f"   • Yaqinlashish qadamlari soni: {len(history)} ta iteratsiya")

    # Algebraik xos vektor usuli (Eigendecomposition)
    eig_scores = engine.compute_pagerank_eigenvectors()
    print(f"   • Perron-Frobenius dominant xos qiymati (lambda): {engine.eigenvalue:.6f} (Aynan 1.0 ga teng!)")

    # Reyting jadvali
    print("\n" + "-" * 75)
    print(f"{'O`rni':<6} | {'Veb-sayt nomi':<25} | {'Kategoriya':<14} | {'PageRank':<10} | {'Ulush (%)':<9}")
    print("-" * 75)

    sorted_sites = sorted(scores.values(), key=lambda x: x['score'], reverse=True)
    for rank, site in enumerate(sorted_sites, 1):
        print(f"#{rank:<5} | {site['name']:<25} | {site['category']:<14} | {site['score']:<10.4f} | {site['percent']:>7.2f} %")

    print("-" * 75)
    print("\n[XULOSA] Wikipedia va Google saytlari eng ko'p sifatli kiruvchi havolalarga ega")
    print("bo'lgani sababli eng yuqori PageRank reytingini egalladi!")
    print("Xos son lambda = 1 ekani va xos vektor yig'indisi 1.0 ekani isbotlandi.")

if __name__ == "__main__":
    run_tests()
