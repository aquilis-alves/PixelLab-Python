"""Classe Imagem - Projeto Final de Laboratório de Programação.

Representa um arquivo de imagem (.jpg ou .png) e encapsula a validação,
a abertura e o salvamento.

Dependência: pip install pillow
"""

import os

from PIL import Image, UnidentifiedImageError


class ImagemErro(Exception):
    """Erro genérico relacionado a uma imagem."""


class Imagem:
    EXTENSOES_VALIDAS = (".jpg", ".jpeg", ".png")

    def __init__(self, caminho):
        caminho = (caminho or "").strip().strip('"').strip("'")
        self._caminho = os.path.abspath(caminho)
        self._validar()

    # ---------- validação ----------
    def _validar(self):
        if not self.extensao_valida(self._caminho):
            raise ImagemErro(
                "Formato inválido. Use um arquivo .jpg ou .png."
            )
        if not os.path.isfile(self._caminho):
            raise ImagemErro(f"Arquivo não encontrado: {self._caminho}")
        try:
            with Image.open(self._caminho) as img:
                esperado = "PNG" if self.extensao == ".png" else "JPEG"
                if img.format != esperado:
                    raise ImagemErro("Formato da imagem incompatível.")
                img.load() 
        except (UnidentifiedImageError, OSError) as e:
            raise ImagemErro(f"Arquivo de imagem inválido ou corrompido: {e}")

    @classmethod
    def extensao_valida(cls, caminho):
        return os.path.splitext(caminho)[1].lower() in cls.EXTENSOES_VALIDAS

    # ---------- propriedades ----------
    @property
    def caminho(self):
        return self._caminho

    @property
    def nome(self):
        return os.path.basename(self._caminho)

    @property
    def nome_base(self):
        return os.path.splitext(self.nome)[0]

    @property
    def extensao(self):
        return os.path.splitext(self._caminho)[1].lower()

    @property
    def dimensoes(self):
        """Retorna (largura, altura)."""
        with Image.open(self._caminho) as img:
            return img.size

    # ---------- operações ----------
    def abrir(self):
        #Abre a imagem e devolve um objeto PIL.Image (cópia em memória).
        try:
            with Image.open(self._caminho) as img:
                return img.convert("RGB")
        except (UnidentifiedImageError, OSError) as e:
            raise ImagemErro(f"Não foi possível abrir a imagem: {e}")

    def salvar_resultado(self, imagem_pil, sufixo, diretorio=None):
        """Salva uma imagem filtrada como '<nome>_<sufixo><ext>'.

        Por padrão salva no diretório atual do programa. Retorna o caminho do arquivo salvo.
        """
        diretorio = diretorio or os.getcwd()
        extensao = ".png" if self.extensao == ".png" else ".jpg"
        destino = os.path.join(diretorio, f"{self.nome_base}_{sufixo}{extensao}")
        try:
            imagem_pil.save(destino)
        except (OSError, ValueError) as e:
            raise ImagemErro(f"Não foi possível salvar a imagem: {e}")
        return destino

    @classmethod
    def listar_diretorio(cls, diretorio=None):
        """Lista os arquivos .jpg/.png do diretório (padrão: o atual)."""
        diretorio = diretorio or os.getcwd()
        try:
            arquivos = os.listdir(diretorio)
        except OSError as e:
            raise ImagemErro(f"Não foi possível ler o diretório: {e}")
        return sorted(
            a for a in arquivos
            if cls.extensao_valida(a)
            and os.path.isfile(os.path.join(diretorio, a))
        )

    def __str__(self):
        largura, altura = self.dimensoes
        return f"{self.nome} ({largura}x{altura}, {self.extensao})"

    def __repr__(self):
        return f"Imagem({self._caminho!r})"
