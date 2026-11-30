# Relatório Técnico — Simulação de Sistema de Transmissão Digital

## 1. Objetivo
Implementar, simular e avaliar um sistema completo de transmissão digital — da conversão de uma mensagem ASCII em bits até a demodulação e decodificação em presença de ruído — analisando o impacto da codificação de canal e da modulação digital na **Taxa de Erro de Bits (BER)** e na **eficiência espectral** em função de $E_b/N_0$ (dB).

---

## 2. Arquitetura Modular do Projeto
O projeto foi organizado em quatro módulos Python (`NumPy` e `Matplotlib`) na mesma pasta raiz para separar as responsabilidades de cada etapa do enlace:

* **`transmissor.py`**: conversão de string ASCII em sequência binária (`texto_para_bits`), codificação de linha (**NRZ Polar** e **Manchester IEEE 802.3**) e modulação digital (**BPSK**, **QPSK** e **16-QAM** com mapeamento de Gray e potência média normalizada).
* **`canal.py`**: simulação de canal ruidoso (`canal_awgn`) com Ruído Gaussiano Branco Aditivo (**AWGN**) calibrado pela relação $E_b/N_0$ (dB) e suporte opcional a ruído em rajada.
* **`receptor.py`**: demodulação coerente por limiar/quadrante (`demodular_bpsk`, `demodular_qpsk`, `demodular_16qam`), decodificação de linha (`decodificar_nrz`, `decodificar_manchester`), reconstrução ASCII (`bits_para_texto`) e cálculo de erros (`calcular_ber`).
* **`sisDigital.py`**: script principal que orquestra a transmissão/recepção, realiza o teste prático de recuperação da mensagem ASCII, executa a simulação Monte Carlo, imprime a tabela resumo no terminal e salva o gráfico `grafico_ber_snr.png`.

---

## 3. Resultados Obtidos

### 3.1. Recuperação da Mensagem ASCII (`NRZ + QPSK`)
Mensagem original: `"Redes de Computadores 2026 - Transmissao Digital!"` (**392 bits** / 49 caracteres).

| $E_b/N_0$ (dB) | Bits Errados | BER | Texto Recuperado no Receptor |
| :---: | :---: | :---: | :--- |
| **0 dB** | 27 | `0.06
