import numpy as np


def canal_awgn(  # função para adicionar ruído AWGN parametrizado por Eb/N0 (dB) e ruído em rajada opcional
    sinal: np.ndarray,
    eb_n0_db: float,
    bits_por_simbolo_canal: float,
    rajada_prob: float = 0.0,
    rajada_ganho: float = 4.0,
) -> np.ndarray:
    """Adiciona ruído AWGN parametrizado por Eb/N0 (dB) e ruído em rajada opcional."""
    eb_n0_linear = 10.0 ** (eb_n0_db / 10.0)
    potencia_sinal = np.mean(np.abs(sinal) ** 2)
    snr_simbolo = eb_n0_linear * bits_por_simbolo_canal
    potencia_ruido = potencia_sinal / snr_simbolo

    desvio = np.sqrt(potencia_ruido / 2.0)
    ruido = desvio * (np.random.randn(*sinal.shape) + 1j * np.random.randn(*sinal.shape))

    if rajada_prob > 0.0:
        mascara_rajada = np.random.rand(len(sinal)) < rajada_prob
        ruido[mascara_rajada] *= rajada_ganho

    return sinal + ruido
