"""
    针对某个小时的风险特征矩阵，将其转换为某个小时的图风险特征表示。
    0.加载风险特征矩阵
    1.筛选出有风险值的矩阵下标
    2.使用八方法构建图
        2.1图结构
        2.2图数据（风险，流入，流出）
    3.保存新
"""

import numpy as np
import networkx as nx
import pickle as pkl


def load_grid_data(fileName):
    with open(fileName, 'rb') as f:
        data = pkl.load(f)
    return data


def select_index(grid_data):
    index_ls = list()
    a = 1
    return index_ls


def process_grid_to_graph(grid_data):
    """
    将20x20网格数据转换为图结构，删除零值节点并重新编号

    参数:
        grid_data: 20x20的numpy数组，包含网格数据

    返回:
        G: 处理后的图对象
        adjacency_matrix: 对应的邻接矩阵
        value_dict: 节点值字典{新节点ID: 原始值}
    """
    size = 20
    G = nx.Graph()

    # 步骤1: 识别非零节点并建立映射
    non_zero_nodes = []
    old_to_new = {}  # 旧节点ID到新节点ID的映射
    new_to_old = {}  # 新节点ID到旧节点ID的映射
    value_dict = {}  # 新节点ID到节点值的映射

    new_id = 0
    for i in range(size):
        for j in range(size):
            old_id = i * size + j
            if grid_data[i, j] != 0:
                old_to_new[old_id] = new_id
                new_to_old[new_id] = old_id
                value_dict[new_id] = grid_data[i, j]
                non_zero_nodes.append(old_id)
                new_id += 1

    # 步骤2: 添加非零节点到图中
    for new_id in new_to_old:
        old_id = new_to_old[new_id]
        i, j = old_id // size, old_id % size
        G.add_node(new_id, value=value_dict[new_id], pos=(i, j))

    # 步骤3: 添加边(八连接)
    for new_id1 in new_to_old:
        old_id1 = new_to_old[new_id1]
        i1, j1 = old_id1 // size, old_id1 % size

        # 检查8个可能的邻居
        for di in [-1, 0, 1]:
            for dj in [-1, 0, 1]:
                if di == 0 and dj == 0:  # 跳过自身
                    continue

                i2, j2 = i1 + di, j1 + dj
                if 0 <= i2 < size and 0 <= j2 < size:  # 确保在网格内
                    old_id2 = i2 * size + j2
                    if old_id2 in old_to_new:  # 检查邻居是否是非零节点
                        new_id2 = old_to_new[old_id2]
                        G.add_edge(new_id1, new_id2)

    # 步骤4: 构建邻接矩阵
    num_nodes = len(G.nodes())
    adjacency_matrix = np.zeros((num_nodes, num_nodes), dtype=int)

    for edge in G.edges():
        i, j = edge
        adjacency_matrix[i, j] = 1
        adjacency_matrix[j, i] = 1  # 无向图，矩阵对称

    return G, adjacency_matrix, value_dict


if __name__ == "__main__":
    file_name = '../data/all_data.pkl'
    data = load_grid_data(file_name)
    index_ls = select_index(data)


# 示例使用
if __name__ == "__main__":
    # 创建一个示例20x20网格(约30%非零值)
    np.random.seed(42)
    example_grid = np.random.choice([0, 1, 2, 3], size=(20, 20), p=[0.7, 0.1, 0.1, 0.1])

    # 处理网格数据
    graph, adj_matrix, node_values = process_grid_to_graph(example_grid)

    # 输出结果
    print(f"原始网格中非零值数量: {np.count_nonzero(example_grid)}")
    print(f"处理后图的节点数: {graph.number_of_nodes()}")
    print(f"处理后图的边数: {graph.number_of_edges()}")
    print("\n节点值字典(新ID:值):")
    print(node_values)
    print("\n邻接矩阵前10x10部分:")
    print(adj_matrix[:10, :10])
