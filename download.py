import os
import urllib.error
import urllib.request


class Download:

    def __init__(self, pasta_destino="."):
        self.pasta_destino = pasta_destino

    def baixar(self, url):
        try:
            if not url.startswith(("http://", "https://")):
                raise ValueError(
                    "A URL precisa começar com http:// ou https://"
                )

            nome_arquivo = os.path.basename(url)

            if not nome_arquivo.lower().endswith((".jpg", ".png")):
                raise ValueError("O arquivo precisa ser .jpg ou .png")

            caminho_completo = os.path.join(self.pasta_destino, nome_arquivo)

            requisicao = urllib.request.Request(
                url, headers={"User-Agent": "Mozilla/5.0"}
            )
            with urllib.request.urlopen(requisicao) as resposta:
                dados = resposta.read()

            with open(caminho_completo, "wb") as arquivo:
                arquivo.write(dados)

            return caminho_completo

        except ValueError as erro:
            print(f"Erro na URL: {erro}")
        except urllib.error.URLError as erro:
            print(f"Erro ao baixar a imagem: {erro.reason}")
        except OSError as erro:
            print(f"Erro ao salvar o arquivo: {erro}")

        return None
