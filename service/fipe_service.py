import requests


class FipeService:
    """Integração simples com BrasilAPI para consulta de preço por código FIPE."""

    BASE_URL = "https://brasilapi.com.br/api/fipe"

    @staticmethod
    def consultar_preco_por_codigo(codigo_fipe: str):
        try:
            if not codigo_fipe:
                raise ValueError("Informe o código FIPE. Exemplo: 001004-9.")
            url = f"{FipeService.BASE_URL}/preco/v1/{codigo_fipe}"
            resposta = requests.get(url, timeout=10)
            resposta.raise_for_status()
            dados = resposta.json()
            if isinstance(dados, list) and dados:
                return True, dados[0]
            if isinstance(dados, dict):
                return True, dados
            return False, "Nenhum valor FIPE encontrado para o código informado."
        except Exception as erro:
            return False, f"Erro ao consultar FIPE: {erro}"

    @staticmethod
    def listar_marcas(tipo_veiculo="carros"):
        try:
            url = f"{FipeService.BASE_URL}/marcas/v1/{tipo_veiculo}"
            resposta = requests.get(url, timeout=10)
            resposta.raise_for_status()
            return True, resposta.json()
        except Exception as erro:
            return False, f"Erro ao listar marcas FIPE: {erro}"
