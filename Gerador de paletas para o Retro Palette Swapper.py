import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageDraw
import traceback

try:
    from PIL import Image
except ImportError:
    import sys
    print("ERRO: Biblioteca 'Pillow' ausente.")
    sys.exit()

def extrair_cores_unicas(caminho_imagem):
    try:
        with Image.open(caminho_imagem) as img:
            img_rgb = img.convert('RGB')
            pixels = list(img_rgb.getdata())
            #separa as cores e preserva na ordem em que as imagens são inseridas
            cores_unicas = sorted(list(set(pixels)))
            return cores_unicas
    except Exception as e:
        print(f"Erro ao processar o sprite (imagem): {e}")
        return []

class AppExtratorCores:
    def __init__(self, root):
        self.root = root
        self.root.title("Gerador de Paletas de Cores - V. 1.0")
        self.root.geometry("800x600")
        
        #mantém uma lista das paletas
        self.todas_as_paletas = []
        
        #base para os botões
        frame_botoes = tk.Frame(root, pady=10)
        frame_botoes.pack(fill=tk.X)
        
        #desenha o botão de inserir imagens
        self.btn_adicionar = tk.Button(
            frame_botoes, text="INSERIR SPRITE/IMAGEM", command=self.adicionar_imagem,
            font=("Arial", 8, "bold"), bg="#d4edda", fg="#155724"
        )
        self.btn_adicionar.pack(side=tk.LEFT, padx=10)
        
        #desenha o botão de salvar a paleta
        self.btn_salvar = tk.Button(
            frame_botoes, text="SALVAR", command=self.salvar_paleta_imagem,
            font=("Arial", 8, "bold"), bg="#cce5ff", fg="#004085"
        )
        self.btn_salvar.pack(side=tk.LEFT, padx=10)
        
        #desenha o botão de limpar a lista de paletas para recomeçar do 0
        self.btn_limpar = tk.Button(
            frame_botoes, text="RESETAR", command=self.limpar_tudo,
            font=("Arial", 8), bg="#f8d7da", fg="#721c24"
        )
        self.btn_limpar.pack(side=tk.RIGHT, padx=10)
        
        #cria um scroll caso a lista de paletas fique muito grande
        self.frame_master = tk.Frame(root)
        self.frame_master.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(self.frame_master)
        self.scroll_v = ttk.Scrollbar(self.frame_master, orient="vertical", command=self.canvas.yview)
        self.scroll_h = ttk.Scrollbar(self.frame_master, orient="horizontal", command=self.canvas.xview)
        
        #frame com as colunas lado a lado
        self.columns_container = tk.Frame(self.canvas)
        
        self.columns_container.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.columns_container, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scroll_v.set, xscrollcommand=self.scroll_h.set)
        
        #posicionamento do canvas e scrollbars
        self.scroll_v.pack(side=tk.RIGHT, fill=tk.Y)
        self.scroll_h.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def adicionar_imagem(self):
        caminho_arquivo = filedialog.askopenfilename(
            filetypes=[("Imagens PNG", "*.png"), ("Todas as imagens", "*.*")]
        )
        
        if not caminho_arquivo:
            return
            
        cores = extrair_cores_unicas(caminho_arquivo)
        if not cores:
            messagebox.showerror("Erro", "Não foi possível extrair cores desta imagem.\nVerifique se o arquivo inserido é suportado.")
            return
            
        self.todas_as_paletas.append(cores)
        
        nome_arquivo = caminho_arquivo.split("/")[-1]
        
        coluna_frame = tk.Frame(self.columns_container, bd=1, relief=tk.SOLID, padx=5, pady=5)
        coluna_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, anchor="n")
        
        lbl_titulo = tk.Label(coluna_frame, text=f"{nome_arquivo}\n({len(cores)} cores)", font=("Arial", 9, "bold"), wraplength=120)
        lbl_titulo.pack(pady=5)
        
        # Adiciona a lista de cores na interface da coluna
        for rgb in cores:
            hex_cor = '#{:02x}{:02x}{:02x}'.format(*rgb)
            
            linha = tk.Frame(coluna_frame, pady=2)
            linha.pack(fill=tk.X, anchor="w")
            
            # Bloco visual na interface (tamanho confortável para o olho humano)
            bloco = tk.Frame(linha, width=25, height=15, bg=hex_cor)
            bloco.pack(side=tk.LEFT, padx=2)
            bloco.pack_propagate(False)
            
            lbl_cor = tk.Label(linha, text=hex_cor.upper(), font=("Consolas", 8))
            lbl_cor.pack(side=tk.LEFT, padx=2)

    def salvar_paleta_imagem(self):
        if not self.todas_as_paletas:
            messagebox.showwarning("Nota", "Insira ao menos uma imagem antes de tentar salvar a paleta.")
            return
            
        #define as dimensões da imagem de saída
        largura = len(self.todas_as_paletas) #1px por coluna (quantidade de imagens)
        altura = max(len(paleta) for paleta in self.todas_as_paletas) #altura baseada na maior paleta
        
        #cria uma nova imagem transparente de tamanho exato X por Y pixels
        imagem_saida = Image.new("RGBA", (largura, altura), (0, 0, 0, 0))
        pixels_saida = imagem_saida.load()
        
        #desenha pixel por pixel (cada coluna corresponde a uma imagem inserida)
        for x, paleta in enumerate(self.todas_as_paletas):
            for y, cor_rgb in enumerate(paleta):
                #desenha o pixel correspondente à cor (R, G, B, Alpha=255)
                pixels_saida[x, y] = (cor_rgb[0], cor_rgb[1], cor_rgb[2], 255)
        
        #abre caixa de diálogo para salvar o arquivo
        caminho_salvar = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("Imagem PNG", "*.png")],
            title="Salvar a paleta de cores"
        )
        
        if caminho_salvar:
            try:
                imagem_saida.save(caminho_salvar)
                messagebox.showinfo("Sucesso", f"Paleta gerada com sucesso!\nDimensões: {largura}x{altura}.\nCaminho: {caminho_salvar}")
            except Exception as e:
                messagebox.showerror("Falha", f"Ocorreu um erro: {e}")

    def limpar_tudo(self):
        self.todas_as_paletas.clear()
        for widget in self.columns_container.winfo_children():
            widget.destroy()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = AppExtratorCores(root)
        root.mainloop()
    except Exception as e:
        print("\n--- OCORREU UM ERRO NO SCRIPT ---")
        traceback.print_exc()
        input("\nAperte Enter para sair...")