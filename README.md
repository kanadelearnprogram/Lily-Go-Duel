# 9x9围棋双人对战游戏

一个基于PyQt5和MVVM架构的9x9围棋双人对战游戏。

## 特性

- 严格遵循MVVM架构设计
- 完整的围棋规则实现
- 简洁美观的图形界面
- 支持双人对战
- 包含打劫规则
- 自动计算得分

## 运行说明

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

如果遇到权限问题，可以尝试：
```bash
pip install --user -r requirements.txt
```

### 2. 运行游戏

```bash
python main.py
```

### 3. 游戏操作

- **落子**：点击棋盘上的交叉点落子
- **Pass**：点击"Pass"按钮跳过当前回合
- **重新开始**：点击"重新开始"按钮重置游戏

### 4. 游戏规则

- 黑方先手，双方轮流落子
- 不能在已有棋子的位置落子
- 不能自杀（除非能吃掉对方棋子）
- 打劫规则：刚被提的棋子位置立即反提为打劫
- 双方连续Pass后游戏结束
- 游戏结束时自动计算双方得分

## 项目结构

```
go_game/
├── requirements.txt    # 依赖文件
├── model.py           # GoModel类（围棋规则逻辑）
├── viewmodel.py       # GoViewModel类（连接Model与View）
├── view.py            # GoView类（PyQt5界面）
└── main.py            # 程序入口
```

## MVVM架构说明

### Model层 (`model.py`)
- 负责围棋核心规则实现
- 使用9x9 NumPy数组表示棋盘
- 实现落子验证、提子、打劫等规则

### ViewModel层 (`viewmodel.py`)
- 连接Model和View
- 定义PyQt信号通知View更新
- 处理用户交互逻辑

### View层 (`view.py`)
- 负责界面展示
- 绘制9x9棋盘和棋子
- 响应ViewModel的信号更新界面

## 注意事项

- 本游戏仅支持双人对战，不包含AI
- 简化了围棋规则（如贴目等），适合快速对战
- 界面为中文显示