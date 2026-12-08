"""Classe Principal - Projeto Final de Laboratório de Programação.

Mostra o menu e integra as classes Imagem, Download e os Filtros.
Dependência: pillow (pip install pillow)
"""

from Imagem import Imagem, ImagemErro
from download import Download
from filtros import (
    FiltroBlurred,
    FiltroCartoon,
    FiltroContorno,
    FiltroEscalaCinza,
    FiltroNegativo,
    FiltroPretoBranco,
)


class Principal:
    """Programa principal: coordena todas as outras classes."""

    def __init__(self):
        self.imagem = None  # imagem atualmente selecionada
        self.download = Download(".")
        # (nome mostrado no menu, sufixo do arquivo salvo, objeto do filtro)
        self.filtros = [
            ("Escala de Cinza", "cinza", FiltroEscalaCinza()),
            ("Preto e Branco", "pb", FiltroPretoBranco()),
            ("Cartoon", "cartoon", FiltroCartoon()),
            ("Foto Negativa", "negativo", FiltroNegativo()),
            ("Contorno", "contorno", FiltroContorno()),
            ("Blurred", "blurred", FiltroBlurred()),
        ]

    # ---------- entrada de dados ----------
    def ler_opcao(self, mensagem, minimo, maximo):
        """Lê um número inteiro entre minimo e maximo.

        Retorna None se a entrada for inválida.
        """
        texto = input(mensagem).strip()
        try:
            numero = int(texto)
        except ValueError:
            print("Entrada inválida! Digite apenas números.")
            return None

        if numero < minimo or numero > maximo:
            print(f"Opção inválida! Escolha entre {minimo} e {maximo}.")
            return None
        return numero

    @staticmethod
    def eh_url(texto):
        return texto.lower().startswith(("http://", "https://"))

    # ---------- menu ----------
    def mostrar_menu(self):
        if self.imagem is None:
            atual = "nenhuma"
        else:
            atual = self.imagem.nome

        print("\n" + "=" * 40)
        print("          FILTROS DE IMAGEM")
        print("=" * 40)
        print(f"Imagem selecionada: {atual}")
        print("1. Informar o caminho da imagem")
        print("2. Escolher o filtro a ser aplicado")
        print("3. Listar arquivos de imagens do diretório corrente")
        print("4. Sair")

    def executar(self):
        while True:
            self.mostrar_menu()
            try:
                opcao = self.ler_opcao("Escolha uma opção: ", 1, 4)
            except (EOFError, KeyboardInterrupt):
                print("\nEncerrando o programa.")
                break

            if opcao is None:
                continue

            try:
                if opcao == 1:
                    self.informar_imagem()
                elif opcao == 2:
                    self.escolher_filtro()
                elif opcao == 3:
                    self.listar_imagens()
                else:
                    print("Encerrando o programa. Até logo!")
                    break
            except (EOFError, KeyboardInterrupt):
                print("\nOperação cancelada.")

    # ---------- opção 1 ----------
    def informar_imagem(self):
        entrada = input("Caminho local ou URL da imagem: ").strip()
        entrada = entrada.strip('"').strip("'")

        if entrada == "":
            print("Nenhum caminho informado.")
            return

        if self.eh_url(entrada):
            print("URL detectada. Baixando a imagem...")
            caminho = self.download.baixar(entrada)
            if caminho is None:
                # a classe Download já mostrou o erro
                return
            print(f"Imagem baixada em: {caminho}")
        else:
            caminho = entrada

        try:
            self.imagem = Imagem(caminho)
            print(f"Imagem carregada: {self.imagem}")
        except ImagemErro as erro:
            print(f"Erro: {erro}")

    # ---------- opção 2 ----------
    def escolher_filtro(self):
        if self.imagem is None:
            print("Primeiro informe uma imagem (opção 1).")
            return

        print("\nFiltros disponíveis:")
        for i, (nome, sufixo, filtro) in enumerate(self.filtros, start=1):
            print(f"{i}. {nome}")
        print("0. Voltar")

        escolha = self.ler_opcao("Escolha o filtro: ", 0, len(self.filtros))
        if escolha is None or escolha == 0:
            return

        nome, sufixo, filtro = self.filtros[escolha - 1]

        try:
            original = self.imagem.abrir()
            resultado = filtro.aplicar(original)
            destino = self.imagem.salvar_resultado(resultado, sufixo)
            print(f"Filtro '{nome}' aplicado! Salvo em: {destino}")
        except ImagemErro as erro:
            print(f"Erro: {erro}")
        except (TypeError, ValueError, OSError) as erro:
            print(f"Erro ao aplicar o filtro: {erro}")

    # ---------- opção 3 ----------
    def listar_imagens(self):
        try:
            arquivos = Imagem.listar_diretorio()
        except ImagemErro as erro:
            print(f"Erro: {erro}")
            return

        if len(arquivos) == 0:
            print("Nenhuma imagem .jpg ou .png no diretório atual.")
            return

        print("\nImagens no diretório atual:")
        for i, nome in enumerate(arquivos, start=1):
            print(f"{i}. {nome}")


if __name__ == "__main__":
    programa = Principal()
    programa.executar()