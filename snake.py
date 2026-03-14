class Snake:
    DIRECTIONS = {
        'UP': (0, -1),
        'DOWN': (0, 1),
        'LEFT': (-1, 0),
        'RIGHT': (1, 0)
    }

    def __init__(self, start_pos=(10, 10)):
        self.body = [start_pos, (start_pos[0] - 1, start_pos[1]), (start_pos[0] - 2, start_pos[1])]
        self.direction = 'RIGHT'
        self.next_direction = 'RIGHT'

    def change_direction(self, new_dir):
        """防止180度掉头"""
        opposites = {
            'UP': 'DOWN',
            'DOWN': 'UP',
            'LEFT': 'RIGHT',
            'RIGHT': 'LEFT'
        }
        if opposites.get(new_dir) != self.direction:
            self.next_direction = new_dir

    def move(self):
        """按方向前进一步"""
        self.direction = self.next_direction
        head_x, head_y = self.body[0]
        dx, dy = self.DIRECTIONS[self.direction]
        new_head = (head_x + dx, head_y + dy)
        self.body.insert(0, new_head)
        return new_head

    def grow(self):
        """增长一节（不删除尾部）"""
        pass

    def shrink(self):
        """删除尾部（用于正常移动）"""
        self.body.pop()

    def check_collision(self, grid_width, grid_height):
        """撞墙或撞身检测"""
        head_x, head_y = self.body[0]

        # 撞墙检测
        if head_x < 0 or head_x >= grid_width or head_y < 0 or head_y >= grid_height:
            return True

        # 撞身检测
        if self.body[0] in self.body[1:]:
            return True

        return False

    def get_head(self):
        return self.body[0]
