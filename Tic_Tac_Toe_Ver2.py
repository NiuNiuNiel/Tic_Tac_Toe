from tkinter import *
from copy import deepcopy

class TicTacToe():

    def __init__(self, user_symbol = "O", search_method = "FIFO"):
        self.O = "⭕"
        self.X = "❌"
        self.user_symbol = getattr(self, user_symbol)
        self.AI_symbol = self.O if user_symbol == self.X else self.X
        self.current_move = self.user_symbol
        self.Tic_Tac_Toe_GUI = Tk()
        self.button_list = []
        self.search_method = search_method
        self.map = [[None for _ in range(3)] for _ in range(3)]

        for row in range(0, 3):
            buffer_list = []
            for column in range(0,3):
                button = Button(height=5, width=11)
                button.config(command=lambda func=button: self.user_move(func))
                button.grid(column=column, row= row)
                buffer_list.append(button)
            self.button_list.append(buffer_list)

        self.Tic_Tac_Toe_GUI.mainloop()

    def user_move(self,button):
        if self.current_move == self.user_symbol:
            button.config(text=self.current_move, font=500, height=3, width=7, state="disabled")
            info_dic = button.grid_info()
            self.map[info_dic["row"]][info_dic["column"]] = self.current_move
            if self.check_win(self.map, self.current_move) == "user":
                print("User Wins")
                self.disable_board()
                return

            self.current_move = self.AI_symbol
            self.AI_move()
        else:
            print("AI's turn!")

    def find_moves(self, state, move):
        actions = []
        for row in range(3):
            for column in range(3):
                if state[row][column] == None:
                    action = deepcopy(state)
                    action[row][column] = move
                    actions.append((action,(column,row)))
        return actions

    def AI_make_move(self, root_node):
        self.button_list[root_node.action_coordinate[1]][root_node.action_coordinate[0]].config(text=self.AI_symbol,
                                                                                              font=500, height=3,
                                                                                              width=7, state="disabled")
        self.map = root_node.action
        if self.check_win(self.map, self.current_move) == "AI":
            print("AI Wins")
            self.disable_board()
            return True

        self.current_move = self.user_symbol
        return False

    def AI_move(self):
        root_nodes = []

        for move, move_coordinate in self.find_moves(self.map, self.AI_symbol):
            root_node = Root_Node(self.map, move, self.user_symbol, move_coordinate)
            if self.check_win(move, self.AI_symbol) == "AI":
                self.AI_make_move(root_node)
                return
            root_nodes.append(root_node)

        for move, move_coordinate in self.find_moves(self.map, self.user_symbol):
            if self.check_win(move, self.user_symbol) == "user":
                for ai_node in root_nodes:
                    if ai_node.action_coordinate == move_coordinate:
                        self.AI_make_move(ai_node)
                        return

        if len(root_nodes) == 0:
            print("Draw!")
            return

        for root_node in root_nodes:
            frontier_class = Stack_Frontier()
            explored_states = []

            for move, move_coordinate in self.find_moves(root_node.action, root_node.next_turn):
                frontier_class.add_node(Child_Node(root_node.action, move, self.AI_symbol, root_node))

            while True:
                if frontier_class.check_empty():
                    print(f"Explored States({root_node.action}):",len(explored_states), "Min Max Value:", root_node.min_max_value)
                    break

                child_node = getattr(frontier_class, self.search_method)()
                explored_states.append(child_node.action)

                result = self.check_win(child_node.action, self.AI_symbol if child_node.next_turn == self.user_symbol else self.user_symbol)

                if result == "user":
                    child_node.root_node.min_max_value -= 1
                    continue
                elif result == "AI":
                    child_node.root_node.min_max_value += 1
                    continue

                for move, move_coordinate in self.find_moves(child_node.action, child_node.next_turn):
                    if move in explored_states:
                        continue

                    frontier_class.add_node(Child_Node(child_node.action, move, self.AI_symbol if child_node.next_turn == self.user_symbol else self.user_symbol, root_node))

        max_node = max(root_nodes, key = lambda mm_val : mm_val.min_max_value)
        if self.AI_make_move(max_node):
            return
        print("\n")


    def disable_board(self):
        for row in self.button_list:
            for button in row:
                button.config(state = "disabled")

    def check_win(self, check_state, turn):
        win_condition = [turn for _ in range(3)]
        if win_condition in check_state + [[check_state[row][col] for row in range(3)] for col in range(3)] + [[check_state[_][_] for _ in range(3)], [check_state[_][2-_] for _ in range(3)]]:
            return "AI" if turn == self.AI_symbol else "user"

        for row in check_state:
            if None in row:
                return None

        return "draw"


class Node():
    def __init__(self, state, action, next_turn):
        self.state = state
        self.action = action
        self.next_turn = next_turn

class Root_Node(Node):
    def __init__(self, state, action, next_turn, action_coordinate):
        super().__init__(state, action, next_turn)
        self.min_max_value = 0
        self.action_coordinate = action_coordinate

class Child_Node(Node):
    def __init__(self, state, action, next_turn, root_node):
        super().__init__(state, action, next_turn)
        self.root_node = root_node


class Stack_Frontier():
    def __init__(self):
        self.frontier = []

    def add_node(self,node):
        self.frontier.append(node)

    def FIFO(self):
        return self.frontier.pop(0)

    def LIFO(self):
        return self.frontier.pop(-1)

    def check_empty(self):
        return len(self.frontier) == 0

game = TicTacToe("O")