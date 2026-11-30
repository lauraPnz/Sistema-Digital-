import numpy as np


# =====================================================================
# 1. DEMODULAÇÃO DIGITAL (BPSK, QPSK, 16-QAM)
# =====================================================================
def demodular_bpsk(rx: np.ndarray) -> np.ndarray:
    """Demodulação BPSK coerente."""
    return np.where(np.real(rx) >= 0, 1.0, -1.0)


def demodular_qpsk(rx: np.ndarray, pad: int) -> np.ndarray:
    """Demodulação QPSK por quadrante."""
    simbolos = np.empty(len(rx) * 2, dtype=float)
    simbolos[0::2] = np.where(np.real(rx) >= 0, 1.0, -1.0)
    simbolos[1::2] = np.where(np.imag(rx) >= 0, 1.0, -1.0)
    return simbolos[:-pad] if pad > 0 else simbolos


def _pam4_demap(valores: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Demapeia valores reais PAM-4 de volta para dois símbolos (-1/+1)."""
    b0 = np.where(valores >= 0.0, 1.0, -1.0)
    b1 = np.where(np.abs(valores) <= 2.0, 1.0, -1.0)
    return b0, b1


def demodular_16qam(rx: np.ndarray, pad: int) -> np.ndarray:
    """Demodulação 16-QAM por fatiamento de eixos I e Q."""
    escala = np.sqrt(20.0)
    I_rx = np.real(rx) * escala
    Q_rx = np.imag(rx) * escala

    i0, i1 = _pam4_demap(I_rx)
    q0, q1 = _pam4_demap(Q_rx)

    simbolos = np.empty(len(rx) * 4, dtype=float)
    simbolos[0::4] = i0
    simbolos[1::4] = i1
    simbolos[2::4] = q0
    simbolos[3::4] = q1
    return simbolos[:-pad] if pad > 0 else simbolos


# =====================================================================
# 2. DECODIFICAÇÃO DE CANAL / LINHA
# =====================================================================
def decodificar_nrz(sinal: np.ndarray) -> np.ndarray:
    """Decodificador NRZ Polar por limiar zero."""
    return np.where(sinal >= 0, 1, 0)


def decodificar_manchester(sinal: np.ndarray) -> np.ndarray:
    """Decodificação por diferença de meio-bit ((s[0] - s[1]) >= 0 -> 1)."""
    pares = sinal.reshape(-1, 2)
    return np.where((pares[:, 0] - pares[:, 1]) >= 0, 1, 0)


# =====================================================================
# 3. CONVERSÃO BINÁRIO -> ASCII E CÁLCULO DE BER
# =====================================================================
def bits_para_texto(bits: np.ndarray) -> str:
    """Converte um array de bits de volta para string ASCII."""
    n_bytes = len(bits) // 8
    bits = bits[: n_bytes * 8]
    chars = []
    for i in range(0, len(bits), 8):
        val = int("".join(map(str, bits[i : i + 8])), 2)
        chars.append(chr(val) if 32 <= val <= 126 else "?")
    return "".join(chars)


def calcular_ber(bits_tx: np.ndarray, bits_rx: np.ndarray) -> tuple[int, float]:
    """Retorna a quantidade de bits errados e a Taxa de Erro de Bits (BER)."""
    erros = int(np.sum(bits_tx != bits_rx))
    ber = erros / len(bits_tx)
    return erros, ber
