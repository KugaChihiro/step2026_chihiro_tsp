2026/06/18

## 採用したアルゴリズム
  貪欲法＋2-opt

## 基本構成
```python:solver.random.py
  if __name__ == '__main__':
      assert len(sys.argv) > 1
      tour = greedy(read_input(sys.argv[1])) # greedy（貪欲法）最適化した経路を返す
      tour = two_opt(tour)                   # 2-optでさらに最適化した経路を返す
      total_dist = calculate_total_distance(tour) # その経路の合計距離を算出
      print(f"Total distance: {total_dist}")
```
## greedyの実装
### 基本方針
最短距離にある都市を選択し続ける。

```python:solver.random.py
 def greedy(cities):

    # 都市にはすべて0～len(cities)-1までのidを付与
    # 0:現在地 / 0以外:まだ訪れていない都市(=>unvisited_cities<リスト>で管理)
    curr_city = 0
    unvisited_cities = list(range(1, len(cities)))

    answer_list = [0]

    while unvisited_cities: # unvisited_citiesが[]になるまで、繰り返し処理を行う

        # min_distanceはどんどん小さくなっていく予定なのでfloat('inf') を初期値にする
        nearest_city = None
        min_distance = float('inf')
        for unvisited_city in unvisited_cities: # unvisited_citiesのすべての要素について探索

            # まだ訪れていない都市のすべてについて、現在地からの距離を求める
            x = cities[curr_city][0] - cities[unvisited_city][0]
            y = cities[curr_city][1] - cities[unvisited_city][1]
            distance = (x**2 + y**2)**(0.5)

            # より近い都市が見つかったら、min_distance & nearest_cityを都度更新
            if distance < min_distance:
                min_distance = distance
                nearest_city = unvisited_city

        answer_list.append(nearest_city) # answer_listにnearest_cityを追加
        unvisited_cities.remove(nearest_city) # unvisited_citiesからnearest_cityを削除
        curr_city = nearest_city  # 次の都市へと現在地を移動

    # リストの各要素を、idから都市の座標に変換して、返り値を設定
    cities = [(cities[answer]) for answer in answer_list]
    return cities
```

### 2-opt
### 基本方針
貪欲法で求めた回路のうち、辺を2本選び、その辺を繋ぎ変えることを考える。
繋ぎ変えることによって2辺の合計の長さが短くなるなら繋ぎ変える。短くならないなら何もしない。

```python:solver.random.py
def two_opt(cities):
    improved = True

    # 「2辺をランダムに選び、コストが低くなる方につなぎかえる」という処理を一周としている
    # 一周しても改善が起きなくなるまで繰り返し、上記の処理を繰り返す

    while improved:
        improved = False

        # 1つ目の辺：(i, i+1)　/ 二つ目の辺:(j, j+1)
        for i in range(len(cities)):

            for j in range(i + 2, len(cities) - 1): # i~i+1の辺と点を1つも共有しない範囲でjを探索

                # つなぎかえ前の2辺の合計距離
                dist_old = get_dist(cities[i], cities[i+1]) + get_dist(cities[j], cities[j+1])

                # つなぎかえ後の2辺の合計距離
                dist_new = get_dist(cities[i], cities[j]) + get_dist(cities[i+1], cities[j+1])

                # 距離が短縮される場合のみ、実際に経路を入れ替える
                if dist_new < dist_old:
                    # 辺の接続先を付け替える　=> i+1 から j までの区間を反転させる
                    cities[i+1:j+1] = cities[i+1:j+1][::-1]
                    improved = True
    return cities
```

