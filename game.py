import os
import tkinter as tk
import random
from PIL import Image, ImageTk
import pygame

class romance:
    def __init__(self, root):
        self.root = root
        self.root.title("Choices of Love")
        self.root.geometry("1280x720")
        self.root.minsize(800, 600)
        
        # Variáveis principais
        self.afinity_lucy = 0
        self.afinity_vittoria = 0
        self.day = 1
        self.visited_locations = set()
        self.choices_made = {}
        self.lucy_mood = "neutra"
        self.vittoria_mood = "neutra"
        self.currentscene = "inicio"
        
        # Inicio de controle de música
        pasta_atual = os.path.dirname(__file__) # para não ficar mudando o diretorio
        musica = os.path.join(pasta_atual, "trilha.mp3")
        pygame.mixer.init()
        pygame.mixer.music.load(musica)
        pygame.mixer.music.play(-1)

        self.lucy_img = {}
        self.vittoria_img = {}
        self.city_img = {}

        self.setup_ui()

    def setup_ui(self):
        self.creation_frame = tk.Frame(self.root, bg="#2c3e50")
        self.creation_frame.pack(fill=tk.BOTH, expand=True)

        # Divisão da tela: Esquerda (Menus) e Direita (Imagem)
        self.left_frame = tk.Frame(self.creation_frame, bg="#2c3e50")
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=40)

        self.right_frame = tk.Frame(self.creation_frame, bg="#2c3e50")
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # ==========================================
        # LADO ESQUERDO: MENUS (coloque no left_frame)
        # ==========================================
        tk.Label(self.left_frame, text="Crie sua Personagem", font=("Helvetica", 24), fg="white", bg="#2c3e50").pack(pady=30)

        tk.Label(self.left_frame, text="Nome:", fg="white", bg="#2c3e50", font=("Helvetica", 14)).pack()
        self.name_entry = tk.Entry(self.left_frame, font=("Helvetica", 12))
        self.name_entry.insert(0, "Letícia Luthor")
        self.name_entry.pack(pady=10)

        tk.Label(self.left_frame, text="Cor do Cabelo:", fg="white", bg="#2c3e50", font=("Helvetica", 14)).pack()
        self.hair_var = tk.StringVar(value="Preto")
        hair_options = ["Preto", "Loiro", "Ruivo"]
        tk.OptionMenu(self.left_frame, self.hair_var, *hair_options).pack(pady=10)

        tk.Label(self.left_frame, text="Cor dos Olhos:", fg="white", bg="#2c3e50", font=("Helvetica", 14)).pack()
        self.eyes_var = tk.StringVar(value="Preto")
        eyes_options = ["Preto", "Verde", "Azul"] 
        tk.OptionMenu(self.left_frame, self.eyes_var, *eyes_options).pack(pady=10)

        tk.Button(self.left_frame, text="Iniciar Jornada", font=("Helvetica", 14), command=self.start_game_ui).pack(pady=40)

        # ==========================================
        # LADO DIREITO: IMAGEM DA GAL GADOT
        # ==========================================
        self.preview_label = tk.Label(self.right_frame, bg="#2c3e50")
        self.preview_label.pack(pady=50)

        # Aqui vem a mágica! O 'trace_add' fica espionando as escolhas do jogador.
        # Quando a opção muda (write), ele chama a função self.atualizar_preview
        self.hair_var.trace_add("write", self.atualizar_preview)
        self.eyes_var.trace_add("write", self.atualizar_preview)
        
        # Chama a função uma vez manualmente só para carregar a primeira imagem padrão
        self.atualizar_preview()
        
    def atualizar_preview(self, *args):
        # 1. Pega as escolhas e transforma tudo em letra minúscula
        cabelo = self.hair_var.get().lower()
        olho = self.eyes_var.get().lower()
        
        # 2. Junta as duas palavras (ex: "preto" + "verde" + ".png" = "pretoverde.png")
        nome_arquivo = f"{cabelo}{olho}.png"
        
        # 3. Monta o caminho da pasta imgs
        pasta_atual = os.path.dirname(__file__)
        caminho_imagem = os.path.join(pasta_atual, "imgs", nome_arquivo)
        
        # 4. Carrega e exibe a imagem
        try:
            img_original = Image.open(caminho_imagem)
            # Ajuste os números abaixo (largura, altura) se a imagem ficar muito grande ou pequena
            img_redimensionada = img_original.resize((300, 400)) 
            foto = ImageTk.PhotoImage(img_redimensionada)
            
            self.preview_label.config(image=foto)
            self.preview_label.image = foto 
            
        except FileNotFoundError:
            # Mostra no painel de baixo se faltar alguma combinação
            print(f"Atenção: A imagem {nome_arquivo} não foi encontrada na pasta imgs!")


    def start_game_ui(self):
        self.player_name = self.name_entry.get()
        self.player_hair = self.hair_var.get()
        self.player_eyes = self.eyes_var.get()

        self.creation_frame.destroy()

        self.game_canvas = tk.Canvas(self.root, bg="black", highlightthickness=0)
        self.game_canvas.pack(fill=tk.BOTH, expand=True)

        self.dialog_frame = tk.Frame(self.root, bg="#1e1e1e", height=200)
        self.dialog_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.dialog_frame.pack_propagate(False)

        self.text_display = tk.Text(
            self.dialog_frame, wrap=tk.WORD, bg="#1e1e1e", fg="white",
            font=("Helvetica", 14), relief="flat", padx=20, pady=20
        )
        self.text_display.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.text_display.config(state=tk.DISABLED)

        self.options_frame = tk.Frame(self.dialog_frame, bg="#1e1e1e")
        self.options_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(0, 10))

        self.show_scene("inicio")


    def display_text(self, text):
        self.text_display.config(state=tk.NORMAL)
        self.text_display.delete(1.0, tk.END)
        self.text_display.insert(tk.END, text)
        self.text_display.config(state=tk.DISABLED)

    def clear_options(self):
        for widget in self.options_frame.winfo_children():
            widget.destroy()


    def add_option(self, text, action):
        btn = tk.Button(
            self.options_frame, text=text, command=action,
            bg="#4a7a8c", fg="white", font=("Helvetica", 12), cursor="hand2"
        )
        btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=10)


    def show_scene(self, scene_name):
        self.currentscene = scene_name
        self.clear_options()
        
        # Direcionador de cenas
        if scene_name == "inicio":
            self.scene_inicio()
        else:
            self.display_text("Cena em construção...")


    def scene_inicio(self):
        # Aqui o jogo usa o nome que o jogador digitou (self.player_name)
        historia = (
            f"Você é {self.player_name}, a CEO e herdeira da LuthorCorp.\n\n"
        )
        self.display_text(historia)

if __name__ == "__main__":
    root = tk.Tk()
    game = romance(root)
    root.mainloop()