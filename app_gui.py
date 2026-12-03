import queue
import threading
import customtkinter as ctk
import pyttsx3
import core_ia

# --- CONFIGURAÇÃO GLOBAL DE TEMA ---
ctk.set_appearance_mode("dark")

# --- PALETA MODERNA DE ALTO CONTRASTE ---
COR_FUNDO = "#0D0E12"          # Preto azulado profundo (menos cansativo que #000 puro)
COR_CARTAO = "#161821"         # Fundo dos cards arredondados
COR_BORDA = "#2A2E3D"          # Borda sutil para delimitar áreas
COR_TEXTO = "#F8FAFC"          # Branco suave de altíssima leitura
COR_TEXTO_SEC = "#94A3B8"      # Cinza claro para instruções secundárias
COR_DESTAQUE = "#FACC15"       # Amarelo ouro vibrante (foco e ação principal)
COR_DESTAQUE_HOVER = "#EAB308"
COR_BOTAO = "#1E3A8A"          # Azul royal profundo para alternativas
COR_BOTAO_HOVER = "#2563EB"
COR_BOTAO_SEC = "#1E222D"      # Botões auxiliares (Repetir / Dica)
COR_SUCESSO = "#16A34A"
COR_SUCESSO_HOVER = "#15803D"
COR_ERRO = "#EF4444"


class EchoCodeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("EchoCode")
        self.root.geometry("960x720")
        self.root.configure(fg_color=COR_FUNDO)
        self.root.minsize(820, 620)

        # Estado da aula atual
        self.aula_atual = None
        self.etapa = "INICIO"
        self.indice_questao = 0
        self.ultima_fala = ""
        self.dica_atual = ""

        # Fila única de voz dedicada
        self.fila_voz = queue.Queue()
        threading.Thread(target=self._worker_voz, daemon=True).start()

        # Atalhos globais de teclado
        self.root.bind("<Control-r>", lambda e: self.repetir_audio())
        self.root.bind("<Control-R>", lambda e: self.repetir_audio())
        self.root.bind("<Control-h>", lambda e: self.pedir_dica())
        self.root.bind("<Control-H>", lambda e: self.pedir_dica())

        self._construir_layout_base()
        self.mostrar_tela_inicial()

    # --- MOTOR DE VOZ COM FILA DEDICADA ---
    def _worker_voz(self):
        while True:
            texto = self.fila_voz.get()
            if texto is None:
                break
            try:
                engine = pyttsx3.init()
                engine.setProperty('rate', 185)
                engine.say(texto)
                engine.runAndWait()
                engine.stop()
                del engine
            except Exception as e:
                print(f"[ERRO VOZ]: {e}")
            finally:
                self.fila_voz.task_done()

    def falar(self, texto):
        self.ultima_fala = texto
        texto_fonetico = texto.replace("EchoCode", "Ecocoude").replace("echocode", "ecocoude")
        while not self.fila_voz.empty():
            try:
                self.fila_voz.get_nowait()
                self.fila_voz.task_done()
            except queue.Empty:
                break
        self.fila_voz.put(texto_fonetico)

    def repetir_audio(self):
        if self.ultima_fala:
            self.falar(self.ultima_fala)

    def pedir_dica(self):
        if self.dica_atual:
            self.atualizar_status(f"💡 Dica: {self.dica_atual}", COR_DESTAQUE)
            self.falar(f"Aqui vai uma dica: {self.dica_atual}")

    # --- ESTRUTURA VISUAL CLEAN & ARREDONDADA ---
    def _construir_layout_base(self):
        # 1. Cabeçalho Minimalista
        header = ctk.CTkFrame(self.root, fg_color="transparent")
        header.pack(side="top", fill="x", padx=32, pady=(24, 12))

        self.lbl_titulo = ctk.CTkLabel(
            header,
            text="EchoCode",
            font=("Segoe UI", 28, "bold"),
            text_color=COR_DESTAQUE
        )
        self.lbl_titulo.pack(side="left")

        self.btn_repetir = ctk.CTkButton(
            header,
            text="  🔊 Repetir (Ctrl+R)  ",
            font=("Segoe UI", 13, "bold"),
            fg_color=COR_BOTAO_SEC,
            hover_color="#2B3040",
            text_color=COR_DESTAQUE,
            border_width=1,
            border_color=COR_BORDA,
            corner_radius=12,
            height=40,
            command=self.repetir_audio
        )
        self.btn_repetir.pack(side="right", padx=(10, 0))

        self.btn_dica = ctk.CTkButton(
            header,
            text="  💡 Dica (Ctrl+H)  ",
            font=("Segoe UI", 13, "bold"),
            fg_color=COR_BOTAO_SEC,
            hover_color="#2B3040",
            text_color=COR_TEXTO,
            border_width=1,
            border_color=COR_BORDA,
            corner_radius=12,
            height=40,
            command=self.pedir_dica
        )
        self.btn_dica.pack(side="right")

        # 2. Área dinâmica de interação (Fixada no rodapé)
        self.frame_interacao = ctk.CTkFrame(self.root, fg_color="transparent")
        self.frame_interacao.pack(side="bottom", fill="x", padx=32, pady=(8, 28))

        # 3. Barra de Status / Feedback
        self.lbl_status = ctk.CTkLabel(
            self.root,
            text="",
            font=("Segoe UI", 14, "bold"),
            text_color=COR_DESTAQUE,
            wraplength=880,
            justify="left",
            anchor="w"
        )
        self.lbl_status.pack(side="bottom", fill="x", padx=34, pady=(6, 6))

        # 4. Card Principal de Conteúdo (Bordas arredondadas)
        self.card_conteudo = ctk.CTkFrame(
            self.root,
            fg_color=COR_CARTAO,
            border_width=2,
            border_color=COR_BORDA,
            corner_radius=18
        )
        self.card_conteudo.pack(side="top", fill="both", expand=True, padx=32, pady=(6, 6))

        self.txt_conteudo = ctk.CTkTextbox(
            self.card_conteudo,
            font=("Segoe UI", 17),
            fg_color="transparent",
            text_color=COR_TEXTO,
            wrap="word",
            activate_scrollbars=True,
            state="disabled"
        )
        self.txt_conteudo.pack(fill="both", expand=True, padx=22, pady=22)

    def exibir_texto(self, texto):
        self.txt_conteudo.configure(state="normal")
        self.txt_conteudo.delete("1.0", "end")
        self.txt_conteudo.insert("1.0", texto)
        self.txt_conteudo.configure(state="disabled")

    def atualizar_status(self, texto, cor=COR_DESTAQUE):
        self.lbl_status.configure(text=texto, text_color=cor)

    def _limpar_interacao(self):
        for widget in self.frame_interacao.winfo_children():
            widget.destroy()
        for tecla in ["a", "b", "c", "d", "A", "B", "C", "D", "1", "2", "3", "4"]:
            self.root.unbind(tecla)

    # --- TELA 1: ESCOLHA DO TEMA ---
    def mostrar_tela_inicial(self):
        self.etapa = "INICIO"
        self.dica_atual = "Digite qualquer assunto de Python, como listas, loops, funções ou condicionais."
        self._limpar_interacao()
        self.atualizar_status("")

        boas_vindas = (
            "Bem-vindo ao EchoCode.\n\n"
            "Aprenda programação por áudio e prática guiada.\n"
            "Digite abaixo o tema de Python que deseja estudar hoje e pressione Enter."
        )
        self.exibir_texto(boas_vindas)
        self.falar("Bem-vindo ao EchoCode! Digite o tema de Python que você quer estudar hoje e aperte Enter.")

        lbl_input = ctk.CTkLabel(
            self.frame_interacao,
            text="Tema de estudo (ex: listas, funções, if e else)",
            font=("Segoe UI", 14, "bold"),
            text_color=COR_TEXTO_SEC
        )
        lbl_input.pack(anchor="w", pady=(0, 8))

        linha_entrada = ctk.CTkFrame(self.frame_interacao, fg_color="transparent")
        linha_entrada.pack(fill="x")

        self.entry_tema = ctk.CTkEntry(
            linha_entrada,
            font=("Segoe UI", 17),
            fg_color=COR_CARTAO,
            text_color=COR_TEXTO,
            border_color=COR_DESTAQUE,
            border_width=2,
            corner_radius=12,
            height=52,
            placeholder_text="Digite o tema aqui..."
        )
        self.entry_tema.pack(side="left", fill="x", expand=True, padx=(0, 14))
        self.entry_tema.focus_set()
        self.entry_tema.bind("<Return>", lambda e: self.iniciar_geracao_aula())

        self.btn_iniciar = ctk.CTkButton(
            linha_entrada,
            text="   Iniciar Aula  ↵   ",
            font=("Segoe UI", 15, "bold"),
            fg_color=COR_DESTAQUE,
            hover_color=COR_DESTAQUE_HOVER,
            text_color="#000000",
            corner_radius=12,
            height=52,
            command=self.iniciar_geracao_aula
        )
        self.btn_iniciar.pack(side="right")

    def iniciar_geracao_aula(self):
        tema = self.entry_tema.get().strip()
        if not tema:
            self.falar("Por favor, digite um tema antes de iniciar.")
            return

        self.entry_tema.configure(state="disabled")
        self.btn_iniciar.configure(state="disabled")
        self.atualizar_status(f"⏳ Gerando micro-aula sobre '{tema}'...", COR_DESTAQUE)
        self.falar(f"Gerando sua aula sobre {tema}. Aguarde alguns segundos.")

        def _buscar_ia():
            aula = core_ia.gerar_aula_completa(tema)
            self.root.after(0, lambda: self._ao_receber_aula(aula))

        threading.Thread(target=_buscar_ia, daemon=True).start()

    def _ao_receber_aula(self, aula):
        if not aula:
            self.atualizar_status("❌ Erro ao conectar à IA. Verifique sua internet ou chave API.", COR_ERRO)
            self.falar("Não consegui gerar a aula agora. Tente novamente.")
            self.entry_tema.configure(state="normal")
            self.btn_iniciar.configure(state="normal")
            return

        self.aula_atual = aula
        self.indice_questao = 0
        self.mostrar_explicacao()

    # --- TELA 2: EXPLICAÇÃO CONCEITUAL ---
    def mostrar_explicacao(self):
        self.etapa = "EXPLICACAO"
        self._limpar_interacao()
        self.atualizar_status("Etapa 1 de 3 • Conceito Fundamental", COR_TEXTO_SEC)

        tema = self.aula_atual["tema"]
        explicacao = self.aula_atual["explicacao"]
        self.dica_atual = "Ouça com atenção a explicação. Ela traz a base para as próximas perguntas."

        texto_tela = f"{tema.upper()}\n\n{explicacao}"
        self.exibir_texto(texto_tela)
        self.falar(f"Tema: {tema}. {explicacao} Quando estiver pronto para praticar, aperte Enter.")

        btn_avancar = ctk.CTkButton(
            self.frame_interacao,
            text="Continuar para Questões  ↵",
            font=("Segoe UI", 16, "bold"),
            fg_color=COR_DESTAQUE,
            hover_color=COR_DESTAQUE_HOVER,
            text_color="#000000",
            corner_radius=14,
            height=54,
            command=self.mostrar_questao
        )
        btn_avancar.pack(fill="x")
        btn_avancar.focus_set()
        btn_avancar.bind("<Return>", lambda e: self.mostrar_questao())

    # --- TELA 3: QUESTÕES DE MÚLTIPLA ESCOLHA ---
    def mostrar_questao(self):
        self.etapa = "QUESTOES"
        self._limpar_interacao()
        self.atualizar_status("")

        questoes = self.aula_atual["questoes"]
        if self.indice_questao >= len(questoes):
            self.mostrar_desafio_pratico()
            return

        q = questoes[self.indice_questao]
        self.dica_atual = q["dica"]

        texto_pergunta = (
            f"QUESTÃO {self.indice_questao + 1} DE {len(questoes)}\n\n"
            f"{q['pergunta']}\n\n"
            + "\n".join(q["alternativas"])
        )
        self.exibir_texto(texto_pergunta)

        fala_completa = f"Questão {self.indice_questao + 1}: {q['pergunta']} " + " ".join(q["alternativas"]) + " Pressione A, B, C ou D."
        self.falar(fala_completa)

        letras = ["a", "b", "c", "d"]
        for i, alt_texto in enumerate(q["alternativas"]):
            letra = letras[i]
            btn = ctk.CTkButton(
                self.frame_interacao,
                text=alt_texto,
                font=("Segoe UI", 15, "bold"),
                fg_color=COR_BOTAO,
                hover_color=COR_BOTAO_HOVER,
                text_color="#FFFFFF",
                corner_radius=14,
                height=54,
                anchor="w",
                command=lambda l=letra: self.verificar_alternativa(l)
            )
            btn.grid(row=i // 2, column=i % 2, sticky="ew", padx=6, pady=6)

        self.frame_interacao.columnconfigure(0, weight=1)
        self.frame_interacao.columnconfigure(1, weight=1)

        mapa_teclas = {"a": "a", "1": "a", "b": "b", "2": "b", "c": "c", "3": "c", "d": "d", "4": "d"}
        for tecla, letra_resp in mapa_teclas.items():
            self.root.bind(tecla, lambda e, l=letra_resp: self.verificar_alternativa(l))
            self.root.bind(tecla.upper(), lambda e, l=letra_resp: self.verificar_alternativa(l))

    def verificar_alternativa(self, letra_escolhida):
        q = self.aula_atual["questoes"][self.indice_questao]
        correta = q["resposta_certa"].lower().strip()

        if letra_escolhida == correta:
            self.atualizar_status(f"✅ Correto! Resposta: letra {correta.upper()}.", "#4ADE80")
            self.falar(f"Muito bem! Resposta correta, letra {correta}. Avançando.")
            self.indice_questao += 1
            self.root.after(2200, self.mostrar_questao)
        else:
            self.atualizar_status(f"❌ Incorreto. Dica: {q['dica']}", COR_ERRO)
            self.falar(f"Alternativa incorreta. Tente novamente. Dica: {q['dica']}")

    # --- TELA 4: DESAFIO DE RACIOCÍNIO LÓGICO (1-2 PALAVRAS) ---
    def mostrar_desafio_pratico(self):
        self.etapa = "DESAFIO"
        self._limpar_interacao()
        self.atualizar_status("Etapa 3 de 3 • Desafio de Lógica", COR_TEXTO_SEC)

        desafio = self.aula_atual["desafio"]
        self.dica_atual = desafio["dica"]

        texto_desafio = (
            "DESAFIO DE RACIOCÍNIO LÓGICO\n\n"
            f"{desafio['enunciado']}\n\n"
            "Responda com apenas 1 ou 2 palavras abaixo e pressione Enter."
        )
        self.exibir_texto(texto_desafio)
        self.falar(f"Desafio de lógica: {desafio['enunciado']} Responda com uma ou duas palavras e aperte Enter.")

        linha_cod = ctk.CTkFrame(self.frame_interacao, fg_color="transparent")
        linha_cod.pack(fill="x")

        self.entry_codigo = ctk.CTkEntry(
            linha_cod,
            font=("Segoe UI", 18, "bold"),
            fg_color=COR_CARTAO,
            text_color="#4ADE80",
            border_color=COR_DESTAQUE,
            border_width=2,
            corner_radius=12,
            height=52,
            placeholder_text="Sua resposta (1 ou 2 palavras)..."
        )
        self.entry_codigo.pack(side="left", fill="x", expand=True, padx=(0, 14))
        self.entry_codigo.focus_set()
        self.entry_codigo.bind("<Return>", lambda e: self.enviar_codigo_para_ia())

        self.btn_enviar_cod = ctk.CTkButton(
            linha_cod,
            text="   Enviar Resposta  ↵   ",
            font=("Segoe UI", 15, "bold"),
            fg_color=COR_SUCESSO,
            hover_color=COR_SUCESSO_HOVER,
            text_color="#FFFFFF",
            corner_radius=12,
            height=52,
            command=self.enviar_codigo_para_ia
        )
        self.btn_enviar_cod.pack(side="right")

    def enviar_codigo_para_ia(self):
        resposta = self.entry_codigo.get().strip()
        if not resposta:
            self.falar("Digite sua resposta antes de enviar.")
            return

        self.entry_codigo.configure(state="disabled")
        self.btn_enviar_cod.configure(state="disabled")
        self.atualizar_status("⏳ Analisando sua resposta...", COR_DESTAQUE)
        self.falar("Analisando sua resposta.")

        tema = self.aula_atual["tema"]
        enunciado = self.aula_atual["desafio"]["enunciado"]

        def _avaliar():
            resultado = core_ia.avaliar_codigo_aluno(tema, enunciado, resposta)
            self.root.after(0, lambda: self._ao_receber_avaliacao(resultado))

        threading.Thread(target=_avaliar, daemon=True).start()

    def _ao_receber_avaliacao(self, resultado):
        if not resultado:
            self.atualizar_status("❌ Falha ao avaliar. Tente enviar novamente.", COR_ERRO)
            self.entry_codigo.configure(state="normal")
            self.btn_enviar_cod.configure(state="normal")
            return

        feedback = resultado["feedback_voz"]
        if resultado["acertou"]:
            self.atualizar_status(f"🎉 {feedback}", "#4ADE80")
            self.falar(f"Parabéns! {feedback}")
            self._mostrar_botao_concluir()
        else:
            self.atualizar_status(f"⚠️ {feedback}", COR_DESTAQUE)
            self.falar(feedback)
            self.entry_codigo.configure(state="normal")
            self.btn_enviar_cod.configure(state="normal")
            self.entry_codigo.focus_set()

    def _mostrar_botao_concluir(self):
        self._limpar_interacao()
        btn_novo = ctk.CTkButton(
            self.frame_interacao,
            text="Estudar Outro Tema  ↵",
            font=("Segoe UI", 16, "bold"),
            fg_color=COR_DESTAQUE,
            hover_color=COR_DESTAQUE_HOVER,
            text_color="#000000",
            corner_radius=14,
            height=54,
            command=self.mostrar_tela_inicial
        )
        btn_novo.pack(fill="x")
        btn_novo.focus_set()
        btn_novo.bind("<Return>", lambda e: self.mostrar_tela_inicial())


if __name__ == "__main__":
    root = ctk.CTk()
    app = EchoCodeApp(root)
    root.mainloop()