"""
围棋游戏View层
使用PyQt5实现界面展示，包含9x9棋盘和交互控件
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                            QPushButton, QGridLayout, QMessageBox, QApplication)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QPainter, QColor, QBrush, QPen, QFont
import numpy as np


class GoBoardWidget(QWidget):
    """棋盘绘制控件"""

    clicked = pyqtSignal(int, int)  # 定义信号：clicked(row, col)

    def __init__(self, board_size=9, cell_size=40):
        super().__init__()
        self.board_size = board_size
        self.cell_size = cell_size
        self.setFixedSize(board_size * cell_size + 40, board_size * cell_size + 40)
        self.board = None
        self.last_move = None
        self.ko_point = None

    def set_board_state(self, board):
        """设置棋盘状态"""
        self.board = board
        self.update()

    def set_last_move(self, last_move):
        """设置最后一步落子位置"""
        self.last_move = last_move
        self.update()

    def set_ko_point(self, ko_point):
        """设置打劫禁入点"""
        self.ko_point = ko_point
        self.update()

    def paintEvent(self, event):
        """绘制棋盘"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # 绘制背景
        painter.fillRect(self.rect(), QColor(220, 179, 92))  # 棋盘黄色

        # 绘制网格线
        painter.setPen(QPen(QColor(0, 0, 0), 1))

        # 横线
        for i in range(self.board_size):
            y = 20 + i * self.cell_size
            painter.drawLine(20, y, 20 + (self.board_size - 1) * self.cell_size, y)

        # 竖线
        for i in range(self.board_size):
            x = 20 + i * self.cell_size
            painter.drawLine(x, 20, x, 20 + (self.board_size - 1) * self.cell_size)

        # 绘制星位（天元和四个角的星位）
        painter.setBrush(QBrush(QColor(0, 0, 0)))
        star_positions = []

        # 9x9棋盘的星位
        if self.board_size == 9:
            star_positions = [(2, 2), (2, 6), (4, 4), (6, 2), (6, 6)]

        for sx, sy in star_positions:
            x = 20 + sx * self.cell_size
            y = 20 + sy * self.cell_size
            painter.drawEllipse(x - 3, y - 3, 6, 6)

        # 绘制棋子
        if self.board is not None:
            painter.setPen(QPen(Qt.NoPen))

            for i in range(self.board_size):
                for j in range(self.board_size):
                    if self.board[i, j] != 0:
                        x = 20 + j * self.cell_size
                        y = 20 + i * self.cell_size

                        # 绘制棋子阴影
                        painter.setBrush(QBrush(QColor(0, 0, 0, 50)))
                        painter.drawEllipse(x - 15, y - 15, 30, 30)

                        # 绘制棋子
                        if self.board[i, j] == 1:  # 黑子
                            painter.setBrush(QBrush(QColor(0, 0, 0)))
                        else:  # 白子
                            painter.setBrush(QBrush(QColor(255, 255, 255)))
                            painter.setPen(QPen(QColor(0, 0, 0), 1))

                        painter.drawEllipse(x - 15, y - 15, 30, 30)

                        # 绘制最后一步标记
                        if self.last_move == (i, j):
                            painter.setPen(QPen(QColor(255, 0, 0), 2))
                            painter.setBrush(QBrush(Qt.NoBrush))
                            painter.drawEllipse(x - 10, y - 10, 20, 20)

                        # 绘制打劫禁入标记
                        if self.ko_point == (i, j):
                            painter.setPen(QPen(QColor(255, 0, 0), 3))
                            painter.setBrush(Qt.NoBrush)
                            painter.drawEllipse(x - 12, y - 12, 24, 24)

    def mousePressEvent(self, event):
        """处理鼠标点击事件"""
        if event.button() == Qt.LeftButton:
            # 计算点击的棋盘位置
            x = (event.x() - 20 + self.cell_size // 2) // self.cell_size
            y = (event.y() - 20 + self.cell_size // 2) // self.cell_size

            if 0 <= x < self.board_size and 0 <= y < self.board_size:
                # 发送点击信号
                self.clicked.emit(y, x)  # 注意：参数顺序为(row, col)


class GoView(QWidget):
    """围棋游戏主界面"""

    def __init__(self, board_size=9, viewmodel=None):
        super().__init__()
        self.board_size = board_size
        self.viewmodel = viewmodel
        self.init_ui()

    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("9x9围棋双人对战")
        self.setFixedSize(600, 700)

        # 主布局
        main_layout = QVBoxLayout()

        # 标题
        title_label = QLabel("9x9围棋双人对战")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("SimHei", 16, QFont.Bold))
        main_layout.addWidget(title_label)

        # 信息面板
        info_layout = QHBoxLayout()

        # 当前玩家显示
        self.player_label = QLabel("当前玩家：黑方")
        self.player_label.setFont(QFont("SimHei", 12))
        info_layout.addWidget(self.player_label)

        # 被吃子数显示
        self.captured_label = QLabel("黑方被吃：0  白方被吃：0")
        self.captured_label.setFont(QFont("SimHei", 10))
        info_layout.addWidget(self.captured_label)

        info_layout.addStretch()
        main_layout.addLayout(info_layout)

        # 棋盘
        self.board_widget = GoBoardWidget(self.board_size)
        main_layout.addWidget(self.board_widget)

        # 按钮面板
        button_layout = QHBoxLayout()

        self.pass_button = QPushButton("Pass")
        self.pass_button.setFont(QFont("SimHei", 12))
        self.pass_button.setMinimumWidth(100)
        button_layout.addWidget(self.pass_button)

        self.restart_button = QPushButton("重新开始")
        self.restart_button.setFont(QFont("SimHei", 12))
        self.restart_button.setMinimumWidth(100)
        button_layout.addWidget(self.restart_button)

        button_layout.addStretch()
        main_layout.addLayout(button_layout)

        # 消息标签
        self.message_label = QLabel("")
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setFont(QFont("SimHei", 10))
        main_layout.addWidget(self.message_label)

        self.setLayout(main_layout)

    def update_board(self, board):
        """更新棋盘显示"""
        self.board_widget.set_board_state(board)

    def update_player(self, player):
        """更新当前玩家显示"""
        player_name = "黑方" if player == 1 else "白方"
        self.player_label.setText(f"当前玩家：{player_name}")

    def update_captured_count(self, black_captured, white_captured):
        """更新被吃子数显示"""
        self.captured_label.setText(f"黑方被吃：{black_captured}  白方被吃：{white_captured}")

    def update_last_move(self, last_move):
        """更新最后一步标记"""
        self.board_widget.set_last_move(last_move)

    def update_ko_point(self, ko_point):
        """更新打劫禁入标记"""
        self.board_widget.set_ko_point(ko_point)

    def show_message(self, message):
        """显示消息"""
        self.message_label.setText(message)

    def show_game_over(self, black_score, white_score):
        """显示游戏结束"""
        winner = "黑方" if black_score > white_score else ("白方" if white_score > black_score else "平局")
        message = f"游戏结束！\n黑方：{black_score}分\n白方：{white_score}分\n\n{winner}获胜！"

        reply = QMessageBox.information(self, "游戏结束", message, QMessageBox.Ok)
        if reply == QMessageBox.Ok:
            self.restart_button.click()

    def connect_signals(self):
        """连接ViewModel信号"""
        # 棋盘点击信号
        self.board_widget.clicked.connect(self.viewmodel.on_cell_clicked)

        # 按钮信号
        self.pass_button.clicked.connect(self.viewmodel.on_pass_clicked)
        self.restart_button.clicked.connect(self.viewmodel.on_restart_clicked)

        # ViewModel信号连接到槽函数
        self.viewmodel.board_updated_signal.connect(self.on_board_updated)
        self.viewmodel.player_changed_signal.connect(self.on_player_changed)
        self.viewmodel.game_over_signal.connect(self.on_game_over)
        self.viewmodel.message_signal.connect(self.on_message)

    def on_board_updated(self):
        """棋盘更新处理"""
        self.update_board(self.viewmodel.get_board_state())
        self.update_last_move(self.viewmodel.get_last_move())
        self.update_ko_point(self.viewmodel.get_ko_point())

    def on_player_changed(self, player):
        """玩家切换处理"""
        self.update_player(player)
        self.update_captured_count(
            self.viewmodel.get_captured_count(1),
            self.viewmodel.get_captured_count(2)
        )

    def on_game_over(self, game_over, black_score, white_score):
        """游戏结束处理"""
        if game_over:
            self.show_game_over(black_score, white_score)

    def on_message(self, message):
        """消息显示处理"""
        self.show_message(message)


if __name__ == "__main__":
    app = QApplication([])
    view = GoView()
    view.show()
    app.exec_()