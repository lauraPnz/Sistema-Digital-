import numpy as np


# CONVERSÃO ASCII p/ BINÁRIO
def texto_para_bits(texto: str) -> np.ndarray:
    """Converte uma string ASCII em um array NumPy de bits (0s e 1s)."""
    bits = []
    for char in texto:
        bits.extend([int(b) for b in format(ord(char), "08b")])
    return np.array(bits, dtype=int)

# CODIFICAÇÃO DE CANAL / LINHA
def codificar_nrz(bits: np.ndarray) -> np.ndarray:
    """NRZ Polar: 0 -> -1, 1 -> +1."""
    return np.where(bits == 1, 1.0, -1.0)


def codificar_manchester(bits: np.ndarray) -> np.ndarray:
    """Manchester (IEEE 802.3): 0 -> [-1, +1], 1 -> [+1, -1]."""
    codificado = np.empty(len(bits) * 2, dtype=float)
    codificado[0::2] = np.where(bits == 1, 1.0, -1.0)
    codificado[1::2] = np.where(bits == 1, -1.0, 1.0)
    return codificado

# MODULAÇÃO DIGITAL (BPSK, QPSK, 16-QAM)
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


