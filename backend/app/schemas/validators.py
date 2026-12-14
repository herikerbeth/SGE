import re


def normalize_and_validate_cpf(value: str) -> str:
    digits = re.sub(r"\D", "", value or "")

    if len(digits) != 11:
        raise ValueError("CPF deve conter exatamente 11 dígitos numéricos.")

    # Rejeita sequências repetidas conhecidas (ex.: 00000000000, 11111111111...)
    if digits == digits[0] * 11:
        raise ValueError("CPF inválido.")

    # Cálculo do primeiro dígito verificador
    soma_1 = sum(int(digits[i]) * (10 - i) for i in range(9))
    resto_1 = (soma_1 * 10) % 11
    digito_1 = 0 if resto_1 == 10 else resto_1
    if digito_1 != int(digits[9]):
        raise ValueError("CPF inválido (dígito verificador incorreto).")

    # Cálculo do segundo dígito verificador
    soma_2 = sum(int(digits[i]) * (11 - i) for i in range(10))
    resto_2 = (soma_2 * 10) % 11
    digito_2 = 0 if resto_2 == 10 else resto_2
    if digito_2 != int(digits[10]):
        raise ValueError("CPF inválido (dígito verificador incorreto).")

    return digits