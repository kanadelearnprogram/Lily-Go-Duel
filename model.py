"""
围棋游戏Model层
实现9x9围棋的核心规则逻辑，不包含任何UI代码
"""

import numpy as np


class GoModel:
    """围棋游戏核心逻辑类"""

    def __init__(self, board_size=9):
        self.board_size = board_size
        self.reset()

    def reset(self):
        """重置游戏状态"""
        # 0=空，1=黑，2=白
        self.board = np.zeros((self.board_size, self.board_size), dtype=int)
        self.current_player = 1  # 黑子先手
        self.game_over = False
        self.ko_point = None  # 打劫禁入点 (x, y)
        self.last_move = None  # 上一步落子位置
        self.consecutive_passes = 0  # 连续Pass次数
        self.captured_black = 0  # 被吃黑子数
        self.captured_white = 0  # 被吃白子数
        self.move_history = []  # 落子历史

    def get_liberties(self, x, y):
        """计算(x,y)位置棋块的气数"""
        if not self._is_valid_position(x, y):
            return 0

        color = self.board[x, y]
        if color == 0:
            return 0

        # 使用BFS搜索相连的同色棋子
        visited = set()
        queue = [(x, y)]
        liberties = set()

        while queue:
            cx, cy = queue.pop(0)
            if (cx, cy) in visited:
                continue

            visited.add((cx, cy))

            # 检查四个方向
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nx, ny = cx + dx, cy + dy

                if self._is_valid_position(nx, ny):
                    if self.board[nx, ny] == 0:  # 空位，算作气
                        liberties.add((nx, ny))
                    elif self.board[nx, ny] == color:  # 同色棋子
                        if (nx, ny) not in visited:
                            queue.append((nx, ny))

        return len(liberties)

    def get_group(self, x, y):
        """获取(x,y)位置所在的所有同色棋子"""
        if not self._is_valid_position(x, y):
            return set()

        color = self.board[x, y]
        if color == 0:
            return set()

        # BFS搜索相连的同色棋子
        visited = set()
        queue = [(x, y)]
        group = set()

        while queue:
            cx, cy = queue.pop(0)
            if (cx, cy) in visited:
                continue

            visited.add((cx, cy))
            group.add((cx, cy))

            # 检查四个方向
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nx, ny = cx + dx, cy + dy

                if (self._is_valid_position(nx, ny) and
                    self.board[nx, ny] == color and
                    (nx, ny) not in visited):
                    queue.append((nx, ny))

        return group

    def remove_group(self, x, y):
        """移除(x,y)位置的无气棋块"""
        group = self.get_group(x, y)
        if not group:
            return 0

        color = self.board[x, y]
        removed_count = len(group)

        # 移除棋子
        for gx, gy in group:
            self.board[gx, gy] = 0

        # 更新吃子计数
        if color == 1:  # 黑子被吃
            self.captured_black += removed_count
        else:  # 白子被吃
            self.captured_white += removed_count

        return removed_count

    def _is_valid_position(self, x, y):
        """检查坐标是否在棋盘范围内"""
        return 0 <= x < self.board_size and 0 <= y < self.board_size

    def _is_ko_move(self, x, y, color):
        """检查是否为打劫禁入"""
        if self.ko_point is None:
            return False

        # 必须与上一步吃的棋子同色
        if color != self.current_player:
            return False

        # 必须恰好吃掉一个子形成打劫
        if self.last_move != (x, y):
            return False

        # 模拟落子，看是否能提子
        temp_board = self.board.copy()
        temp_board[x, y] = color

        # 检查相邻的敌方棋块
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if self._is_valid_position(nx, ny) and temp_board[nx, ny] == 3 - color:
                # 计算敌方棋块的气
                liberties = self._count_liberties(nx, ny, temp_board)
                if liberties == 0:
                    return True

        return False

    def _count_liberties(self, x, y, board_state):
        """在给定棋盘状态下计算(x,y)位置棋块的气数"""
        color = board_state[x, y]
        if color == 0:
            return 0

        # 使用BFS
        visited = set()
        queue = [(x, y)]
        liberties = 0

        while queue:
            cx, cy = queue.pop(0)
            if (cx, cy) in visited:
                continue

            visited.add((cx, cy))

            # 检查四个方向
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nx, ny = cx + dx, cy + dy

                if self._is_valid_position(nx, ny):
                    if board_state[nx, ny] == 0:  # 空位
                        liberties += 1
                    elif board_state[nx, ny] == color:  # 同色棋子
                        if (nx, ny) not in visited:
                            queue.append((nx, ny))

        return liberties

    def is_valid_move(self, x, y, color):
        """判断落子是否合法"""
        # 游戏已结束
        if self.game_over:
            return False

        # 位置无效
        if not self._is_valid_position(x, y):
            return False

        # 位置已有棋子
        if self.board[x, y] != 0:
            return False

        # 打劫禁入
        if self._is_ko_move(x, y, color):
            return False

        # 模拟落子
        temp_board = self.board.copy()
        temp_board[x, y] = color

        # 检查是否能提子
        can_capture = False
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if self._is_valid_position(nx, ny) and temp_board[nx, ny] == 3 - color:
                if self._count_liberties(nx, ny, temp_board) == 0:
                    can_capture = True
                    break

        # 如果不能提子，检查自身是否会被提
        if not can_capture:
            if self._count_liberties(x, y, temp_board) == 0:
                return False

        # 检查是否为自杀规则（简单规则下允许自杀）
        return True

    def place_stone(self, x, y):
        """尝试落子，返回是否成功"""
        if not self.is_valid_move(x, y, self.current_player):
            return False

        # 记录历史
        self.move_history.append((x, y, self.current_player))

        # 落子
        self.board[x, y] = self.current_player
        self.last_move = (x, y)

        # 检查并移除被吃的棋子
        captured_stones = []
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if self._is_valid_position(nx, ny) and self.board[nx, ny] == 3 - self.current_player:
                if self.get_liberties(nx, ny) == 0:
                    removed = self.remove_group(nx, ny)
                    captured_stones.extend([(nx, ny)] * removed)

        # 检查是否形成打劫
        if len(captured_stones) == 1:
            # 获取被吃棋子的位置
            captured_x, captured_y = captured_stones[0]
            # 检查这个棋子是否是单个棋子
            group = self.get_group(captured_x, captured_y)
            if len(group) == 1:
                self.ko_point = (captured_x, captured_y)
            else:
                self.ko_point = None
        else:
            self.ko_point = None

        # 重置连续Pass计数
        self.consecutive_passes = 0

        # 切换玩家
        self.current_player = 3 - self.current_player

        return True

    def pass_move(self):
        """当前玩家Pass"""
        if self.game_over:
            return

        self.consecutive_passes += 1
        self.last_move = None
        self.ko_point = None

        # 如果双方连续Pass，游戏结束
        if self.consecutive_passes >= 2:
            self.game_over = True
        else:
            # 切换玩家
            self.current_player = 3 - self.current_player

    def get_score(self):
        """计算双方得分（简化版，只计算领地）"""
        # 使用简单的领地计算方法
        territory = np.zeros((self.board_size, self.board_size), dtype=int)
        visited = set()

        for i in range(self.board_size):
            for j in range(self.board_size):
                if (i, j) not in visited and self.board[i, j] == 0:
                    # 使用BFS寻找空地区域
                    region = set()
                    queue = [(i, j)]
                    border_colors = set()

                    while queue:
                        cx, cy = queue.pop(0)
                        if (cx, cy) in region:
                            continue

                        region.add((cx, cy))

                        # 检查四个方向
                        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                            nx, ny = cx + dx, cy + dy

                            if self._is_valid_position(nx, ny):
                                if self.board[nx, ny] == 0:  # 空位
                                    if (nx, ny) not in region:
                                        queue.append((nx, ny))
                                else:  # 边界棋子
                                    border_colors.add(self.board[nx, ny])

                    # 如果区域被单一颜色包围，则为该颜色的领地
                    if len(border_colors) == 1:
                        for rx, ry in region:
                            territory[rx, ry] = border_colors.pop()

                    visited.update(region)

        # 计算得分
        black_score = np.sum(self.board == 1) + np.sum(territory == 1) + self.captured_white
        white_score = np.sum(self.board == 2) + np.sum(territory == 2) + self.captured_black

        return black_score, white_score