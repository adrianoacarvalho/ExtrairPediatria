from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from extrair_pediatria import generate_outputs, load_config, save_config, resolve_output_dir


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Extrator Pediatria")
        self.root.geometry("700x380")
        self.root.resizable(False, False)

        self.base_dir = Path(__file__).resolve().parent
        self.config = load_config(self.base_dir)

        self.input_file_var = tk.StringVar()
        self.output_dir_var = tk.StringVar(value=self.config["output_dir"])
        self.date_format_var = tk.StringVar(value=self.config["date_format"])
        self.status_var = tk.StringVar(value="Selecione a planilha de origem para começar.")

        self._build_ui()

        # Garante criação do output padrão e do .conf na primeira execução.
        resolve_output_dir(self.output_dir_var.get(), self.base_dir)
        self._save_current_config()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=16)
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="Arquivo Excel (.xls ou .xlsx):").grid(row=0, column=0, sticky="w")
        ttk.Entry(main, textvariable=self.input_file_var, width=68).grid(row=1, column=0, sticky="we", padx=(0, 8))
        ttk.Button(main, text="Selecionar...", command=self.select_input_file).grid(row=1, column=1, sticky="e")

        ttk.Label(main, text="Pasta de saída:").grid(row=2, column=0, sticky="w", pady=(16, 0))
        ttk.Entry(main, textvariable=self.output_dir_var, width=68).grid(row=3, column=0, sticky="we", padx=(0, 8))
        ttk.Button(main, text="Escolher...", command=self.select_output_dir).grid(row=3, column=1, sticky="e")

        box = ttk.LabelFrame(main, text="Formato da data", padding=12)
        box.grid(row=4, column=0, columnspan=2, sticky="we", pady=(16, 0))

        ttk.Radiobutton(
            box,
            text="AAAA-MM-DD",
            variable=self.date_format_var,
            value="iso",
            command=self._save_current_config,
        ).grid(row=0, column=0, sticky="w", padx=(0, 16))
        ttk.Radiobutton(
            box,
            text="DD/MM/AAAA",
            variable=self.date_format_var,
            value="br",
            command=self._save_current_config,
        ).grid(row=0, column=1, sticky="w")

        hint = (
            "Na primeira execução, o programa cria o arquivo extrair_pediatria.conf "
            "e usa a pasta 'output' por padrão."
        )
        ttk.Label(main, text=hint, foreground="#555555", wraplength=640).grid(
            row=5, column=0, columnspan=2, sticky="w", pady=(12, 0)
        )

        buttons = ttk.Frame(main)
        buttons.grid(row=6, column=0, columnspan=2, sticky="we", pady=(20, 0))
        ttk.Button(buttons, text="Gerar arquivos", command=self.generate).pack(side="left")
        ttk.Button(buttons, text="Salvar configuração", command=self._save_current_config).pack(side="left", padx=(8, 0))
        ttk.Button(buttons, text="Fechar", command=self.root.destroy).pack(side="right")

        ttk.Separator(main).grid(row=7, column=0, columnspan=2, sticky="we", pady=(18, 10))
        ttk.Label(main, textvariable=self.status_var, wraplength=640).grid(row=8, column=0, columnspan=2, sticky="w")

        main.columnconfigure(0, weight=1)

    def select_input_file(self):
        path = filedialog.askopenfilename(
            title="Selecione a planilha",
            filetypes=[("Planilhas Excel", "*.xls *.xlsx"), ("Todos os arquivos", "*.*")],
        )
        if path:
            self.input_file_var.set(path)
            self.status_var.set("Planilha selecionada. Agora gere os arquivos.")

    def select_output_dir(self):
        current = self._resolve_output_dir_for_ui()
        path = filedialog.askdirectory(title="Selecione a pasta de saída", initialdir=str(current))
        if path:
            self.output_dir_var.set(path)
            self._save_current_config()
            self.status_var.set("Pasta de saída atualizada.")

    def _resolve_output_dir_for_ui(self) -> Path:
        value = self.output_dir_var.get().strip() or "output"
        path = Path(value)
        if not path.is_absolute():
            path = self.base_dir / path
        return path

    def _save_current_config(self):
        save_config(
            {
                "date_format": self.date_format_var.get(),
                "output_dir": self.output_dir_var.get().strip() or "output",
            },
            self.base_dir,
        )

    def generate(self):
        input_file = self.input_file_var.get().strip()
        if not input_file:
            messagebox.showwarning("Aviso", "Selecione uma planilha Excel antes de gerar os arquivos.")
            return

        try:
            self._save_current_config()
            csv_path, xlsx_path, total = generate_outputs(
                input_file=input_file,
                output_dir=self.output_dir_var.get().strip() or "output",
                date_format=self.date_format_var.get(),
            )
        except Exception as exc:
            self.status_var.set("Falha ao gerar os arquivos.")
            messagebox.showerror("Erro", str(exc))
            return

        self.status_var.set(
            f"Concluído. {total} registros extraídos. Arquivos gerados em: {csv_path.parent}"
        )
        messagebox.showinfo(
            "Sucesso",
            f"Arquivos gerados com sucesso.\n\nCSV: {csv_path}\nXLSX: {xlsx_path}\n\nRegistros: {total}",
        )


if __name__ == "__main__":
    root = tk.Tk()
    style = ttk.Style(root)
    try:
        style.theme_use("vista")
    except tk.TclError:
        pass
    App(root)
    root.mainloop()
