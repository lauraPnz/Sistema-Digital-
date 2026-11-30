import numpy as np


# =====================================================================
# 1. CONVERSÃO ASCII -> BINÁRIO
# =====================================================================
def texto_para_bits(texto: str) -> np.ndarray:
    """Converte uma string ASCII em um array NumPy de bits (0s e 1s)."""
    bits = []
    for char in texto:
        bits.extend([int(b) for b in format(ord(char), "08b")])
    return np.array(bits, dtype=int)


# =====================================================================
# 2. CODIFICAÇÃO DE CANAL / LINHA
# =====================================================================
def codificar_nrz(bits: np.ndarray) -> np.ndarray:
    """NRZ Polar: 0 -> -1, 1 -> +1."""
    return np.where(bits == 1, 1.0, -1.0)


def codificar_manchester(bits: np.ndarray) -> np.ndarray:
    """Manchester (IEEE 802.3): 0 -> [-1, +1], 1 -> [+1, -1]."""
    codificado = np.empty(len(bits) * 2, dtype=float)
    codificado[0::2] = np.where(bits == 1, 1.0, -1.0)
    codificado[1::2] = np.where(bits == 1, -1.0, 1.0)
    return codificado


# =====================================================================
# 3. MODULAÇÃO DIGITAL (BPSK, QPSK, 16-QAM)
# =====================================================================
def _agrupar_simbolos(simbolos: np.ndarray, k: int) -> tuple[np.ndarray, int]:
    """Agrupa símbolos em blocos de tamanho k, completando com -1.0 se necessário."""
    resto = len(simbolos) % k
    pad = (k - resto) % k
    if pad > 0:
        simbolos = np.append(simbolos, np.full(pad, -1.0))
    return simbolos.reshape(-1, k), pad


def modular_bpsk(simbolos_linha: np.ndarray) -> np.ndarray:
    """BPSK: 1 bit/símbolo (-1 ou +1)."""
    return simbolos_linha.astype(complex)


def modular_qpsk(simbolos_linha: np.ndarray) -> tuple[np.ndarray, int]:
    """QPSK: 2 bits/símbolo normalizado para energia unitária."""
    grupos, pad = _agrupar_simbolos(simbolos_linha, 2)
    tx = (grupos[:, 0] + 1j * grupos[:, 1]) / np.sqrt(2.0)
    return tx, pad


def _pam4_map(b0: np.ndarray, b1: np.ndarray) -> np.ndarray:
    """Mapeia par (-1/+1) em níveis PAM-4 (-3, -1, +1, +3) com código de Gray."""
    magnitude = np.where(b1 >= 0, 1.0, 3.0)
    sinal = np.where(b0 >= 0, 1.0, -1.0)
    return sinal * magnitude


def modular_16qam(simbolos_linha: np.ndarray) -> tuple[np.ndarray, int]:
    """16-QAM: 4 bits/símbolo (2 em I e 2 em Q), potência média unitária."""
    grupos, pad = _agrupar_simbolos(simbolos_linha, 4)
    I = _pam4_map(grupos[:, 0], grupos[:, 1])
    Q = _pam4_map(grupos[:, 2], grupos[:, 3])
    tx = (I + 1j * Q) / np.sqrt(20.0)
    return tx, pad
