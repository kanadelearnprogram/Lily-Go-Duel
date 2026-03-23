"""
围棋游戏主程序
组装MVVM架构并启动PyQt5应用程序
"""

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from viewmodel import GoViewModel
from view import GoView


def main():
    """主函数"""
    # 创建QApplication实例
    app = QApplication([])

    # 设置应用程序样式
    app.setStyle('Fusion')

    # 创建ViewModel
    viewmodel = GoViewModel(board_size=9)

    # 创建View
    view = GoView(board_size=9, viewmodel=viewmodel)

    # 连接ViewModel和View
    view.connect_signals()

    # 初始化界面显示
    view.update_board(viewmodel.get_board_state())
    view.update_player(viewmodel.get_current_player())
    view.update_captured_count(
        viewmodel.get_captured_count(1),
        viewmodel.get_captured_count(2)
    )

    # 显示窗口
    view.show()

    # 运行应用程序
    return app.exec_()


if __name__ == "__main__":
    main()