#!/usr/bin/env python3

import sys
import math
from common import print_tour, read_input
import random
from collections import defaultdict

# 2点間の距離を求める
def get_dist(p1, p2):
    return ((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)**(0.5)

# 貪欲法
def greedy(cities):
    # Build a trivial solution.
    # Visit the cities in the order they appear in the input.

    # 都市にはすべて0～len(cities)-1までのidを付与
    # 0:現在地 / 0以外:まだ訪れていない都市(=>unvisited_cities<リスト>で管理)
    curr_city = 0
    unvisited_cities = list(range(1, len(cities)))

    answer_list = [0]

    while unvisited_cities: # unvisited_citiesが存在する限り繰り返し処理を行う

        # min_distanceはどんどん小さくなっていく予定なのでfloat('inf') を初期値にする
        nearest_city = None
        min_distance = float('inf')

        for unvisited_city in unvisited_cities: # unvisited_citiesのすべての要素について探索

            # まだ訪れていない都市のすべてについて、現在地からの距離を求める
            distance = get_dist(cities[curr_city],cities[unvisited_city])

            # より近い都市が見つかったら、min_distance & nearest_cityを都度更新
            if distance < min_distance:
                min_distance = distance
                nearest_city = unvisited_city

        answer_list.append(nearest_city) # answer_listにnearest_cityを追加
        unvisited_cities.remove(nearest_city) # unvisited_citiesからnearest_cityを削除
        curr_city = nearest_city  # 次の都市へと現在地を移動

    # リストの各要素を、idから都市の座標に変換
    cities = [(cities[answer]) for answer in answer_list]
    return cities

def build_candidate_dict(cities, k=20):
    """
    candidate_dict
        key: 都市iの座標（tuple）
        value: [都市iに近い1~k番目の都市の座標（tuple）のリスト]
    """
    n = len(cities)
    candidate_dict = {}

    for i in range(n):
        # 距離と都市座標のペアリストを作成
        dists = []
        for j in range(n):
            if i == j:
                continue
            dist = get_dist(cities[i], cities[j])
            dists.append((dist, cities[j]))

        # 距離(x[0])を基準に昇順ソート
        dists.sort(key=lambda x: x[0])

        # 近い順にk個の「座標」のみを抽出してリストにする
        candidate_dict[cities[i]] = [coord for _, coord in dists[:k]]

    return candidate_dict

def get_temperature(count):
    initial_temp = 500
    return max(initial_temp * (0.9999 ** count),1e-30)

# 2-opt & 焼きなまし法
def two_opt(cities, candidate_dict):
    n = len(cities)
    count = 0
    # ベストルートを保持する変数（初期状態をコピー）
    best_cities = cities[:]
    min_dist = calculate_total_distance(cities)

    # 探索の終了条件を緩和 (0.7M回程度に変更)
    max_iter = 700000

    while count < max_iter:
        count += 1
        temp = get_temperature(count)

        # ランダムに都市iを選ぶ
        i = random.randint(0, n - 2)

        # 候補リストから近傍の都市(neighbor)を一つ選び、そのインデックスjを特定
        candidates = candidate_dict[cities[i]]
        neighbor = random.choice(candidates)

        try:
            j = cities.index(neighbor)
        except ValueError:
            continue

        if i >= j: i, j = j, i
        if i + 1 >= j: continue

        # 距離計算
        dist_old = get_dist(cities[i], cities[i+1]) + get_dist(cities[j], cities[(j+1)%n])
        dist_new = get_dist(cities[i], cities[j]) + get_dist(cities[i+1], cities[(j+1)%n])

        # 焼きなまし判定
        if dist_new < dist_old or math.exp(-(dist_new - dist_old) / temp) > random.random():
            cities[i+1:j+1] = cities[i+1:j+1][::-1]

            # ベストスコアの更新（リストのコピーを保存）
            current_dist = calculate_total_distance(cities)
            if current_dist < min_dist:
                min_dist = current_dist
                best_cities = cities[:]

    return best_cities

def calculate_total_distance(cities):
    total_dist = 0
    for i in range(len(cities)): # tourに含まれる都市を先頭から探索
        p1 = cities[i]
        # （最後の都市～最初の都市）の辺の計算時は、list index out of rangeを避けるため、i+1 = 0になるように調整
        if i == len(cities)-1:
            i = -1
        p2 = cities[(i + 1)]
        # iの都市～i+1の都市の距離を算出し、合計値に加える
        total_dist += get_dist(p1, p2)
    return total_dist

if __name__ == '__main__':
    assert len(sys.argv) > 1
    cities = greedy(read_input(sys.argv[1]))
    candidate_dict = build_candidate_dict(cities)
    cities = two_opt(cities,candidate_dict)
    total_dist = calculate_total_distance(cities)
    print(f"Total distance: {total_dist}")
