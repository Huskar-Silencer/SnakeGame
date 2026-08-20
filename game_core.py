import random


class SnakeGame:
    DEFAULT_GRID_SIZE = 16
    DEFAULT_RANDOM_FOOD_TRY_COUNT = 3
    GAME_STATUS = ["playing", "game_over"]
    DIRECTION_NAME_LIST = ["up", "right", "down", "left"]
    DIRECTION_VALUE_MAP = {
        "up": (0, -1),
        "right": (1, 0),
        "down": (0, 1),
        "left": (-1, 0),
    }

    def move_snake(self, move_direction: str):
        if move_direction not in SnakeGame.DIRECTION_NAME_LIST:
            raise ValueError("Invalid direction")
        if self._game_status != SnakeGame.GAME_STATUS[0]:
            return

        new_head = self._generate_next_snake_head(move_direction)
        need_append = self._check_need_append(new_head)
        self._move_snake_body(new_head, need_append)

        if not self._check_head_limit():
            self._game_status = SnakeGame.GAME_STATUS[1]
            return

        if need_append:
            self._generate_new_food()

    def reset_game(self):
        self._snake_body_list = [(0, 0), (1, 0)]
        self._current_direction = SnakeGame.DIRECTION_NAME_LIST[1]
        self._food_position = None
        self._game_status = SnakeGame.GAME_STATUS[0]
        self._generate_new_food()

    def __init__(
        self, row_count: int = DEFAULT_GRID_SIZE, col_count: int = DEFAULT_GRID_SIZE
    ):
        self._row_count = row_count
        self._col_count = col_count
        self._snake_body_list: list[tuple[int, int]] = [(0, 0), (1, 0)]
        self._current_direction: str = SnakeGame.DIRECTION_NAME_LIST[1]
        self._food_position: tuple[int, int] | None = None
        self._game_status = SnakeGame.GAME_STATUS[0]
        self._generate_new_food()

    def _check_need_append(self, head_position: tuple[int, int]):
        return (
            self._food_position is not None
            and head_position[0] == self._food_position[0]
            and head_position[1] == self._food_position[1]
        )

    def _check_head_limit(self):
        current_head = self._snake_body_list[0]
        return (
            0 <= current_head[0] < self._row_count
            and 0 <= current_head[1] < self._col_count
            and current_head not in self._snake_body_list[1:]
        )

    def _generate_next_snake_head(self, move_direction: str):
        if move_direction == SnakeGame.DIRECTION_NAME_LIST[0]:
            if (
                self._current_direction == SnakeGame.DIRECTION_NAME_LIST[1]
                or self._current_direction == SnakeGame.DIRECTION_NAME_LIST[3]
            ):
                new_direction_value = SnakeGame.DIRECTION_VALUE_MAP[move_direction]
                self._current_direction = move_direction
            else:
                new_direction_value = SnakeGame.DIRECTION_VALUE_MAP[
                    self._current_direction
                ]
        elif move_direction == SnakeGame.DIRECTION_NAME_LIST[1]:
            if (
                self._current_direction == SnakeGame.DIRECTION_NAME_LIST[0]
                or self._current_direction == SnakeGame.DIRECTION_NAME_LIST[2]
            ):
                new_direction_value = SnakeGame.DIRECTION_VALUE_MAP[move_direction]
                self._current_direction = move_direction
            else:
                new_direction_value = SnakeGame.DIRECTION_VALUE_MAP[
                    self._current_direction
                ]
        elif move_direction == SnakeGame.DIRECTION_NAME_LIST[2]:
            if (
                self._current_direction == SnakeGame.DIRECTION_NAME_LIST[1]
                or self._current_direction == SnakeGame.DIRECTION_NAME_LIST[3]
            ):
                new_direction_value = SnakeGame.DIRECTION_VALUE_MAP[move_direction]
                self._current_direction = move_direction
            else:
                new_direction_value = SnakeGame.DIRECTION_VALUE_MAP[
                    self._current_direction
                ]
        else:
            if (
                self._current_direction == SnakeGame.DIRECTION_NAME_LIST[0]
                or self._current_direction == SnakeGame.DIRECTION_NAME_LIST[2]
            ):
                new_direction_value = SnakeGame.DIRECTION_VALUE_MAP[move_direction]
                self._current_direction = move_direction
            else:
                new_direction_value = SnakeGame.DIRECTION_VALUE_MAP[
                    self._current_direction
                ]

        current_head = self._snake_body_list[0]
        return (
            current_head[0] + new_direction_value[0],
            current_head[1] + new_direction_value[1],
        )

    def _move_snake_body(self, new_head: tuple[int, int], need_append: bool):
        last_item = self._snake_body_list[-1]
        for i in range(len(self._snake_body_list) - 1, 0, -1):
            self._snake_body_list[i] = self._snake_body_list[i - 1]
        self._snake_body_list[0] = new_head
        if need_append:
            self._snake_body_list.append(last_item)

    def _generate_new_food(self):
        for i in range(SnakeGame.DEFAULT_RANDOM_FOOD_TRY_COUNT):
            r = random.randint(0, self._row_count - 1)
            c = random.randint(0, self._col_count - 1)
            if (r, c) not in self._snake_body_list:
                self._food_position = (r, c)
                return

        free_cell_list = []
        snake_body_set = set(self._snake_body_list)
        for r in range(self._row_count):
            for c in range(self._col_count):
                if (r, c) in snake_body_set:
                    continue
                free_cell_list.append((r, c))
        self._food_position = random.choice(free_cell_list)
