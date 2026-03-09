import os
import tkinter as tk
import random
from PIL import Image, ImageTk
import pygame

class romance:
    def __init__(self, root):
        self.root = root
        self.root.title("Choices of Love")
        self.root.geometry("1280x720") # Começa menor, mas pode redimensionar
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
        
        # Controle de música
        pasta_atual = os.path.dirname(__file__)
        musica = os.path.join(pasta_atual, "trilha.mp3")
        pygame.mixer.init()
        pygame.mixer.music.load(musica)
        pygame.mixer.music.play(-1)

        self.setup_ui()
        
        self.typing_id = None 
        self.full_current_text = ""
        self.current_char_index = 0
        self.text_speed = 30 

        try:
            som_path = os.path.join(pasta_atual, "teclado.wav") 
            self.som_texto = pygame.mixer.Sound(som_path)
            self.som_texto.set_volume(0.3)
        except:
            self.som_texto = None

    def setup_ui(self):
        self.creation_canvas = tk.Canvas(self.root, highlightthickness=0)
        self.creation_canvas.pack(fill=tk.BOTH, expand=True)

        pasta_atual = os.path.dirname(__file__)

        try:
            self.original_creation_bg = Image.open(os.path.join(pasta_atual, "telainicial.jpg"))
            self.original_moldura = Image.open(os.path.join(pasta_atual, "moldura.png"))
        except:
            self.original_creation_bg = Image.new('RGB', (1920, 1080), color='#2c3e50')
            self.original_moldura = None

        self.bg_creation_id = self.creation_canvas.create_image(0, 0, anchor=tk.NW)

        self.overlay_id = self.creation_canvas.create_image(0, 0, anchor=tk.CENTER)
        
        self.titulo_id = self.creation_canvas.create_text(0, 0, font=("Georgia", 35, "bold"), fill="#f4e4bc")
        
        # Esquerda
        self.txt_nome_id = self.creation_canvas.create_text(0, 0, text="NOME:", font=("Georgia", 16), fill="#f4e4bc")
        self.name_entry = tk.Entry(self.root, font=("Helvetica", 14), bg="#1a1a1a", fg="white", insertbackground="white", relief="flat", justify="center")
        self.name_entry.insert(0, "Letícia Luthor")
        self.name_win = self.creation_canvas.create_window(0, 0, window=self.name_entry)

        self.txt_cabelo_id = self.creation_canvas.create_text(0, 0, text="COR DO CABELO:", font=("Georgia", 16), fill="#f4e4bc")
        self.hair_var = tk.StringVar(value="Preto")
        self.hair_menu = tk.OptionMenu(self.root, self.hair_var, "Preto", "Loiro", "Ruivo")
        self.hair_menu.config(bg="#1a1a1a", fg="white", font=("Helvetica", 12), relief="flat", highlightthickness=0)
        self.hair_win = self.creation_canvas.create_window(0, 0, window=self.hair_menu)

        self.txt_olhos_id = self.creation_canvas.create_text(0, 0, text="COR DOS OLHOS:", font=("Georgia", 16), fill="#f4e4bc")
        self.eyes_var = tk.StringVar(value="Preto")
        self.eyes_menu = tk.OptionMenu(self.root, self.eyes_var, "Preto", "Verde", "Azul")
        self.eyes_menu.config(bg="#1a1a1a", fg="white", font=("Helvetica", 12), relief="flat", highlightthickness=0)
        self.eyes_win = self.creation_canvas.create_window(0, 0, window=self.eyes_menu)

        self.btn_iniciar = tk.Button(self.root, text="INICIAR JORNADA", font=("Georgia", 14, "bold"), bg="#8b0000", fg="#f4e4bc", relief="raised", command=self.start_game_ui)
        self.btn_win = self.creation_canvas.create_window(0, 0, window=self.btn_iniciar)

        # Direita
        self.preview_image_id = self.creation_canvas.create_image(0, 0, anchor=tk.CENTER)
        self.moldura_id = self.creation_canvas.create_image(0, 0, anchor=tk.CENTER)

        self.creation_canvas.bind("<Configure>", self.resize_creation_ui)
        self.hair_var.trace_add("write", self.atualizar_preview)
        self.eyes_var.trace_add("write", self.atualizar_preview)
        
        self.atualizar_preview()

    def resize_creation_ui(self, event):
        w, h = event.width, event.height
        
        # Fundo Principal
        img_bg = self.original_creation_bg.resize((w, h), Image.Resampling.LANCZOS)
        self.current_creation_bg = ImageTk.PhotoImage(img_bg)
        self.creation_canvas.itemconfig(self.bg_creation_id, image=self.current_creation_bg)

        # Retângulo Opaco
        overlay_w, overlay_h = int(w * 0.8), int(h * 0.7)
        overlay_img = Image.new('RGBA', (overlay_w, overlay_h), (0, 0, 0, 160)) # 160 é a opacidade
        self.overlay_tk = ImageTk.PhotoImage(overlay_img)
        self.creation_canvas.itemconfig(self.overlay_id, image=self.overlay_tk)
        self.creation_canvas.coords(self.overlay_id, w//2, h//2)

        self.creation_canvas.itemconfig(self.titulo_id, text="CRIAÇÃO DE PERSONAGEM")
        self.creation_canvas.coords(self.titulo_id, w//2, h * 0.2)

        esq_x = w * 0.35
        dir_x = w * 0.65
        center_y = h * 0.5

        # Coluna Esquerda
        self.creation_canvas.coords(self.txt_nome_id, esq_x, h * 0.35)
        self.creation_canvas.coords(self.name_win, esq_x, h * 0.40)
        self.creation_canvas.coords(self.txt_cabelo_id, esq_x, h * 0.50)
        self.creation_canvas.coords(self.hair_win, esq_x, h * 0.55)
        self.creation_canvas.coords(self.txt_olhos_id, esq_x, h * 0.65)
        self.creation_canvas.coords(self.eyes_win, esq_x, h * 0.70)
        self.creation_canvas.coords(self.btn_win, w//2, h * 0.85)

        # Coluna Direita
        self.creation_canvas.coords(self.preview_image_id, dir_x, center_y)
        self.creation_canvas.coords(self.moldura_id, dir_x, center_y)

        if self.original_moldura:
            m_h = int(h * 0.6)
            m_w = int(m_h * 0.75)
            img_m = self.original_moldura.resize((m_w, m_h), Image.Resampling.LANCZOS)
            self.moldura_tk = ImageTk.PhotoImage(img_m)
            self.creation_canvas.itemconfig(self.moldura_id, image=self.moldura_tk)
        
        self.atualizar_preview()

    def atualizar_preview(self, *args):
        w_canvas = self.creation_canvas.winfo_width()
        h_canvas = self.creation_canvas.winfo_height()
        
        cabelo = self.hair_var.get().lower()
        olho = self.eyes_var.get().lower()
        nome_arquivo = f"{cabelo}{olho}.png"

        pasta_atual = os.path.dirname(__file__)
        caminho_imagem = os.path.join(pasta_atual, "imgs", nome_arquivo)
        try:
            img_original = Image.open(caminho_imagem)
            foto_h = int(h_canvas * 0.38)
            foto_w = int(foto_h * 0.7)
            img_redim = img_original.resize((foto_w, foto_h), Image.Resampling.LANCZOS) 
            self.foto_preview = ImageTk.PhotoImage(img_redim)
            self.creation_canvas.itemconfig(self.preview_image_id, image=self.foto_preview)
        except:
            pass

    def start_game_ui(self):
        self.player_name = self.name_entry.get()
        self.player_hair = self.hair_var.get()
        self.player_eyes = self.eyes_var.get()
        pygame.mixer.music.set_volume(0.3)
        self.creation_canvas.destroy()

        self.game_canvas = tk.Canvas(self.root, bg="black", highlightthickness=0)
        self.game_canvas.pack(fill=tk.BOTH, expand=True)
        self.game_canvas.bind("<Configure>", self.resize_background)

        self.dialog_frame = tk.Frame(self.root, bg="#1e1e1e", height=250)
        self.dialog_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.dialog_frame.pack_propagate(False)

        self.text_display = tk.Text(
            self.dialog_frame, wrap=tk.WORD, bg="#1e1e1e", fg="white",
            font=("Helvetica", 14), relief="flat", padx=20, pady=20
        )
        self.text_display.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.text_display.config(state=tk.DISABLED)
        self.text_display.bind("<Button-1>", self.skip_text) 

        self.options_frame = tk.Frame(self.dialog_frame, bg="#1e1e1e")
        self.options_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(0, 10))

        self.show_scene("inicio")

    def display_text(self, text):
        if self.typing_id is not None:
            self.root.after_cancel(self.typing_id)
            self.typing_id = None
            if self.som_texto:
                self.som_texto.stop()

        self.text_display.config(state=tk.NORMAL)
        self.text_display.delete(1.0, tk.END)
        self.text_display.config(state=tk.DISABLED)

        self.full_current_text = text
        self.current_char_index = 0

        if self.som_texto:
            self.som_texto.play(loops=-1)

        self.type_next_char()
        
    def type_next_char(self):
        if self.current_char_index < len(self.full_current_text):
            char = self.full_current_text[self.current_char_index]
            self.text_display.config(state=tk.NORMAL)
            self.text_display.insert(tk.END, char)
            self.text_display.see(tk.END) 
            self.text_display.config(state=tk.DISABLED)
            self.current_char_index += 1
            self.typing_id = self.root.after(self.text_speed, self.type_next_char)
        else:
            self.typing_id = None
            if self.som_texto:
                self.som_texto.stop()
                
    def skip_text(self, event=None):
        if self.typing_id is not None:
            self.root.after_cancel(self.typing_id)
            self.typing_id = None
            self.text_display.config(state=tk.NORMAL)
            self.text_display.delete(1.0, tk.END)
            self.text_display.insert(tk.END, self.full_current_text)
            self.text_display.see(tk.END)
            self.text_display.config(state=tk.DISABLED)
            if self.som_texto:
                self.som_texto.stop()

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
        if scene_name == "inicio":
            self.scene_inicio()
        else:
            self.display_text("Cena em construção...")
            
    def set_background(self, nome_imagem):
        pasta_atual = os.path.dirname(__file__)
        caminho_imagem = os.path.join(pasta_atual, "ambientes", nome_imagem)
        try:
            self.original_bg_img = Image.open(caminho_imagem)
            self.game_canvas.delete("all")
            self.bg_image_id = self.game_canvas.create_image(0, 0, anchor=tk.NW)
            # Forçar um primeiro resize para o tamanho atual da janela
            self.resize_background(None)
        except FileNotFoundError:
            print(f"Erro ao carregar fundo: {nome_imagem}")

    def resize_background(self, event=None):
        if hasattr(self, 'original_bg_img'):
            largura = event.width if event else self.root.winfo_width()
            altura = event.height if event else self.root.winfo_height()
            if largura > 1 and altura > 1:
                img_redimensionada = self.original_bg_img.resize((largura, altura), Image.Resampling.LANCZOS)
                self.current_bg = ImageTk.PhotoImage(img_redimensionada)
                self.game_canvas.itemconfig(self.bg_image_id, image=self.current_bg)

    def scene_inicio(self):
        self.set_background("quartoleticia.png")
        historia = (
            f"Você é {self.player_name}, a CEO e herdeira da LuthorCorp.\n\n"
            f"Com um dia difícil pela frente, você se prepara para ir ao escritório, mas antes de sair, você decide passar na cafeteria no caminho."
        )
        self.display_text(historia)

if __name__ == "__main__":
    root = tk.Tk()
    game = romance(root)
    root.mainloop()