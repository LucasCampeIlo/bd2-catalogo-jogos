"""Funções auxiliares para ler dados do teclado com validação."""


def ler_texto(mensagem, padrao=None, obrigatorio=True):
    """Lê um texto. Com padrao, Enter mantém o valor atual."""
    while True:
        texto = input(mensagem).strip()
        if texto:
            return texto
        if padrao is not None:
            return padrao
        if not obrigatorio:
            return ""
        print("  Campo obrigatório.")


def ler_int(mensagem, minimo, maximo, padrao=None):
    """Lê um inteiro entre minimo e maximo."""
    while True:
        texto = input(mensagem).strip()
        if not texto and padrao is not None:
            return padrao
        try:
            numero = int(texto)
        except ValueError:
            print("  Digite um número inteiro.")
            continue
        if minimo <= numero <= maximo:
            return numero
        print(f"  Digite um valor entre {minimo} e {maximo}.")


def ler_float(mensagem, minimo, maximo, padrao=None):
    """Lê um número decimal (aceita vírgula) entre minimo e maximo."""
    while True:
        texto = input(mensagem).strip().replace(",", ".")
        if not texto and padrao is not None:
            return padrao
        try:
            numero = float(texto)
        except ValueError:
            print("  Digite um número, por exemplo 59.90")
            continue
        if minimo <= numero <= maximo:
            return numero
        print(f"  Digite um valor entre {minimo} e {maximo}.")


def confirmar(mensagem):
    return input(f"{mensagem} (s/n): ").strip().lower() == "s"


def moeda(valor):
    texto = f"{float(valor):,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")
