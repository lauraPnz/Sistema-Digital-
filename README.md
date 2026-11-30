#  Simulação de Sistema de Transmissão Digital

Simulador completo de um sistema de comunicação digital desenvolvido em **Python** para a disciplina de **Redes de Computadores**. O projeto modela, de ponta a ponta, o envio de uma mensagem textual em formato **ASCII** através de um canal sujeito a ruído **AWGN** (e ruído em rajada opcional), permitindo comparar o desempenho entre diferentes técnicas de **codificação de canal/linha** e **modulação digital** por meio da **Taxa de Erro de Bits (BER)** em função da relação $E_b/N_0$ (dB) e da **eficiência espectral**.

---

##  Sumário

1. [Descrição Detalhada do Funcionamento](#-descrição-detalhada-do-funcionamento)
2. [Estruturação do Código e Arquitetura Modular](#-estruturação-do-código-e-arquitetura-modular)
3. [Guia de Uso para Terceiros (Instalação e Execução)](#-guia-de-uso-para-terceiros-instalação-e-execução)
4. [Como Personalizar Parâmetros da Simulação](#-como-personalizar-parâmetros-da-simulação)
5. [Interpretação das Saídas e Resultados](#-interpretação-das-saídas-e-resultados)
6. [Análise Comparativa dos Esquemas](#-análise-comparativa-dos-esquemas)

---

##  Descrição Detalhada do Funcionamento

O sistema opera como um pipeline digital composto por **cinco etapas sequenciais** que reproduzem um enlace real de telecomunicações:

```text
┌────────────────┐    ┌─────────────────────┐    ┌────────────────────┐
│  1. Fonte      │───▶│ 2. Codificação de   │───▶│ 3. Modulação       │
│  ASCII -> Bits │    │    Canal / Linha    │    │ BPSK / QPSK / 16QAM│
└────────────────┘    └─────────────────────┘    └─────────┬──────────┘
                                                           │
                                                           ▼
┌────────────────┐    ┌─────────────────────┐    ┌────────────────────┐
│  5. Receptor   │◀───│ 4. Demodulação e    │◀───│   Canal Ruidoso    │
│ Bits -> ASCII  │    │    Decodificação    │    │   (AWGN / Rajada)  │
└────────────────┘    └─────────────────────┘    └────────────────────┘