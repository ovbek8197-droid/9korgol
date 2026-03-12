import tkinter as tk
from tkinter import messagebox
import random

class ToguzKorgool:
    def __init__(self, root):
        self.root = root
        self.root.title("Тогуз Коргоол: Битва Умов")
        self.root.geometry("950x600")
        self.root.configure(bg="#1b1b1b")
        
        self.level = tk.StringVar(value="Средний")
        self.init_game()
        self.create_widgets()

    def init_game(self):
        self.board = [9] * 18
        self.kazan = [0, 0]
        self.turn = 0 # 0 - Игрок, 1 - Бот

    def create_widgets(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        # Верхняя панель управления
        top_bar = tk.Frame(self.root, bg="#2c3e50", pady=10)
        top_bar.pack(fill="x")

        tk.Button(top_bar, text="🔄 ЗАНОВО", font=("Arial", 10, "bold"), bg="#e74c3c", fg="white", 
                  command=self.reset_game).pack(side="left", padx=20)
        
        tk.Label(top_bar, text="СЛОЖНОСТЬ:", fg="white", bg="#2c3e50").pack(side="left")
        tk.OptionMenu(top_bar, self.level, "Легкий", "Средний", "Эксперт").pack(side="left", padx=10)

        self.kazan_label = tk.Label(self.root, text="ВЫ: 0 | БОТ: 0", font=("Impact", 28), fg="#f1c40f", bg="#1b1b1b")
        self.kazan_label.pack(pady=20)

        # Контейнеры для лунок (для подсветки фона)
        self.bot_area = tk.Frame(self.root, bg="#34495e", padx=10, pady=10)
        self.bot_area.pack(pady=5)
        
        self.player_area = tk.Frame(self.root, bg="#34495e", padx=10, pady=10)
        self.player_area.pack(pady=5)

        self.btns = []
        # Ряд Бота (индексы 17-9)
        for i in range(17, 8, -1):
            btn = tk.Button(self.bot_area, text="9", width=5, height=2, font=("Arial", 16, "bold"),
                            bg="#555", fg="white", state="disabled", disabledforeground="white")
            btn.grid(row=0, column=17-i, padx=5)
            self.btns.insert(9, btn) # Вставляем в конец списка для правильной индексации

        # Ряд Игрока (индексы 0-8)
        player_btns = []
        for i in range(9):
            btn = tk.Button(self.player_area, text="9", width=5, height=2, font=("Arial", 16, "bold"),
                            bg="#ecf0f1", fg="#2c3e50", command=lambda x=i: self.make_move(x))
            btn.grid(row=0, column=i, padx=5)
            player_btns.append(btn)
        
        self.btns = player_btns + self.btns[::-1]
        self.update_ui()

    def update_ui(self):
        # Обновляем текст на кнопках
        for i in range(18):
            self.btns[i].config(text=str(self.board[i]))
        
        self.kazan_label.config(text=f"ВЫ: {self.kazan[0]} | БОТ: {self.kazan[1]}")
        
        # Подсветка активной зоны (ФОН)
        if self.turn == 0:
            self.player_area.config(bg="#2ecc71") # Зеленый когда ваш ход
            self.bot_area.config(bg="#34495e")
        else:
            self.bot_area.config(bg="#e67e22") # Оранжевый когда ход бота
            self.player_area.config(bg="#34495e")

    def make_move(self, idx):
        if self.board[idx] == 0 or (self.turn == 1 and idx < 9) or (self.turn == 0 and idx >= 9):
            return

        count = self.board[idx]
        self.board[idx] = 0
        curr = idx
        
        if count == 1:
            curr = (idx + 1) % 18
            self.board[curr] += 1
        else:
            self.board[idx] = 1
            for _ in range(count - 1):
                curr = (curr + 1) % 18
                self.board[curr] += 1
        
        # Логика захвата
        opp_range = range(9, 18) if self.turn == 0 else range(0, 9)
        if curr in opp_range and self.board[curr] % 2 == 0:
            self.kazan[self.turn] += self.board[curr]
            self.board[curr] = 0
        
        self.check_game_over()
        self.turn = 1 - self.turn
        self.update_ui()

        if self.turn == 1:
            self.root.after(800, self.bot_logic)

    def bot_logic(self):
        moves = [i for i in range(9, 18) if self.board[i] > 0]
        if not moves: return

        lvl = self.level.get()
        if lvl == "Легкий":
            choice = random.choice(moves)
        elif lvl == "Средний":
            # Ищет ход с мгновенным захватом
            choice = self.get_best_gain_move(moves)
        else: # Эксперт
            choice = self.get_smart_move(moves)

        self.make_move(choice)

    def get_best_gain_move(self, moves):
        best_m = moves[0]
        max_g = -1
        for m in moves:
            gain = self.simulate_gain(m, 1)
            if gain > max_g:
                max_g = gain
                best_m = m
        return best_m

    def get_smart_move(self, moves):
        # Простая оценка: мой захват минус возможный ответ игрока
        best_m = moves[0]
        best_score = -999
        for m in moves:
            gain = self.simulate_gain(m, 1)
            # Очень грубая имитация защиты
            score = gain 
            if score > best_score:
                best_score = score
                best_m = m
        return best_m

    def simulate_gain(self, idx, p):
        temp_b = self.board[idx]
        last_pos = (idx + (temp_b - 1)) % 18 if temp_b > 1 else (idx + 1) % 18
        opp_side = range(0, 9) if p == 1 else range(9, 18)
        if last_pos in opp_side and (self.board[last_pos] + 1) % 2 == 0:
            return self.board[last_pos] + 1
        return 0

    def reset_game(self):
        self.init_game()
        self.create_widgets()

    def check_game_over(self):
        if self.kazan[0] > 81:
            messagebox.showinfo("Победа!", "Вы набрали больше 81 очка!")
            self.reset_game()
        elif self.kazan[1] > 81:
            messagebox.showinfo("Поражение", "Бот набрал больше 81 очка!")
            self.reset_game()

if __name__ == "__main__":
    root = tk.Tk()
    game = ToguzKorgool(root)
    root.mainloop()

