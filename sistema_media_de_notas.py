# ============================================================
#  SISTEMA DE MÉDIA DE NOTAS - VERSÃO COMPLETA
#  Com cadastro de professores, alunos, notas e relatórios
# ============================================================

try:
    import tkinter as tk
    from tkinter import messagebox, ttk
    GUI_AVAILABLE = True
except ModuleNotFoundError:
    GUI_AVAILABLE = False

# ================= MODELS =================

class Aluno:
    def __init__(self, nome):
        self.nome = nome
        self.notas = {}

class Disciplina:
    def __init__(self, nome):
        self.nome = nome

class Professor:
    def __init__(self, nome, disciplina):
        self.nome = nome
        self.disciplina = disciplina

# ================= LÓGICA =================

def validar_nota(nota):
    return 0 <= nota <= 10 and round(nota * 10) == nota * 10

def classificar(media):
    if media < 3:
        return "Reprovado"
    elif media < 7:
        return "Recuperação"
    else:
        return "Aprovado"

# ================= DADOS GLOBAIS =================

alunos = {}
disciplinas = {}
professores = {}
professor_logado = None

# ================= SETUP =================

def cadastrar_dados():
    """Cadastra dados iniciais de exemplo."""
    mat = Disciplina("Matematica")
    disciplinas["Matematica"] = mat
    professores["Matematica"] = Professor("Carlos", mat)

    port = Disciplina("Portugues")
    disciplinas["Portugues"] = port
    professores["Portugues"] = Professor("Ana", port)

    alunos["Joao"] = Aluno("Joao")
    alunos["Maria"] = Aluno("Maria")

# ================= CORE =================

def registrar_nota(professor, aluno, tipo, nota):
    disciplina = professor.disciplina.nome

    if not validar_nota(nota):
        raise ValueError("Nota inválida. Use valores entre 0 e 10 com no máximo 1 decimal.")

    if disciplina not in aluno.notas:
        aluno.notas[disciplina] = {"nota1": None, "nota2": None, "recuperacao": None}

    dados = aluno.notas[disciplina]

    if tipo == "recuperacao":
        if dados["nota1"] is None or dados["nota2"] is None:
            raise ValueError("Lance as duas notas antes da recuperação.")
        media = (dados["nota1"] + dados["nota2"]) / 2
        if classificar(media) != "Recuperação":
            raise ValueError(f"Aluno não está em recuperação. Média: {media:.2f} → {classificar(media)}.")

    dados[tipo] = nota

# ================= RELATÓRIO =================

def gerar_relatorio_texto(aluno):
    if not aluno.notas:
        return f"Nenhuma nota registrada para {aluno.nome}.\n"

    texto = f"{'='*40}\n"
    texto += f"  Relatório de: {aluno.nome}\n"
    texto += f"{'='*40}\n\n"

    for disc, dados in aluno.notas.items():
        n1 = dados["nota1"]
        n2 = dados["nota2"]

        texto += f"Disciplina: {disc}\n"
        texto += f"  Nota 1: {n1 if n1 is not None else '--'}\n"
        texto += f"  Nota 2: {n2 if n2 is not None else '--'}\n"

        if n1 is None or n2 is None:
            texto += "  Média: Incompleta (faltam notas)\n\n"
            continue

        media = (n1 + n2) / 2
        status = classificar(media)

        if status == "Recuperação":
            rec = dados["recuperacao"]
            if rec is not None:
                final = (media + rec) / 2
                resultado = "Aprovado" if final >= 5 else "Reprovado"
                texto += f"  Recuperação: {rec}\n"
                texto += f"  Média Final: {final:.2f} → {resultado}\n\n"
            else:
                texto += f"  Média: {media:.2f} → Em Recuperação (nota pendente)\n\n"
        else:
            texto += f"  Média: {media:.2f} → {status}\n\n"

    return texto

# ================= GUI =================

if GUI_AVAILABLE:

    label_alunos = None  # referência global para atualizar a lista

    # -------- LOGIN --------

    def login():
        global professor_logado
        user = entry_user.get().strip()
        senha = entry_pass.get().strip()

        if user in professores and senha == user.upper():
            professor_logado = professores[user]
            messagebox.showinfo("Login", f"Bem-vindo, Prof. {professor_logado.nome}!")
            root.withdraw()
            abrir_sistema()
        else:
            messagebox.showerror(
                "Erro de Login",
                "Usuário ou senha inválidos.\n\nDica: login = nome da disciplina\nsenha = disciplina em MAIÚSCULAS"
            )

    # -------- CADASTRO DE PROFESSOR --------

    def abrir_cadastro_professor():
        janela = tk.Toplevel(root)
        janela.title("Cadastrar Professor")
        janela.resizable(False, False)
        janela.grab_set()

        frame = tk.Frame(janela, padx=24, pady=24)
        frame.pack()

        tk.Label(frame, text="Cadastro de Professor", font=("Arial", 12, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 14)
        )

        tk.Label(frame, text="Nome do Professor:").grid(row=1, column=0, sticky="e", pady=4)
        e_nome = tk.Entry(frame, width=24)
        e_nome.grid(row=1, column=1, pady=4)

        tk.Label(frame, text="Nome da Disciplina:").grid(row=2, column=0, sticky="e", pady=4)
        e_disc = tk.Entry(frame, width=24)
        e_disc.grid(row=2, column=1, pady=4)

        tk.Label(
            frame,
            text="Login = nome da disciplina\nSenha = disciplina em MAIÚSCULAS",
            fg="gray", font=("Arial", 8), justify="center"
        ).grid(row=3, column=0, columnspan=2, pady=(4, 12))

        def salvar_professor():
            nome = e_nome.get().strip()
            disc_nome = e_disc.get().strip()

            if not nome or not disc_nome:
                messagebox.showerror("Erro", "Preencha todos os campos.", parent=janela)
                return

            if disc_nome in professores:
                messagebox.showerror("Erro", f"Já existe um professor para '{disc_nome}'.", parent=janela)
                return

            nova_disc = Disciplina(disc_nome)
            disciplinas[disc_nome] = nova_disc
            professores[disc_nome] = Professor(nome, nova_disc)

            messagebox.showinfo(
                "Professor Cadastrado!",
                f"Nome: {nome}\nLogin: {disc_nome}\nSenha: {disc_nome.upper()}",
                parent=janela
            )
            janela.destroy()

        tk.Button(
            frame, text="Cadastrar", width=20, bg="#9C27B0", fg="white",
            command=salvar_professor
        ).grid(row=4, column=0, columnspan=2)

    # -------- CADASTRO DE ALUNO --------

    def abrir_cadastro_aluno(parent):
        janela = tk.Toplevel(parent)
        janela.title("Cadastrar Aluno")
        janela.resizable(False, False)
        janela.grab_set()

        frame = tk.Frame(janela, padx=24, pady=24)
        frame.pack()

        tk.Label(frame, text="Cadastro de Aluno", font=("Arial", 12, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 14)
        )

        tk.Label(frame, text="Nome do Aluno:").grid(row=1, column=0, sticky="e", pady=4)
        e_nome = tk.Entry(frame, width=24)
        e_nome.grid(row=1, column=1, pady=4)

        def salvar_aluno():
            nome = e_nome.get().strip()

            if not nome:
                messagebox.showerror("Erro", "Digite o nome do aluno.", parent=janela)
                return

            if nome in alunos:
                messagebox.showerror("Erro", f"Aluno '{nome}' já está cadastrado.", parent=janela)
                return

            alunos[nome] = Aluno(nome)
            atualizar_lista_alunos()
            messagebox.showinfo("Sucesso", f"Aluno '{nome}' cadastrado com sucesso!", parent=janela)
            janela.destroy()

        tk.Button(
            frame, text="Cadastrar", width=20, bg="#FF9800", fg="white",
            command=salvar_aluno
        ).grid(row=2, column=0, columnspan=2, pady=(14, 0))

    # -------- SISTEMA PRINCIPAL --------

    def atualizar_lista_alunos():
        lista = ", ".join(alunos.keys()) if alunos else "Nenhum aluno cadastrado"
        label_alunos.config(text=f"Alunos cadastrados: {lista}")

    def lancar_nota_gui():
        nome_aluno = entry_aluno.get().strip()
        if nome_aluno not in alunos:
            messagebox.showerror("Erro", f"Aluno '{nome_aluno}' não encontrado.\nCadastre-o primeiro.")
            return

        try:
            nota = float(entry_nota.get().strip().replace(",", "."))
        except ValueError:
            messagebox.showerror("Erro", "Digite um número válido para a nota.")
            return

        tipo = var_tipo.get()

        try:
            registrar_nota(professor_logado, alunos[nome_aluno], tipo, nota)
            messagebox.showinfo("Sucesso", f"Nota {nota} ({tipo}) registrada para {nome_aluno}!")
            entry_nota.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def gerar_relatorio_gui():
        nome_aluno = entry_aluno.get().strip()
        if nome_aluno not in alunos:
            messagebox.showerror("Erro", f"Aluno '{nome_aluno}' não encontrado.")
            return

        texto = gerar_relatorio_texto(alunos[nome_aluno])

        janela = tk.Toplevel()
        janela.title(f"Relatório — {nome_aluno}")
        janela.resizable(False, False)

        frame = tk.Frame(janela, padx=20, pady=20)
        frame.pack()

        tk.Label(frame, text=texto, justify="left", font=("Courier", 11)).pack()
        tk.Button(frame, text="Fechar", command=janela.destroy).pack(pady=(10, 0))

    def abrir_sistema():
        global entry_aluno, entry_nota, var_tipo, label_alunos

        sistema = tk.Toplevel()
        sistema.title(f"Sistema Escolar — Prof. {professor_logado.nome} ({professor_logado.disciplina.nome})")
        sistema.resizable(False, False)
        sistema.lift()
        sistema.focus_force()
        sistema.protocol("WM_DELETE_WINDOW", root.destroy)

        frame = tk.Frame(sistema, padx=24, pady=24)
        frame.pack()

        # --- Cabeçalho ---
        tk.Label(
            frame,
            text=f"Prof. {professor_logado.nome}  |  {professor_logado.disciplina.nome}",
            font=("Arial", 12, "bold")
        ).grid(row=0, column=0, columnspan=2, pady=(0, 4))

        # --- Lista de alunos ---
        lista_inicial = ", ".join(alunos.keys()) if alunos else "Nenhum aluno cadastrado"
        label_alunos = tk.Label(
            frame, text=f"Alunos cadastrados: {lista_inicial}",
            fg="gray", font=("Arial", 8), wraplength=320, justify="center"
        )
        label_alunos.grid(row=1, column=0, columnspan=2, pady=(0, 10))

        # --- Botão cadastrar aluno ---
        tk.Button(
            frame, text="+ Cadastrar Novo Aluno", bg="#FF9800", fg="white", width=24,
            command=lambda: abrir_cadastro_aluno(sistema)
        ).grid(row=2, column=0, columnspan=2, pady=(0, 14))

        ttk.Separator(frame, orient="horizontal").grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(0, 14)
        )

        # --- Lançamento de notas ---
        tk.Label(frame, text="Nome do Aluno:").grid(row=4, column=0, sticky="e", pady=4)
        entry_aluno = tk.Entry(frame, width=24)
        entry_aluno.grid(row=4, column=1, pady=4)

        tk.Label(frame, text="Nota (0 a 10):").grid(row=5, column=0, sticky="e", pady=4)
        entry_nota = tk.Entry(frame, width=24)
        entry_nota.grid(row=5, column=1, pady=4)

        tk.Label(frame, text="Tipo de Nota:").grid(row=6, column=0, sticky="e", pady=4)
        var_tipo = tk.StringVar(value="nota1")
        tk.OptionMenu(frame, var_tipo, "nota1", "nota2", "recuperacao").grid(
            row=6, column=1, sticky="w", pady=4
        )

        tk.Button(
            frame, text="✔ Lançar Nota", width=24, bg="#4CAF50", fg="white",
            command=lancar_nota_gui
        ).grid(row=7, column=0, columnspan=2, pady=(14, 4))

        tk.Button(
            frame, text="📋 Gerar Relatório", width=24, bg="#2196F3", fg="white",
            command=gerar_relatorio_gui
        ).grid(row=8, column=0, columnspan=2, pady=4)

    # -------- TELA DE LOGIN --------

    def iniciar_gui():
        global root, entry_user, entry_pass

        root = tk.Tk()
        root.title("Login — Sistema Escolar")
        root.resizable(False, False)
        root.lift()
        root.focus_force()

        frame = tk.Frame(root, padx=30, pady=30)
        frame.pack()

        tk.Label(frame, text="Sistema de Notas", font=("Arial", 14, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 16)
        )

        tk.Label(frame, text="Disciplina (login):").grid(row=1, column=0, sticky="e", pady=4)
        entry_user = tk.Entry(frame, width=22)
        entry_user.grid(row=1, column=1, pady=4)

        tk.Label(frame, text="Senha:").grid(row=2, column=0, sticky="e", pady=4)
        entry_pass = tk.Entry(frame, show="*", width=22)
        entry_pass.grid(row=2, column=1, pady=4)

        tk.Label(
            frame,
            text="Dica: login = Matematica | senha = MATEMATICA",
            fg="gray", font=("Arial", 8)
        ).grid(row=3, column=0, columnspan=2, pady=(4, 12))

        tk.Button(
            frame, text="Entrar", width=20, bg="#333", fg="white",
            command=login
        ).grid(row=4, column=0, columnspan=2, pady=(0, 6))

        tk.Button(
            frame, text="+ Cadastrar Professor", width=20, bg="#9C27B0", fg="white",
            command=abrir_cadastro_professor
        ).grid(row=5, column=0, columnspan=2)

        root.bind("<Return>", lambda e: login())
        root.mainloop()

# ================= CLI SIMULADO =================

def iniciar_cli_simulado():
    global professor_logado
    print("=== MODO SIMULADO (SEM INTERFACE GRÁFICA) ===\n")

    # Cadastro de professor via CLI
    nova_disc = Disciplina("Historia")
    disciplinas["Historia"] = nova_disc
    professores["Historia"] = Professor("Roberto", nova_disc)
    print("Professor Roberto (Historia) cadastrado.\n")

    # Login
    professor_logado = professores["Matematica"]
    print(f"Logado como Prof. {professor_logado.nome} — {professor_logado.disciplina.nome}\n")

    # Cadastro de aluno via CLI
    alunos["Pedro"] = Aluno("Pedro")
    print("Aluno Pedro cadastrado.\n")

    aluno = alunos["Pedro"]
    try:
        registrar_nota(professor_logado, aluno, "nota1", 6.0)
        registrar_nota(professor_logado, aluno, "nota2", 5.0)
        registrar_nota(professor_logado, aluno, "recuperacao", 8.0)
    except Exception as e:
        print(f"Erro: {e}")

    print(gerar_relatorio_texto(aluno))

# ================= TESTES =================

def testes_basicos():
    prof = professores["Matematica"]
    aluno_teste = Aluno("TesteBasico")
    registrar_nota(prof, aluno_teste, "nota1", 8.0)
    registrar_nota(prof, aluno_teste, "nota2", 7.0)
    assert aluno_teste.notas["Matematica"]["nota1"] == 8.0
    relatorio = gerar_relatorio_texto(aluno_teste)
    assert "Aprovado" in relatorio
    print("✔ Teste básico OK")

def teste_recuperacao():
    prof = professores["Matematica"]
    aluno_teste = Aluno("TesteRecuperacao")
    registrar_nota(prof, aluno_teste, "nota1", 5.0)
    registrar_nota(prof, aluno_teste, "nota2", 5.0)
    registrar_nota(prof, aluno_teste, "recuperacao", 8.0)
    relatorio = gerar_relatorio_texto(aluno_teste)
    assert "Aprovado" in relatorio or "Reprovado" in relatorio
    print("✔ Teste recuperação OK")

def teste_nota_invalida():
    prof = professores["Matematica"]
    aluno_teste = Aluno("TesteInvalido")
    try:
        registrar_nota(prof, aluno_teste, "nota1", 11.0)
        print("✘ Teste nota inválida FALHOU")
    except ValueError:
        print("✔ Teste nota inválida OK")

# ================= MAIN =================

if __name__ == "__main__":
    cadastrar_dados()

    testes_basicos()
    teste_recuperacao()
    teste_nota_invalida()

    print()

    if GUI_AVAILABLE:
        iniciar_gui()
    else:
        iniciar_cli_simulado()
