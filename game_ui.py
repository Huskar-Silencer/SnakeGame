import sys
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QColor, QFont, QPen
from game_core import SnakeGame


class GameWidget(QFrame):
    """游戏显示区域"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.game = SnakeGame()
        self.cell_size = 30  # 每个格子的大小
        self.setFixedSize(
            self.game._col_count * self.cell_size,
            self.game._row_count * self.cell_size,
        )
        self.setStyleSheet("background-color: #2c3e50; border: 2px solid #34495e;")
        self.game_started = False  # 游戏是否已开始

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # 绘制网格背景
        pen = QPen(QColor(52, 73, 94))
        pen.setWidth(1)
        painter.setPen(pen)

        for r in range(self.game._row_count + 1):
            painter.drawLine(
                0,
                r * self.cell_size,
                self.game._col_count * self.cell_size,
                r * self.cell_size,
            )

        for c in range(self.game._col_count + 1):
            painter.drawLine(
                c * self.cell_size,
                0,
                c * self.cell_size,
                self.game._row_count * self.cell_size,
            )

        # 绘制蛇
        for i, (x, y) in enumerate(self.game._snake_body_list):
            if i == 0:
                # 蛇头用更亮的颜色
                painter.setBrush(QColor(46, 204, 113))
            else:
                # 蛇身
                painter.setBrush(QColor(39, 174, 96))

            painter.drawRect(
                x * self.cell_size + 1,
                y * self.cell_size + 1,
                self.cell_size - 2,
                self.cell_size - 2,
            )

        # 绘制食物
        if self.game._food_position:
            fx, fy = self.game._food_position
            painter.setBrush(QColor(231, 76, 60))
            painter.drawEllipse(
                fx * self.cell_size + 2,
                fy * self.cell_size + 2,
                self.cell_size - 4,
                self.cell_size - 4,
            )

        # 游戏结束时显示提示
        if self.game._game_status == "game_over":
            painter.setBrush(QColor(0, 0, 0, 150))
            painter.drawRect(self.rect())

            font = QFont("Arial", 24, QFont.Bold)
            painter.setFont(font)
            painter.setPen(QColor(255, 255, 255))
            text = "Game Over!"
            text_rect = painter.boundingRect(self.rect(), Qt.AlignCenter, text)
            painter.drawText(text_rect, Qt.AlignCenter, text)
        
        # 游戏未开始时显示提示
        elif not self.game_started:
            painter.setBrush(QColor(0, 0, 0, 100))
            painter.drawRect(self.rect())

            font = QFont("Arial", 28, QFont.Bold)
            painter.setFont(font)
            painter.setPen(QColor(255, 255, 255))
            text = "Click Start to Play!"
            text_rect = painter.boundingRect(self.rect(), Qt.AlignCenter, text)
            painter.drawText(text_rect, Qt.AlignCenter, text)

    def reset_game(self):
        self.game.reset_game()
        self.update()

    def move_snake(self, direction):
        self.game.move_snake(direction)
        self.update()

    def get_game_status(self):
        return self.game._game_status

    def get_score(self):
        return len(self.game._snake_body_list) - 2


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Snake Game")
        self.setFixedSize(600, 700)

        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)

        # 标题
        title_label = QLabel("Snake Game")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Arial", 20, QFont.Bold))
        title_label.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        layout.addWidget(title_label)

        # 分数显示
        self.score_label = QLabel("Score: 0")
        self.score_label.setAlignment(Qt.AlignCenter)
        self.score_label.setFont(QFont("Arial", 14))
        self.score_label.setStyleSheet("color: #34495e;")
        layout.addWidget(self.score_label)

        # 游戏状态显示
        self.status_label = QLabel("Status: Playing")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setFont(QFont("Arial", 12))
        self.status_label.setStyleSheet("color: #7f8c8d;")
        layout.addWidget(self.status_label)

        # 游戏区域
        self.game_widget = GameWidget()
        layout.addWidget(self.game_widget, alignment=Qt.AlignCenter)

        # 添加间距，让按钮不顶着网格
        layout.addSpacing(20)

        # 控制按钮布局（居中）
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.addStretch()  # 左侧弹性空间

        # 开始按钮
        self.start_btn = QPushButton("Start Game")
        self.start_btn.setFont(QFont("Arial", 12, QFont.Bold))
        self.start_btn.setFixedWidth(120)
        self.start_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #27ae60;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton:pressed {
                background-color: #1e8449;
            }
            """
        )
        self.start_btn.clicked.connect(self.start_game)
        button_layout.addWidget(self.start_btn)

        # 暂停/继续按钮（初始隐藏）
        self.pause_btn = QPushButton("Pause")
        self.pause_btn.setFont(QFont("Arial", 11))
        self.pause_btn.setFixedWidth(100)  # 固定宽度，缩短按钮
        self.pause_btn.setVisible(False)  # 初始隐藏
        self.pause_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #f39c12;
                color: white;
                padding: 8px 15px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #e67e22;
            }
            QPushButton:pressed {
                background-color: #d68910;
            }
            """
        )
        self.pause_btn.clicked.connect(self.toggle_pause)
        button_layout.addWidget(self.pause_btn)

        # 重置按钮（初始隐藏）
        reset_btn = QPushButton("Restart")
        reset_btn.setFont(QFont("Arial", 11))
        reset_btn.setFixedWidth(100)  # 固定宽度，缩短按钮
        reset_btn.setVisible(False)  # 初始隐藏
        reset_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 8px 15px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
            """
        )
        reset_btn.clicked.connect(self.reset_game)
        button_layout.addWidget(reset_btn)

        button_layout.addStretch()  # 右侧弹性空间
        layout.addLayout(button_layout)

        # 操作说明
        help_label = QLabel("Use Arrow Keys ↑ ↓ ← → or WASD to control the snake")
        help_label.setAlignment(Qt.AlignCenter)
        help_label.setFont(QFont("Arial", 10))
        help_label.setStyleSheet("color: #95a5a6; margin-top: 10px;")
        layout.addWidget(help_label)

        # 设置定时器用于自动移动
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_game)
        # 注意：开始时不启动定时器，等待用户点击开始按钮

        # 记录用户输入的方向
        self.user_input_direction = None
        
        # 暂停状态
        self.is_paused = False
        
        # 游戏是否已开始
        self.game_started = False

        # 初始化游戏（但不启动）
        self.game_widget.reset_game()
        self.update_ui()

    def keyPressEvent(self, event):
        key = event.key()

        # 如果游戏未开始，不响应方向键
        if not self.game_started:
            return

        # 方向键和WASD映射
        direction_map = {
            Qt.Key_Up: "up",
            Qt.Key_W: "up",
            Qt.Key_Down: "down",
            Qt.Key_S: "down",
            Qt.Key_Left: "left",
            Qt.Key_A: "left",
            Qt.Key_Right: "right",
            Qt.Key_D: "right",
        }

        if key in direction_map:
            direction = direction_map[key]
            if self.game_widget.get_game_status() == "playing" and not self.is_paused:
                # 记录用户输入的方向（覆盖之前的输入，只保留最后一次）
                self.user_input_direction = direction

    def update_game(self):
        """定时更新游戏状态（模拟用户输入）"""
        if self.game_widget.get_game_status() == "playing" and not self.is_paused:
            # 如果用户有输入，使用用户输入的方向；否则使用当前方向
            if self.user_input_direction:
                direction = self.user_input_direction
                self.user_input_direction = None  # 清除用户输入
            else:
                # 没有用户输入，使用当前方向
                direction = self.game_widget.game._current_direction
            
            # 模拟用户输入调用 move_snake
            self.game_widget.move_snake(direction)
            self.update_ui()

    def update_ui(self):
        """Update UI display"""
        score = self.game_widget.get_score()
        self.score_label.setText(f"Score: {score}")

        if not self.game_started:
            self.status_label.setText("Status: Ready to Start")
            self.status_label.setStyleSheet("color: #3498db;")
        else:
            status = self.game_widget.get_game_status()
            if status == "playing":
                if self.is_paused:
                    self.status_label.setText("Status: Paused")
                    self.status_label.setStyleSheet("color: #f39c12;")
                else:
                    self.status_label.setText("Status: Playing")
                    self.status_label.setStyleSheet("color: #27ae60;")
            else:
                self.status_label.setText("Status: Game Over")
                self.status_label.setStyleSheet("color: #e74c3c;")
                self.timer.stop()

        self.game_widget.update()

    def start_game(self):
        """开始游戏"""
        self.game_started = True
        self.game_widget.game_started = True  # 更新游戏 widget 状态
        self.start_btn.setVisible(False)  # 隐藏开始按钮
        self.pause_btn.setVisible(True)   # 显示暂停按钮
        # 找到重置按钮并显示
        for widget in self.centralWidget().findChildren(QPushButton):
            if widget.text() == "Restart":
                widget.setVisible(True)
                break
        self.timer.start(200)  # 启动定时器
        self.update_ui()

    def reset_game(self):
        """重置游戏"""
        self.user_input_direction = None  # 清除用户输入
        self.is_paused = False  # 清除暂停状态
        self.pause_btn.setText("Pause")  # 重置按钮文本
        self.game_widget.reset_game()
        self.timer.start(200)
        self.update_ui()

    def toggle_pause(self):
        """切换暂停/继续状态"""
        if self.game_widget.get_game_status() != "playing":
            return
        
        self.is_paused = not self.is_paused
        if self.is_paused:
            self.pause_btn.setText("Resume")
            self.timer.stop()  # 停止定时器
        else:
            self.pause_btn.setText("Pause")
            self.timer.start(200)  # 重新启动定时器
        
        self.update_ui()


def run():
    """启动游戏"""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # 设置全局样式
    app.setStyleSheet(
        """
        QMainWindow {
            background-color: #ecf0f1;
        }
        """
    )

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    run()
