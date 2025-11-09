import tkinter as tk
from tkinter import ttk, messagebox

class ResistorCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Калькулятор резисторов")
        self.root.geometry("400x400")
        self.root.resizable(False, False)

        # === Цветовые таблицы ===
        self.color_to_digit = {
            "Чёрный": 0, "Коричневый": 1, "Красный": 2, "Оранжевый": 3,
            "Жёлтый": 4, "Зелёный": 5, "Синий": 6, "Фиолетовый": 7,
            "Серый": 8, "Белый": 9
        }

        self.color_to_multiplier = {
            "Чёрный": 1, "Коричневый": 10, "Красный": 100, "Оранжевый": 1000,
            "Жёлтый": 10000, "Зелёный": 100000, "Синий": 1_000_000,
            "Фиолетовый": 10_000_000, "Серый": 100_000_000, "Белый": 1_000_000_000,
            "Золотой": 0.1, "Серебряный": 0.01
        }

        self.color_to_tolerance = {
            "Коричневый": "±1%", "Красный": "±2%", "Зелёный": "±0.5%",
            "Синий": "±0.25%", "Фиолетовый": "±0.1%", "Серый": "±0.05%",
            "Золотой": "±5%", "Серебряный": "±10%", "Нет": "±20%"
        }

        self.color_to_tempco = {
            "Коричневый": "100 ppm/°C", "Красный": "50 ppm/°C",
            "Оранжевый": "15 ppm/°C", "Жёлтый": "25 ppm/°C",
            "Синий": "10 ppm/°C", "Фиолетовый": "5 ppm/°C",
            "Белый": "1 ppm/°C"
        }

        # === Единицы для других вкладок ===
        self.units = {"Ом": 1, "кОм": 1000, "МОм": 1_000_000}

        # === EIA-96 для SMD ===
        self.eia96_codes = {
            "01": 100, "02": 102, "03": 105, "04": 107, "05": 110, "06": 113,
            "07": 115, "08": 118, "09": 121, "10": 124, "11": 127, "12": 130,
            "13": 133, "14": 137, "15": 140, "16": 143, "17": 147, "18": 150,
            "19": 154, "20": 158, "21": 162, "22": 165, "23": 169, "24": 174,
            "25": 178, "26": 182, "27": 187, "28": 191, "29": 196, "30": 200,
            "31": 205, "32": 210, "33": 215, "34": 221, "35": 226, "36": 232,
            "37": 237, "38": 243, "39": 249, "40": 255, "41": 261, "42": 267,
            "43": 274, "44": 280, "45": 287, "46": 294, "47": 301, "48": 309,
            "49": 316, "50": 324, "51": 332, "52": 340, "53": 348, "54": 357,
            "55": 365, "56": 374, "57": 383, "58": 392, "59": 402, "60": 412,
            "61": 422, "62": 432, "63": 442, "64": 453, "65": 464, "66": 475,
            "67": 487, "68": 499, "69": 511, "70": 523, "71": 536, "72": 549,
            "73": 562, "74": 576, "75": 590, "76": 604, "77": 619, "78": 634,
            "79": 649, "80": 665, "81": 681, "82": 698, "83": 715, "84": 732,
            "85": 750, "86": 768, "87": 787, "88": 806, "89": 825, "90": 845,
            "91": 866, "92": 887, "93": 909, "94": 931, "95": 953, "96": 976
        }

        self.eia96_multipliers = {
            'A': 1, 'B': 10, 'C': 100, 'D': 1000, 'E': 10000, 'F': 100000,
            'X': 0.1, 'Y': 1, 'R': 0.01, 'Z': 0.001
        }

        # === Notebook (вкладки) ===
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # === Создаём вкладки ===
        self.create_parallel_tab()
        self.create_find_r2_tab()
        self.create_smd_decoder_tab()
        self.create_color_to_value_tab()

    # === 1. Общее сопротивление ===
    def create_parallel_tab(self):
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="Параллельное")

        ttk.Label(tab, text="R₁ || R₂ → R_общ", font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=3, pady=(0, 20))

        ttk.Label(tab, text="R₁:").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_r1 = ttk.Entry(tab, width=15); self.entry_r1.grid(row=1, column=1, padx=5, pady=5)
        self.combo_unit1 = ttk.Combobox(tab, values=list(self.units.keys()), state="readonly", width=6); self.combo_unit1.set("Ом"); self.combo_unit1.grid(row=1, column=2, padx=5, pady=5)

        ttk.Label(tab, text="R₂:").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_r2 = ttk.Entry(tab, width=15); self.entry_r2.grid(row=2, column=1, padx=5, pady=5)
        self.combo_unit2 = ttk.Combobox(tab, values=list(self.units.keys()), state="readonly", width=6); self.combo_unit2.set("Ом"); self.combo_unit2.grid(row=2, column=2, padx=5, pady=5)

        ttk.Button(tab, text="Рассчитать", command=self.calculate_parallel).grid(row=3, column=0, columnspan=3, pady=15)
        self.result_parallel = ttk.Label(tab, text="R_общ: —", foreground="darkgreen"); self.result_parallel.grid(row=4, column=0, columnspan=3, pady=5)

    def calculate_parallel(self):
        try:
            total_inverse = 0.0
            if r1_text := self.entry_r1.get().strip():
                r1_val = float(r1_text)
                if r1_val <= 0: raise ValueError()
                r1_unit = self.combo_unit1.get()
                total_inverse += 1 / (r1_val * self.units[r1_unit])
            if r2_text := self.entry_r2.get().strip():
                r2_val = float(r2_text)
                if r2_val <= 0: raise ValueError()
                r2_unit = self.combo_unit2.get()
                total_inverse += 1 / (r2_val * self.units[r2_unit])
            if total_inverse == 0:
                messagebox.showwarning("!", "Введите хотя бы один резистор")
                return
            R_total = 1 / total_inverse
            self.display_result(R_total, self.result_parallel)
        except:
            messagebox.showerror("Ошибка", "Введите корректные числа")

    # === 2. Найти R₂ ===
    def create_find_r2_tab(self):
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="Найти R₂")

        ttk.Label(tab, text="R₁ и R_общ → R₂", font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=3, pady=(0, 20))

        ttk.Label(tab, text="R₁:").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_find_r1 = ttk.Entry(tab, width=15); self.entry_find_r1.grid(row=1, column=1, padx=5, pady=5)
        self.combo_find_r1_unit = ttk.Combobox(tab, values=list(self.units.keys()), state="readonly", width=6); self.combo_find_r1_unit.set("Ом"); self.combo_find_r1_unit.grid(row=1, column=2, padx=5, pady=5)

        ttk.Label(tab, text="R_общ:").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_find_r_total = ttk.Entry(tab, width=15); self.entry_find_r_total.grid(row=2, column=1, padx=5, pady=5)
        self.combo_find_r_total_unit = ttk.Combobox(tab, values=list(self.units.keys()), state="readonly", width=6); self.combo_find_r_total_unit.set("Ом"); self.combo_find_r_total_unit.grid(row=2, column=2, padx=5, pady=5)

        ttk.Button(tab, text="Найти R₂", command=self.find_r2).grid(row=3, column=0, columnspan=3, pady=15)
        self.result_find_r2 = ttk.Label(tab, text="R₂: —", foreground="blue"); self.result_find_r2.grid(row=4, column=0, columnspan=3, pady=5)

    def find_r2(self):
        try:
            r1 = float(self.entry_find_r1.get()) * self.units[self.combo_find_r1_unit.get()]
            r_total = float(self.entry_find_r_total.get()) * self.units[self.combo_find_r_total_unit.get()]
            if r_total >= r1: raise ValueError("R_общ < R₁")
            R2 = (r1 * r_total) / (r1 - r_total)
            self.display_result(R2, self.result_find_r2)
        except: messagebox.showerror("Ошибка", "Проверьте ввод")

    # === 3. SMD Декодер ===
    def create_smd_decoder_tab(self):
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="SMD")

        ttk.Label(tab, text="Код → Номинал", font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 20))
        ttk.Label(tab, text="Код:").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_smd_code = ttk.Entry(tab, width=20); self.entry_smd_code.grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(tab, text="Декодировать", command=self.decode_smd).grid(row=2, column=0, columnspan=2, pady=15)
        self.result_smd = ttk.Label(tab, text="Результат: —", foreground="purple"); self.result_smd.grid(row=3, column=0, columnspan=2, pady=5)
        ttk.Label(tab, text="Примеры: 473, 4R7, 65X", foreground="gray", font=("Arial", 9)).grid(row=4, column=0, columnspan=2, pady=(10, 0))

    def decode_smd(self):
        code = self.entry_smd_code.get().strip().upper()
        if not code: return messagebox.showwarning("!", "Введите код")
        try:
            if 'R' in code:
                resistance = float(code.replace('R', '.'))
            elif code.isdigit() and len(code) == 3:
                resistance = int(code[:2]) * (10 ** int(code[2]))
            elif code.isdigit() and len(code) == 4:
                resistance = int(code[:3]) * (10 ** int(code[3]))
            elif len(code) == 3 and code[:2].isdigit() and code[2] in self.eia96_multipliers:
                base = self.eia96_codes.get(code[:2])
                if not base: raise KeyError()
                resistance = base * self.eia96_multipliers[code[2]]
            else:
                raise ValueError("Неизвестный формат")
            self.display_result(resistance, self.result_smd)
        except: messagebox.showerror("Ошибка", "Не распознано")

    # === 4. Цвета → Номинал ===
    def create_color_to_value_tab(self):
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="Цвета → Номинал")

        ttk.Label(tab, text="Цветовая маркировка", font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=4, pady=(0, 15))

        ttk.Label(tab, text="Полос:").grid(row=1, column=0, sticky="w", pady=5)
        self.band_count_var = tk.StringVar(value="4")
        band_combo = ttk.Combobox(tab, textvariable=self.band_count_var, values=["3", "4", "5", "6"], state="readonly", width=5)
        band_combo.grid(row=1, column=1, pady=5)
        band_combo.bind("<<ComboboxSelected>>", lambda e: self.update_color_inputs(tab))

        self.color_frame = ttk.Frame(tab); self.color_frame.grid(row=2, column=0, columnspan=4, pady=10)

        ttk.Button(tab, text="Рассчитать", command=self.calculate_from_colors).grid(row=3, column=0, columnspan=4, pady=10)
        self.result_color = ttk.Label(tab, text="Сопротивление: —", foreground="darkgreen"); self.result_color.grid(row=4, column=0, columnspan=4, pady=5)
        self.result_tempco = ttk.Label(tab, text="", foreground="gray"); self.result_tempco.grid(row=5, column=0, columnspan=4, pady=5)

        self.update_color_inputs(tab)

    def update_color_inputs(self, parent):
        for widget in self.color_frame.winfo_children(): widget.destroy()
        n = int(self.band_count_var.get())
        self.color_entries = []
        labels = ["1-я", "2-я", "3-я", "Множитель", "Допуск", "ТК"]
        colors = list(self.color_to_digit.keys()) + ["Золотой", "Серебряный"]
        defaults = ["Коричневый", "Чёрный", "Чёрный", "Красный", "Коричневый", "Красный"]
        for i in range(n):
            ttk.Label(self.color_frame, text=labels[i]+":").grid(row=i, column=0, sticky="w", padx=5, pady=2)
            combo = ttk.Combobox(self.color_frame, values=colors, state="readonly", width=12)
            combo.grid(row=i, column=1, padx=5, pady=2)
            combo.set(defaults[i] if i < len(defaults) else "Чёрный")
            self.color_entries.append(combo)

    def calculate_from_colors(self):
        try:
            n = int(self.band_count_var.get())
            colors = [c.get() for c in self.color_entries]
            if not all(colors): return messagebox.showwarning("!", "Заполните все цвета")

            if n == 3:
                digits = [self.color_to_digit[colors[0]], self.color_to_digit[colors[1]]]
                mult = self.color_to_multiplier[colors[2]]
                tol = "±20%"
                tempco = None
            elif n == 4:
                digits = [self.color_to_digit[colors[0]], self.color_to_digit[colors[1]]]
                mult = self.color_to_multiplier[colors[2]]
                tol = self.color_to_tolerance[colors[3]]
                tempco = None
            elif n == 5:
                digits = [self.color_to_digit[colors[0]], self.color_to_digit[colors[1]], self.color_to_digit[colors[2]]]
                mult = self.color_to_multiplier[colors[3]]
                tol = self.color_to_tolerance[colors[4]]
                tempco = None
            elif n == 6:
                digits = [self.color_to_digit[colors[0]], self.color_to_digit[colors[1]], self.color_to_digit[colors[2]]]
                mult = self.color_to_multiplier[colors[3]]
                tol = self.color_to_tolerance[colors[4]]
                tempco = self.color_to_tempco.get(colors[5], "Неизвестно")

            base = int(''.join(map(str, digits)))
            resistance = base * mult
            self.result_color.config(text=f"Сопротивление: {self.format_resistance(resistance)}\nДопуск: {tol}")
            self.result_tempco.config(text=f"ТК: {tempco}" if tempco else "")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка: {e}")

    def format_resistance(self, r):
        if r >= 1e6: return f"{r / 1e6:.4f} МОм"
        if r >= 1e3: return f"{r / 1e3:.4f} кОм"
        return f"{r:.4f} Ом"

    def display_result(self, r, label):
        label.config(text=self.format_resistance(r))


# === Запуск ===
if __name__ == "__main__":
    root = tk.Tk()
    app = ResistorCalculator(root)
    root.mainloop()