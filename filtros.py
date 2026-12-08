from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps


class FiltroBase:
    # classe base pra nao precisar repetir as funcoes auxiliares em cada filtro

    #FUNCOES AUXILIARES

    @staticmethod
    def _validar(imagem):
        """
        Valida a imagem :D
        """
        if not isinstance(imagem, Image.Image):
            raise TypeError("A imagem deve ser um objeto PIL.Image.Image.")

    @staticmethod
    def _separar_alpha(imagem):
        """
        Converte para RGB e guarda o canal alpha
        """

        alpha = None

        if imagem.mode in ("RGBA", "LA") or (imagem.mode == "P" and "transparency" in imagem.info):
            alpha = imagem.convert("RGBA").getchannel("A")

        return imagem.convert("RGB"), alpha

    @staticmethod
    def _restaurar_alpha(imagem_rgb, alpha):
        """
        Devolve o canal Alpha para a imagem (se ela tiver alpha)
        """

        if alpha is not None:
            imagem_rgb.putalpha(alpha)
        return imagem_rgb

    @staticmethod
    def _detectar_bordas(cinza):
        """Detecta bordas em uma imagem em tons de cinza (bordas = claro)"""

        bordas = cinza.filter(ImageFilter.FIND_EDGES)

        # Removendo a moldura falsa criada pelo Pillow
        largura, altura = bordas.size
        ImageDraw.Draw(bordas).rectangle(
            (0, 0, largura - 1, altura - 1), outline=0, width=2
        )
        return bordas


#FUNCOES DE FILTRO:

class FiltroCartoon(FiltroBase):
    # numero de cores da paleta do cartoon (menos = mais chapado).
    NUM_CORES_CARTOON = 12
    # se o prixel for mais escuro que o redor, vira traco preto (menos = mais tracos).
    LIMIAR_LINHA = 8
    # tamanho pra achar os tracos do cartoon (mais = traco mais grosso).
    RAIO_VIZINHANCA_LINHA = 4
    # forca das cores do cartoon, nesse caso ela ficam 30% mais vivas
    SATURACAO_CARTOON = 1.3

    def aplicar(self, imagem):
        """
        Filtro Cartoon:
            Vai suavizar as cores e criar bordas pretas.

            Nao tenho vergonha de falar que pedi ajuda dos chatGPT aqui,
            o primeiro efeito cartoon ficou muito feio, e parece que
            o Pillow 9.1 tem ums funcoes mais elaboradas para melhorar.
        """

        self._validar(imagem)
        rgb, alpha = self._separar_alpha(imagem)

        # Suaviza as texturas (duas vezes pra ficar bem lisinho)
        suavizada = rgb
        for _ in range(2):
            suavizada = suavizada.filter(ImageFilter.MedianFilter(size=5))

        # Reduz a imagem pra poucas cores, isso que da o efeito chapado de desenho animado
        paleta = suavizada.quantize(
            colors=self.NUM_CORES_CARTOON,
            method=Image.Quantize.MEDIANCUT,
            dither=Image.Dither.NONE,
        )

        # Junta os pixels soltos na cor que mais aparece
        paleta = paleta.filter(ImageFilter.ModeFilter(size=5))
        cores = paleta.convert("RGB")

        # Deixa as cores mais vivas
        cores = Image.blend(ImageOps.grayscale(cores).convert("RGB"), cores, self.SATURACAO_CARTOON)

        # Consegue os tracos: pixel bem mais escuro que a vizinhanca vira linha preta
        cinza = ImageOps.grayscale(rgb).filter(ImageFilter.MedianFilter(size=5))
        media_local = cinza.filter(ImageFilter.BoxBlur(self.RAIO_VIZINHANCA_LINHA))
        mais_escuro = ImageChops.subtract(media_local, cinza)
        linhas = mais_escuro.point(lambda p: 0 if p >= self.LIMIAR_LINHA else 255)

        # Agora e so colocar as linhas em cima da imagem com apenas as cores
        resultado = ImageChops.multiply(cores, linhas.convert("RGB"))
        return self._restaurar_alpha(resultado, alpha)


class FiltroNegativo(FiltroBase):
    def aplicar(self, imagem):
        """
        Filtro Negativo:
            Inverte as cores da imagem.
        """

        self._validar(imagem)
        rgb, alpha = self._separar_alpha(imagem)

        # O Pillow ja tem essa operacao, so aplicar na imagem
        resultado = ImageOps.invert(rgb)
        return self._restaurar_alpha(resultado, alpha)


class FiltroContorno(FiltroBase):
    def aplicar(self, imagem):
        """
        Modo Contorno:
            Realca apenas as bordas.
        """
        self._validar(imagem)
        rgb, alpha = self._separar_alpha(imagem)

        # Suaviza levemente para que nao deixe a imagem "suja".
        cinza = ImageOps.grayscale(rgb).filter(ImageFilter.MedianFilter(size=3))
        bordas = self._detectar_bordas(cinza)
        bordas = ImageOps.autocontrast(bordas, cutoff=1)

        resultado = ImageOps.invert(bordas).convert("RGB")
        return self._restaurar_alpha(resultado, alpha)


class FiltroEscalaCinza(FiltroBase):
    def aplicar(self, imagem):
        """
        Escala de Cinza:
            Mantem so a luminosidade
        """
        self._validar(imagem)
        rgb, alpha = self._separar_alpha(imagem)

        # tira as cores da imagem e deixa apenas os tons de cinza
        cinza = ImageOps.grayscale(rgb)

        # volta pra RGB pra manter o mesmo formato dos outros filtros
        resultado = cinza.convert("RGB")

        # devolve a imagem com a transparencia que ela tinha antes
        return self._restaurar_alpha(resultado, alpha)


class FiltroPretoBranco(FiltroBase):
    def aplicar(self, imagem):
        """
        Preto e Branco:
            Cada pixel vira apenas preto ou branco (sem tons de cinza).
        """
        self._validar(imagem)
        rgb, alpha = self._separar_alpha(imagem)

        # primeiro passo a imagem pra cinza pra poder comparar a luminosidade
        cinza = ImageOps.grayscale(rgb)

        # usei 128 como limite, abaixo disso o pixel fica preto e a partir disso fica branco
        # o point aplica essa regra em cada pixel da imagem
        resultado = cinza.point(lambda p: 0 if p < 128 else 255)

        # volta pra RGB e recupera a transparencia da imagem
        resultado = resultado.convert("RGB")
        return self._restaurar_alpha(resultado, alpha)


class FiltroBlurred(FiltroBase):
    def aplicar(self, imagem):
        """
        Modo Blurred:
            Desfoque gaussiano, que borra a imagem toda.
        """
        self._validar(imagem)
        rgb, alpha = self._separar_alpha(imagem)

        # o GaussianBlur suaviza os detalhes da imagem, deixando ela borrada
        # coloquei o raio em 3, quanto maior esse valor mais borrada a imagem fica
        resultado = rgb.filter(ImageFilter.GaussianBlur(radius=3))

        # recupera a transparencia original e retorna a imagem com o filtro
        return self._restaurar_alpha(resultado, alpha)
