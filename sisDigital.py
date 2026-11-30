import numpy as np
import matplotlib.pyplot as plt

from transmissor import (
    texto_para_bits,
    codificar_nrz,
    codificar_manchester,
    modular_bpsk,
    modular_qpsk,
    modular_16qam,
)
from canal import canal_awgn
from receptor import (
    demodular_bpsk,
    demodular_qpsk,
    demodular_16qam,
    decodificar_nrz,
    decodificar_manchester,
    bits_para_texto,
    calcular_ber,
)

# Função principal para transmitir e receber bits através de um canal ruidoso
def transmitir_receber(
    bits: np.ndarray,
    codificacao: str,
    modulacao: str,
    eb_n0_db: float,
    rajada_prob: float = 0.0,
) -> np.ndarray:
    # Codificação de canal
    if codificacao == "NRZ":
        linha_tx = codificar_nrz(bits)
        taxa_codigo = 1.0
    elif codificacao == "Manchester":
        linha_tx = codificar_manchester(bits)
        taxa_codigo = 0.5
    else:
        raise ValueError(f"Codificação desconhecida: {codificacao}")

    # modulação que depende do tipo de modulação escolhida
    if modulacao == "BPSK":
        sinal_tx = modular_bpsk(linha_tx)
        bits_mod = 1.0
        pad = 0
    elif modulacao == "QPSK":
        sinal_tx, pad = modular_qpsk(linha_tx)
        bits_mod = 2.0
    elif modulacao == "16-QAM":
        sinal_tx, pad = modular_16qam(linha_tx)
        bits_mod = 4.0
    else:
        raise ValueError(f"Modulação desconhecida: {modulacao}")

    # canal AWGN ruidoso
    bits_efetivos = taxa_codigo * bits_mod
    sinal_rx = canal_awgn(sinal_tx, eb_n0_db, bits_efetivos, rajada_prob=rajada_prob)

    # demodulação
    if modulacao == "BPSK":
        linha_rx = demodular_bpsk(sinal_rx)
    elif modulacao == "QPSK":
        linha_rx = demodular_qpsk(sinal_rx, pad)
    else:
        linha_rx = demodular_16qam(sinal_rx, pad)

    # Decodificação de canal
    if codificacao == "NRZ":
        return decodificar_nrz(linha_rx)
    return decodificar_manchester(linha_rx)


def eficiencia_espectral_teorica(codificacao: str, modulacao: str) -> float:
    taxa_codigo = 1.0 if codificacao == "NRZ" else 0.5
    bits_mod = {"BPSK": 1.0, "QPSK": 2.0, "16-QAM": 4.0}[modulacao]
    return taxa_codigo * bits_mod


def executar_simulacao():
    np.random.seed(42)

    mensagem = "Redes de Computadores 2026 - Transmissao Digital!"
    bits_msg = texto_para_bits(mensagem)
    print(f"Mensagem ASCII : {mensagem}")
    print(f"Tamanho (bits) : {len(bits_msg)} bits\n")

    # Teste de recuperação da mensagem com NRZ + QPSK
    print("=== Recuperação de Mensagem ASCII (NRZ + QPSK) ===")
    for snr in [0, 4, 8, 12]:
        rx_msg = transmitir_receber(bits_msg, "NRZ", "QPSK", snr)
        erros, ber = calcular_ber(bits_msg, rx_msg)
        print(f"Eb/N0 = {snr:2d} dB | Erros: {erros:3d} | BER: {ber:.5f} | Texto: {bits_para_texto(rx_msg)}")

    # Simulação Monte Carlo para curvas BER x Eb/N0
    bits_sim = np.tile(bits_msg, 200)
    snr_range = np.arange(0, 15, 1)
    snr_tabela = [0, 4, 8, 12, 14]

    esquemas = [
        ("NRZ + BPSK", "NRZ", "BPSK", "o-"),
        ("NRZ + QPSK", "NRZ", "QPSK", "s--"),
        ("NRZ + 16-QAM", "NRZ", "16-QAM", "d-."),
        ("Manchester + QPSK", "Manchester", "QPSK", "^:"),
    ]

    resultados = {}
    plt.figure(figsize=(10, 6)) # criação do gráfico

    for nome, cod, mod, estilo in esquemas:
        bers = [calcular_ber(bits_sim, transmitir_receber(bits_sim, cod, mod, snr))[1] for snr in snr_range]
        resultados[nome] = bers

        snr_pos = [s for s, b in zip(snr_range, bers) if b > 0]
        ber_pos = [b for b in bers if b > 0]
        ef_esp = eficiencia_espectral_teorica(cod, mod)
        plt.semilogy(snr_pos, ber_pos, estilo, linewidth=2, markersize=6, label=f"{nome} ({ef_esp:.1f} bit/s/Hz)")

    plt.title("BER × Eb/N0 por Codificação e Modulação Digital (Canal AWGN)", fontsize=13, fontweight="bold")
    plt.xlabel("Eb/N0 (dB)", fontsize=11)
    plt.ylabel("Taxa de Erro de Bits (BER)", fontsize=11)
    plt.grid(True, which="both", linestyle=":", alpha=0.7)
    plt.ylim([1 / len(bits_sim), 1.0])
    plt.legend(fontsize=9.5)
    plt.tight_layout()
    plt.savefig("grafico_ber_snr.png", dpi=300)

    # Tabela resumo no console (impressa antes de abrir a janela do gráfico)
    print("\n=== Tabela Resumo de BER por Eb/N0 ===")
    header = f"{'Esquema':<20} | {'Ef. Esp.':<10} | " + " | ".join([f"{s:>2d} dB" for s in snr_tabela])
    print(header)
    print("-" * len(header))
    for nome, cod, mod, _ in esquemas:
        ef_esp = eficiencia_espectral_teorica(cod, mod)
        vals = []
        for s in snr_tabela:
            idx = int(np.where(snr_range == s)[0][0])
            b = resultados[nome][idx]
            vals.append("0.0000" if b == 0 else f"{b:.4f}")
        print(f"{nome:<20} | {ef_esp:>6.1f} b/Hz | " + " | ".join([f"{v:>5s}" for v in vals]))

    plt.show()


if __name__ == "__main__":
    executar_simulacao()
