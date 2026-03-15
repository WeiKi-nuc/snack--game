import curses
import time
from snake import Snake
from food import Food


class Game:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.height = 20
        self.width = 40
        self.snake = Snake(start_pos=(self.width // 2, self.height // 2))
        self.food = Food(self.width, self.height)
        self.score = 0
        self.running = False
        self.paused = False
        self.game_over_flag = False
        self.base_speed = 0.15
        self.speed = self.base_speed
        self.foods_eaten = 0

        # 初始化食物位置
        self.food.respawn(self.snake.body)

        # 设置curses
        curses.curs_set(0)
        self.stdscr.nodelay(1)
        self.stdscr.timeout(50)

    def _check_terminal_size(self):
        """检查终端是否足够大"""
        max_y, max_x = self.stdscr.getmaxyx()
        required_height = self.height + 5
        required_width = self.width + 15
        return max_y >= required_height and max_x >= required_width

    def handle_input(self, key):
        """处理键盘输入"""
        if key == ord(' '):
            self.pause()
            return

        if not self.paused and not self.game_over_flag:
            if key == curses.KEY_UP or key == ord('w') or key == ord('W'):
                self.snake.change_direction('UP')
            elif key == curses.KEY_DOWN or key == ord('s') or key == ord('S'):
                self.snake.change_direction('DOWN')
            elif key == curses.KEY_LEFT or key == ord('a') or key == ord('A'):
                self.snake.change_direction('LEFT')
            elif key == curses.KEY_RIGHT or key == ord('d') or key == ord('D'):
                self.snake.change_direction('RIGHT')

    def update(self):
        """游戏主循环更新"""
        if self.paused or self.game_over_flag:
            return

        # 移动蛇
        new_head = self.snake.move()

        # 检测是否吃到食物
        if new_head == self.food.position:
            self.snake.grow()  # 增长
            self.score += 10
            self.foods_eaten += 1
            self.food.respawn(self.snake.body)

            # 每吃5个食物加速
            if self.foods_eaten % 5 == 0:
                self.speed = max(0.05, self.speed * 0.9)
        else:
            self.snake.shrink()  # 正常移动，删除尾部

        # 检测碰撞
        if self.snake.check_collision(self.width, self.height):
            self.game_over()

    def _safe_addstr(self, y, x, string):
        """安全地绘制字符串，避免超出屏幕边界"""
        try:
            max_y, max_x = self.stdscr.getmaxyx()
            if 0 <= y < max_y and 0 <= x < max_x:
                if x + len(string) > max_x:
                    string = string[:max_x - x]
                self.stdscr.addstr(y, x, string)
        except curses.error:
            pass

    def draw(self):
        """绘制游戏画面"""
        self.stdscr.clear()

        # 检查终端大小
        if not self._check_terminal_size():
            max_y, max_x = self.stdscr.getmaxyx()
            msg = f"终端太小! 需要至少 {self.width + 15}x{self.height + 5}, 当前 {max_x}x{max_y}"
            self._safe_addstr(max_y // 2, max(0, (max_x - len(msg)) // 2), msg)
            self._safe_addstr(max_y // 2 + 1, max(0, (max_x - 20) // 2), "请调整窗口大小")
            self.stdscr.refresh()
            return

        # 绘制边框
        for x in range(self.width + 2):
            self._safe_addstr(0, x, '#')
            self._safe_addstr(self.height + 1, x, '#')
        for y in range(self.height + 2):
            self._safe_addstr(y, 0, '#')
            self._safe_addstr(y, self.width + 1, '#')

        # 绘制蛇
        for i, segment in enumerate(self.snake.body):
            x, y = segment
            if i == 0:
                self._safe_addstr(y + 1, x + 1, '@')  # 蛇头
            else:
                self._safe_addstr(y + 1, x + 1, 'o')  # 蛇身

        # 绘制食物
        fx, fy = self.food.position
        self._safe_addstr(fy + 1, fx + 1, '*')

        # 绘制分数
        self._safe_addstr(0, self.width + 5, f'分数: {self.score}')
        self._safe_addstr(1, self.width + 5, f'速度: {int(1/self.speed)}')
        self._safe_addstr(2, self.width + 5, f'食物: {self.foods_eaten}')

        # 绘制暂停提示
        if self.paused:
            self._safe_addstr(self.height // 2, self.width // 2 - 3, '已暂停')

        # 绘制游戏结束提示
        if self.game_over_flag:
            self._safe_addstr(self.height // 2, self.width // 2 - 4, '游戏结束!')
            self._safe_addstr(self.height // 2 + 1, self.width // 2 - 8, f'最终分数: {self.score}')
            self._safe_addstr(self.height // 2 + 2, self.width // 2 - 10, '按 R 重新开始')
            self._safe_addstr(self.height // 2 + 3, self.width // 2 - 8, '按 Q 退出')

        self.stdscr.refresh()

    def start(self):
        """开始游戏"""
        self.running = True
        last_update = time.time()

        while self.running:
            key = self.stdscr.getch()

            # 处理游戏结束后的按键
            if self.game_over_flag:
                if key == ord('r') or key == ord('R'):
                    self.reset()
                    last_update = time.time()
                    continue
                elif key == ord('q') or key == ord('Q'):
                    break

            self.handle_input(key)

            # 按速度更新游戏
            current_time = time.time()
            if current_time - last_update >= self.speed:
                self.update()
                last_update = current_time

            self.draw()

    def pause(self):
        """暂停/继续游戏"""
        if not self.game_over_flag:
            self.paused = not self.paused

    def game_over(self):
        """游戏结束"""
        self.game_over_flag = True

    def reset(self):
        """重置游戏"""
        self.snake = Snake(start_pos=(self.width // 2, self.height // 2))
        self.food = Food(self.width, self.height)
        self.food.respawn(self.snake.body)
        self.score = 0
        self.paused = False
        self.game_over_flag = False
        self.speed = self.base_speed
        self.foods_eaten = 0
