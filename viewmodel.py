"""
围棋游戏ViewModel层
连接Model与View，处理交互逻辑，定义PyQt信号
"""

from PyQt5.QtCore import QObject, pyqtSignal
from model import GoModel


class GoViewModel(QObject):
    """围棋游戏ViewModel类"""

    # 定义信号
    board_updated_signal = pyqtSignal()  # 棋盘状态更新
    player_changed_signal = pyqtSignal(int)  # 当前玩家切换
    game_over_signal = pyqtSignal(bool, int, int)  # 游戏结束(是否结束, 黑方得分, 白方得分)
    message_signal = pyqtSignal(str)  # 显示消息

    def __init__(self, board_size=9):
        super().__init__()
        self.model = GoModel(board_size)

    def on_cell_clicked(self, x, y):
        """处理View传来的点击落子请求"""
        if self.model.place_stone(x, y):
            # 落子成功，发送信号通知View更新
            self.board_updated_signal.emit()

            # 检查游戏是否结束
            if self.model.game_over:
                black_score, white_score = self.model.get_score()
                self.game_over_signal.emit(True, black_score, white_score)
        else:
            # 落子失败，发送消息提示
            self.message_signal.emit("此处不能落子！")

    def on_pass_clicked(self):
        """处理View传来的Pass请求"""
        self.model.pass_move()
        self.board_updated_signal.emit()

        # 更新当前玩家信号
        self.player_changed_signal.emit(self.model.current_player)

        # 检查游戏是否结束
        if self.model.game_over:
            black_score, white_score = self.model.get_score()
            self.game_over_signal.emit(True, black_score, white_score)

    def on_restart_clicked(self):
        """处理View传来的重新开始请求"""
        self.model.reset()
        self.board_updated_signal.emit()
        self.player_changed_signal.emit(self.model.current_player)
        self.game_over_signal.emit(False, 0, 0)
        self.message_signal.emit("游戏重新开始！")

    def get_current_player(self):
        """获取当前玩家"""
        return self.model.current_player

    def get_board_state(self):
        """获取棋盘状态"""
        return self.model.board.copy()

    def get_game_over(self):
        """获取游戏是否结束"""
        return self.model.game_over

    def get_player_name(self, player):
        """获取玩家名称（1=黑，2=白）"""
        return "黑方" if player == 1 else "白方"

    def get_captured_count(self, player):
        """获取被吃子数"""
        if player == 1:
            return self.model.captured_black
        else:
            return self.model.captured_white

    def get_ko_point(self):
        """获取打劫禁入点坐标"""
        return self.model.ko_point

    def get_current_player_name(self):
        """获取当前玩家名称"""
        return self.get_player_name(self.model.current_player)

    def get_last_move(self):
        """获取最后一步落子位置"""
        return self.model.last_move

    def is_ko_point(self, x, y):
        """检查是否为打劫禁入点"""
        return self.model.ko_point == (x, y)