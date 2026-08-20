import ast
import math
import tkinter as tk
from tkinter import ttk


def safe_eval_expression(expr, x_value=0.0):
    expr = expr.strip()
    if not expr:
        raise ValueError("La expresión está vacía.")

    allowed_names = {
        "abs": abs,
        "acos": math.acos,
        "asin": math.asin,
        "atan": math.atan,
        "atan2": math.atan2,
        "ceil": math.ceil,
        "cos": math.cos,
        "cosh": math.cosh,
        "e": math.e,
        "exp": math.exp,
        "fabs": math.fabs,
        "floor": math.floor,
        "log": math.log,
        "log10": math.log10,
        "log2": math.log2,
        "pi": math.pi,
        "pow": pow,
        "sin": math.sin,
        "sinh": math.sinh,
        "sqrt": math.sqrt,
        "tan": math.tan,
        "tanh": math.tanh,
        "x": x_value,
    }

    tree = ast.parse(expr, mode="eval")
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id not in allowed_names:
            raise NameError(f"Nombre no permitido: {node.id}")
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name) and func.id not in allowed_names:
                raise NameError(f"Función no permitida: {func.id}")

    return eval(compile(tree, "<exp>", "eval"), {"__builtins__": {}}, allowed_names)


def add_text(value):
    display.set(display.get() + str(value))


def clear_display():
    display.set("")
    procedimiento_text.delete("1.0", tk.END)
    resultado_text.delete("1.0", tk.END)


def delete_last():
    current = display.get()
    display.set(current[:-1])


def calcular_pasos(expr):
    pasos = []
    try:
        expr_formateada = expr.replace("^", "**")
        pasos.append(f"Expresión ingresada: {expr}")
        pasos.append(f"Se evalúa la expresión: {expr_formateada}")
        resultado = safe_eval_expression(expr)
        pasos.append(f"Resultado final: {resultado}")
        return "\n".join(pasos), resultado
    except Exception as exc:
        return f"Error: {exc}", None


def calculate():
    expression = display.get().strip()
    if not expression:
        return

    procedimiento, result = calcular_pasos(expression)
    procedimiento_text.delete("1.0", tk.END)
    procedimiento_text.insert(tk.END, procedimiento)

    if result is not None:
        display.set(str(result))
        resultado_text.delete("1.0", tk.END)
        resultado_text.insert(tk.END, f"Resultado: {result}")
        print(f"Resultado: {expression} = {result}")
    else:
        display.set("Error")
        resultado_text.delete("1.0", tk.END)
        resultado_text.insert(tk.END, "La expresión no es válida.")
        print(f"Error en cálculo: {expression}")


def mandar_a_procedimiento():
    expression = display.get().strip()
    if not expression:
        procedimiento_text.delete("1.0", tk.END)
        procedimiento_text.insert(tk.END, "No hay expresión para enviar.")
        return

    procedimiento_text.delete("1.0", tk.END)
    procedimiento_text.insert(tk.END, f"Orden enviada: {expression}\n")
    try:
        resultado = safe_eval_expression(expression)
        procedimiento_text.insert(tk.END, f"Procedimiento: evaluar {expression}\n")
        procedimiento_text.insert(tk.END, f"Resultado: {resultado}")
        resultado_text.delete("1.0", tk.END)
        resultado_text.insert(tk.END, f"Resultado: {resultado}")
        print(f"Orden enviada a procedimiento: {expression} = {resultado}")
    except Exception as exc:
        procedimiento_text.insert(tk.END, f"Error: {exc}")
        resultado_text.delete("1.0", tk.END)
        resultado_text.insert(tk.END, "Resultado: error")
        print(f"Error al enviar procedimiento: {exc}")


def plot_function():
    expression = display.get().strip() or "sin(x)"
    canvas.delete("all")
    draw_graph_area()

    try:
        xs = [i / 20 for i in range(-400, 401)]
        ys = []
        for x in xs:
            y = safe_eval_expression(expression, x)
            ys.append(y)
        min_y = min(ys)
        max_y = max(ys)

        if min_y == max_y:
            min_y -= 1
            max_y += 1

        width = 280
        height = 180
        x_center = width / 2
        y_center = height / 2
        x_scale = width / 20
        y_scale = height / (max_y - min_y + 1e-9)

        prev_x = None
        prev_y = None
        for x, y in zip(xs, ys):
            px = x_center + x * x_scale
            py = y_center - (y - min_y) * y_scale
            if prev_x is not None:
                canvas.create_line(prev_x, prev_y, px, py, fill="#6ee7ff", width=2)
            prev_x, prev_y = px, py

        canvas.create_line(0, y_center, width, y_center, fill="#d0d0d0", width=1)
        canvas.create_line(x_center, 0, x_center, height, fill="#d0d0d0", width=1)
        print(f"Gráfica creada para: {expression}")
    except Exception as exc:
        print(f"No se pudo graficar: {exc}")
        canvas.create_text(140, 90, text="Expresión inválida", fill=COLORS["text"], font=("Arial", 12, "bold"))


def draw_graph_area():
    canvas.create_rectangle(0, 0, 280, 180, fill=COLORS["graph"], outline="#a9c6c9")


COLORS = {
    "background": "#f6eee8",
    "panel": "#e9e0eb",
    "panel_alt": "#dcebed",
    "screen": "#fff8df",
    "button": "#d9ead3",
    "operator": "#cfe2f3",
    "action": "#f4cccc",
    "accent": "#eadcf8",
    "text": "#4a4650",
    "graph": "#d9edf0",
}

root = tk.Tk()
root.title("Calculadora Científica Universitaria")
root.geometry("980x620")
root.configure(bg=COLORS["background"])

header = tk.Label(root, text="CALCULADORA CIENTÍFICA", font=("Arial", 18, "bold"), fg=COLORS["text"], bg=COLORS["background"])
header.pack(pady=(12, 6))

main_frame = tk.Frame(root, bg=COLORS["background"])
main_frame.pack(padx=10, pady=5)

left_panel = tk.Frame(main_frame, bg=COLORS["panel"], bd=2, relief=tk.SUNKEN)
left_panel.pack(side=tk.LEFT, padx=(0, 8), fill=tk.Y)

right_panel = tk.Frame(main_frame, bg=COLORS["panel_alt"], bd=2, relief=tk.SUNKEN)
right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

style = ttk.Style()

screen_frame = tk.Frame(left_panel, bg=COLORS["screen"], bd=3, relief=tk.SUNKEN)
screen_frame.pack(padx=12, pady=(12, 10), fill="x")

display = tk.StringVar(value="sin(x)")
entry = tk.Entry(screen_frame, textvariable=display, font=("Arial", 18, "bold"), justify="right", bd=0, bg=COLORS["screen"], fg=COLORS["text"], insertbackground=COLORS["text"], width=18)
entry.pack(padx=10, pady=10, ipady=8)

buttons_frame = tk.Frame(left_panel, bg=COLORS["panel"])
buttons_frame.pack(padx=10, pady=(0, 12))

button_data = [
    ("7", 0, 0), ("8", 0, 1), ("9", 0, 2), ("/", 0, 3), ("C", 0, 4),
    ("4", 1, 0), ("5", 1, 1), ("6", 1, 2), ("*", 1, 3), ("DEL", 1, 4),
    ("1", 2, 0), ("2", 2, 1), ("3", 2, 2), ("-", 2, 3), ("(", 2, 4),
    ("0", 3, 0), (".", 3, 1), ("=", 3, 2), ("+", 3, 3), (")", 3, 4),
    ("sin", 4, 0), ("cos", 4, 1), ("tan", 4, 2), ("log", 4, 3), ("ln", 4, 4),
    ("sqrt", 5, 0), ("^", 5, 1), ("pi", 5, 2), ("e", 5, 3), ("x", 5, 4),
]

for text, row, col in button_data:
    button_color = COLORS["button"]
    if text in {"/", "*", "-", "+", "(", ")", "^"}:
        button_color = COLORS["operator"]
    elif text in {"C", "DEL", "="}:
        button_color = COLORS["action"]
    elif text in {"sin", "cos", "tan", "log", "ln", "sqrt", "pi", "e", "x"}:
        button_color = COLORS["accent"]

    btn = tk.Button(
        buttons_frame,
        text=text,
        font=("Arial", 11, "bold"),
        fg=COLORS["text"],
        bg=button_color,
        activeforeground=COLORS["text"],
        activebackground=button_color,
        relief=tk.RAISED,
        bd=1,
        command=lambda t=text: add_text(t) if t not in {"C", "DEL", "=", "sin", "cos", "tan", "log", "ln", "sqrt", "pi", "e", "x"} else None,
    )
    btn.grid(row=row, column=col, padx=4, pady=4, ipadx=8, ipady=7, sticky="nsew")

    if text == "C":
        btn.configure(command=clear_display)
    elif text == "DEL":
        btn.configure(command=delete_last)
    elif text == "=":
        btn.configure(command=calculate)
    elif text == "sin":
        btn.configure(command=lambda: add_text("sin("))
    elif text == "cos":
        btn.configure(command=lambda: add_text("cos("))
    elif text == "tan":
        btn.configure(command=lambda: add_text("tan("))
    elif text == "log":
        btn.configure(command=lambda: add_text("log("))
    elif text == "ln":
        btn.configure(command=lambda: add_text("ln("))
    elif text == "sqrt":
        btn.configure(command=lambda: add_text("sqrt("))
    elif text == "pi":
        btn.configure(command=lambda: add_text("pi"))
    elif text == "e":
        btn.configure(command=lambda: add_text("e"))
    elif text == "x":
        btn.configure(command=lambda: add_text("x"))

# Botón adicional para mandar la operación a la pantalla de procedimiento
send_button = tk.Button(
    buttons_frame,
    text="Enviar",
    font=("Arial", 11, "bold"),
    fg=COLORS["text"],
    bg=COLORS["graph"],
    activeforeground=COLORS["text"],
    activebackground=COLORS["graph"],
    relief=tk.RAISED,
    bd=1,
    command=mandar_a_procedimiento,
)
send_button.grid(row=6, column=0, columnspan=5, padx=4, pady=(8, 2), sticky="nsew")

for i in range(5):
    buttons_frame.grid_columnconfigure(i, weight=1)

for j in range(6):
    buttons_frame.grid_rowconfigure(j, weight=1)

resultado_label = tk.Label(right_panel, text="PROCEDIMIENTO Y RESULTADO", font=("Arial", 14, "bold"), bg=COLORS["panel_alt"], fg=COLORS["text"])
resultado_label.pack(pady=(12, 6))

procedimiento_text = tk.Text(right_panel, height=12, width=38, bg=COLORS["screen"], fg=COLORS["text"], insertbackground=COLORS["text"], font=("Arial", 11))
procedimiento_text.pack(padx=12, pady=(0, 10), fill=tk.BOTH, expand=True)
procedimiento_text.insert(tk.END, "Escribe un problema o una expresión y presiona =\n")

resultado_text = tk.Text(right_panel, height=4, width=38, bg=COLORS["screen"], fg=COLORS["text"], insertbackground=COLORS["text"], font=("Arial", 12, "bold"))
resultado_text.pack(padx=12, pady=(0, 12), fill=tk.X)
resultado_text.insert(tk.END, "Resultado: --")

canvas = tk.Canvas(right_panel, width=280, height=180, bg=COLORS["graph"], highlightthickness=1, highlightbackground="#a9c6c9")
canvas.pack(padx=12, pady=(0, 12))

draw_graph_area = lambda: canvas.create_rectangle(0, 0, 280, 180, fill=COLORS["graph"], outline="#a9c6c9")
draw_graph_area()

plot_button = tk.Button(
    right_panel,
    text="Graficar función",
    font=("Arial", 11, "bold"),
    fg=COLORS["text"],
    bg=COLORS["accent"],
    activeforeground=COLORS["text"],
    activebackground=COLORS["accent"],
    relief=tk.RAISED,
    bd=1,
    command=plot_function,
)
plot_button.pack(pady=(0, 12))

root.mainloop()
