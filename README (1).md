# Simulação de Sistema de Transmissão Digital (ASCII → Bits → Modulação → AWGN → Recepção)

Simulador em Python (`NumPy` + `Matplotlib`) de um enlace de comunicação digital completo. O programa converte uma mensagem de texto ASCII em bits, aplica **codificação de linha** (NRZ Polar ou Manchester), **modula** o sinal (BPSK, QPSK ou 16-QAM), passa-o por um **canal ruidoso AWGN** controlado pela relação **Eb/N0 (dB)**, **demodula**, **decodifica** e reconstrói o texto, medindo a **Taxa de Erro de Bits (BER)** e comparando a **eficiência espectral** de cada esquema.

---

## Sumário

1. [Visão geral](#1-visão-geral)
2. [Estrutura do projeto](#2-estrutura-do-projeto)
3. [Requisitos e instalação](#3-requisitos-e-instalação)
4. [Como executar](#4-como-executar)
5. [O que o programa faz (passo a passo)](#5-o-que-o-programa-faz-passo-a-passo)
6. [Fundamentos teóricos aplicados](#6-fundamentos-teóricos-aplicados)
7. [Documentação dos módulos e funções](#7-documentação-dos-módulos-e-funções)
8. [Saídas geradas e como interpretá-las](#8-saídas-geradas-e-como-interpretá-las)
9. [Como personalizar e estender](#9-como-personalizar-e-estender)
10. [Limitações e observações técnicas](#10-limitações-e-observações-técnicas)
11. [Solução de problemas](#11-solução-de-problemas)

---

## 1. Visão geral

O pipeline simulado é o seguinte:

```
 TRANSMISSOR                                   CANAL                   RECEPTOR
┌───────────────────────────────────────────┐ ┌──────────┐ ┌──────────────────────────────────────────┐
│ Texto ASCII                               │ │          │ │                                          │
│   │ texto_para_bits                       │ │  AWGN    │ │ demodular_*   decodificar_*   bits_para_ │
│   ▼                                       │ │ (Eb/N0)  │ │ (decisão      (NRZ ou         texto /    │
│ Bits {0,1}                                │ │  + ruído │ │  rígida)      Manchester)     calcular_  │
│   │ codificar_nrz / codificar_manchester  │ │  em      │ │                               ber        │
│   ▼                                       │ │  rajada  │ │                                          │
│ Símbolos de linha {-1,+1}                 │ │ (opcio-  │ │                                          │
│   │ modular_bpsk / qpsk / 16qam           │ │  nal)    │ │                                          │
│   ▼                                       │ │          │ │                                          │
│ Símbolos complexos (I + jQ) ─────────────────►  +n  ────────► Símbolos complexos ruidosos            │
└───────────────────────────────────────────┘ └──────────┘ └──────────────────────────────────────────┘
```

Combinações possíveis: qualquer codificação (`NRZ`, `Manchester`) com qualquer modulação (`BPSK`, `QPSK`, `16-QAM`). O script principal avalia quatro delas:

| Esquema | Taxa do código | Bits/símbolo | Eficiência espectral |
| :--- | :---: | :---: | :---: |
| NRZ + BPSK | 1 | 1 | **1,0 bit/s/Hz** |
| NRZ + QPSK | 1 | 2 | **2,0 bit/s/Hz** |
| NRZ + 16-QAM | 1 | 4 | **4,0 bit/s/Hz** |
| Manchester + QPSK | 1/2 | 2 | **1,0 bit/s/Hz** |

---

## 2. Estrutura do projeto

```
projeto/
├── sisDigital.py        # Script principal (orquestra simulação, tabela e gráfico)
├── transmissor.py       # ASCII→bits, codificação de linha, modulações
├── canal.py             # Canal AWGN calibrado por Eb/N0 (+ ruído em rajada opcional)
├── receptor.py          # Demodulação, decodificação, bits→ASCII, cálculo de BER
├── grafico_ber_snr.png  # Gráfico gerado pela simulação (saída)
└── RELATORIO.md         # Relatório técnico com resultados
```

**Importante:** os quatro arquivos `.py` devem estar **na mesma pasta**, pois `sisDigital.py` importa os demais com `from transmissor import ...`, `from canal import ...` e `from receptor import ...`.

Separação de responsabilidades:

| Módulo | Responsabilidade |
| :--- | :--- |
| `transmissor.py` | Tudo que acontece antes do canal |
| `canal.py` | Adição de ruído (único ponto de aleatoriedade, além da escolha do seed) |
| `receptor.py` | Tudo que acontece depois do canal e métricas de erro |
| `sisDigital.py` | Integração: encadeia as etapas, roda Monte Carlo, imprime tabela e salva o gráfico |

---

## 3. Requisitos e instalação

- **Python 3.9 ou superior** (o código usa anotações como `tuple[np.ndarray, int]`)
- **NumPy**
- **Matplotlib**

```bash
# (opcional) criar ambiente virtual
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows

# instalar dependências
pip install numpy matplotlib
```

---

## 4. Como executar

Na pasta do projeto:

```bash
python sisDigital.py
```

Não há argumentos de linha de comando. A execução faz, em ordem:

1. Imprime a mensagem original e seu tamanho em bits.
2. Executa o **teste de recuperação de texto** (NRZ + QPSK) para Eb/N0 = 0, 4, 8 e 12 dB.
3. Executa a **simulação Monte Carlo** para os quatro esquemas, com Eb/N0 de 0 a 14 dB (passo 1 dB).
4. Salva `grafico_ber_snr.png` (300 dpi).
5. Imprime a **tabela resumo** no terminal.
6. Abre a janela do gráfico (`plt.show()`), que **bloqueia** o programa até ser fechada.

> A semente aleatória é fixa (`np.random.seed(42)`), logo os resultados são **reproduzíveis** a cada execução (na mesma versão de NumPy).

### Exemplo de saída no terminal (formato)

```
Mensagem ASCII : Redes de Computadores 2026 - Transmissao Digital!
Tamanho (bits) : 392 bits

=== Recuperação de Mensagem ASCII (NRZ + QPSK) ===
Eb/N0 =  0 dB | Erros:  27 | BER: 0.06888 | Texto: <texto com caracteres corrompidos>
...

=== Tabela Resumo de BER por Eb/N0 ===
Esquema              | Ef. Esp.   |  0 dB |  4 dB |  8 dB | 12 dB | 14 dB
---------------------------------------------------------------------------
NRZ + BPSK           |    1.0 b/Hz | ...
```

Os valores numéricos exatos dependem do sorteio do ruído; consulte `RELATORIO.md` e o gráfico para os resultados de referência.

---

## 5. O que o programa faz (passo a passo)

### 5.1. Transmissão (`transmitir_receber`, em `sisDigital.py`)

A função `transmitir_receber(bits, codificacao, modulacao, eb_n0_db, rajada_prob=0.0)` executa o enlace inteiro e devolve os **bits decodificados** no receptor:

1. **Codificação de linha**
   - `"NRZ"` → `codificar_nrz` (taxa do código = 1).
   - `"Manchester"` → `codificar_manchester` (taxa do código = 0,5, pois cada bit vira 2 símbolos).
2. **Modulação**
   - `"BPSK"` → 1 bit/símbolo, sem *padding*.
   - `"QPSK"` → 2 bits/símbolo (retorna também `pad`).
   - `"16-QAM"` → 4 bits/símbolo (retorna também `pad`).
3. **Canal AWGN** — chama `canal_awgn` com `bits_efetivos = taxa_codigo × bits_por_simbolo_modulação`. Esse produto é o número de **bits de informação por símbolo transmitido**, usado para converter Eb/N0 em Es/N0.
4. **Demodulação** — decisão rígida (limiares/quadrantes) devolvendo símbolos de linha `{-1,+1}`; o `pad` é removido.
5. **Decodificação de linha** — `decodificar_nrz` ou `decodificar_manchester`, devolvendo bits `{0,1}`.

### 5.2. Teste de recuperação da mensagem

Mensagem fixa: `"Redes de Computadores 2026 - Transmissao Digital!"` → 49 caracteres × 8 = **392 bits**. Para cada Eb/N0 em `[0, 4, 8, 12]` dB, o programa transmite via **NRZ + QPSK**, conta erros, calcula a BER e imprime o texto reconstruído. Caracteres cujo valor ASCII fica fora de 32–126 após erros são exibidos como `?`.

### 5.3. Simulação Monte Carlo

- A mensagem é repetida 200 vezes (`np.tile(bits_msg, 200)`) → **78.400 bits** por ponto, para estimar BER com mais precisão.
- Eb/N0 varia de **0 a 14 dB** (`np.arange(0, 15, 1)`).
- Cada esquema é simulado em cada ponto e a BER é armazenada.
- No gráfico (escala `semilogy`), pontos com BER = 0 são omitidos (não existem em escala log). O limite inferior do eixo Y é `1/78400 ≈ 1,3·10⁻⁵`, a menor BER mensurável com essa quantidade de bits.

### 5.4. Tabela resumo

Imprime a BER em Eb/N0 = `[0, 4, 8, 12, 14]` dB para cada esquema, junto com a eficiência espectral teórica. BER nula aparece como `0.0000`.

---

## 6. Fundamentos teóricos aplicados

### 6.1. Codificação de linha

| Código | Regra | Observações |
| :--- | :--- | :--- |
| **NRZ Polar** | `0 → -1`, `1 → +1` | 1 símbolo por bit; mais simples e eficiente em banda |
| **Manchester (IEEE 802.3)** | `0 → [-1, +1]`, `1 → [+1, -1]` | 2 símbolos por bit; sempre há transição no meio do bit (facilita sincronismo), ao custo de dobrar a taxa de símbolos |

Na decodificação Manchester, compara-se a primeira metade com a segunda: `(s[0] - s[1]) >= 0 → bit 1`.

### 6.2. Modulações

Todas operam sobre símbolos complexos `I + jQ`.

- **BPSK:** `{-1, +1}` no eixo real.
- **QPSK:** `(b₀ + j·b₁)/√2` — 2 bits por símbolo, um por eixo, energia por símbolo unitária.
- **16-QAM:** cada eixo usa **PAM-4** com níveis `{-3, -1, +1, +3}` e **mapeamento de Gray** (níveis vizinhos diferem em apenas 1 bit):

  | b₀ | b₁ | Nível |
  | :---: | :---: | :---: |
  | -1 | -1 | -3 |
  | -1 | +1 | -1 |
  | +1 | +1 | +1 |
  | +1 | -1 | +3 |

  Aqui, `b₀` define o sinal e `b₁` a magnitude (`+1` → 1, `-1` → 3).

Quando o número de símbolos de linha não é múltiplo de `k` (2 ou 4), `_agrupar_simbolos` completa com `-1.0` e retorna o `pad`, descartado no receptor.

### 6.3. Canal AWGN calibrado por Eb/N0

Em `canal_awgn`:

```
Eb/N0 (linear)   = 10^(Eb/N0_dB / 10)
Es/N0            = Eb/N0 × bits_por_simbolo_canal
P_ruído          = P_sinal / Es/N0          (P_sinal medida: média de |x|²)
σ (por dimensão) = √(P_ruído / 2)
ruído            = σ·(N(0,1) + j·N(0,1))
```

Como a potência do sinal é **medida** a partir das amostras, a relação Eb/N0 é respeitada independentemente da normalização da constelação. O parâmetro `bits_por_simbolo_canal` (= taxa do código × bits da modulação) garante que **Eb se refira ao bit de informação**, e não ao símbolo de canal. É por isso que o Manchester é "penalizado": para a mesma Eb/N0, cada símbolo de canal carrega apenas metade da energia de um bit.

**Ruído em rajada (opcional):** com `rajada_prob > 0`, cada símbolo tem essa probabilidade de ter seu ruído multiplicado por `rajada_ganho` (padrão 4,0), simulando interferência impulsiva.

### 6.4. Demodulação

Decisão rígida coerente (assume sincronismo e fase perfeitos):

- **BPSK:** sinal da parte real.
- **QPSK:** sinal de Re e Im (quadrante) → 2 símbolos por amostra.
- **16-QAM:** multiplica por `√20` para voltar à escala `{-3,-1,+1,+3}` e fatia cada eixo: sinal → `b₀`; `|valor| ≤ 2` → `b₁ = +1` (nível interno), caso contrário `-1`.

### 6.5. Métricas

- **BER** = bits errados / bits transmitidos (`calcular_ber`).
- **Eficiência espectral teórica** = taxa do código × bits por símbolo (bit/s/Hz, assumindo 1 símbolo/s/Hz ideal).

### 6.6. Comportamento esperado dos resultados

- **NRZ+BPSK e NRZ+QPSK praticamente coincidem** na BER (ambos seguem aproximadamente `Q(√(2·Eb/N0))`), mas o QPSK entrega o **dobro da eficiência espectral**. É o resultado clássico: QPSK equivale a dois BPSK em quadratura.
- **16-QAM** exige Eb/N0 significativamente maior para a mesma BER (constelação mais densa → menor distância entre pontos), em troca de **4 bit/s/Hz**.
- **Manchester + QPSK** tem BER pior que NRZ + QPSK (penalidade de energia por símbolo de canal) e eficiência de apenas 1 bit/s/Hz, mas ganha em sincronismo.
- Em Eb/N0 altos, a BER medida cai a zero para o BPSK/QPSK/Manchester dentro do limite de 78.400 bits, e a curva é interrompida no gráfico.
- Pequenas inversões entre curvas muito próximas (ex.: BPSK ligeiramente acima do QPSK em 8 dB) são **variações estatísticas** da simulação Monte Carlo, não diferenças reais de desempenho.

---

## 7. Documentação dos módulos e funções

### 7.1. `transmissor.py`

| Função | Entrada | Saída | Descrição |
| :--- | :--- | :--- | :--- |
| `texto_para_bits(texto)` | `str` | `np.ndarray` de `int` (0/1) | Converte cada caractere em 8 bits (MSB primeiro) |
| `codificar_nrz(bits)` | bits 0/1 | `float` `{-1,+1}` | NRZ Polar |
| `codificar_manchester(bits)` | bits 0/1 | `float` `{-1,+1}`, tamanho 2N | Manchester IEEE 802.3 |
| `_agrupar_simbolos(simbolos, k)` | símbolos, `k` | `(matriz N×k, pad)` | Agrupa em blocos de `k` com *padding* de `-1.0` |
| `modular_bpsk(simbolos_linha)` | símbolos de linha | `complex` | Converte para tipo complexo |
| `modular_qpsk(simbolos_linha)` | símbolos de linha | `(complex, pad)` | Constelação QPSK normalizada |
| `_pam4_map(b0, b1)` | dois vetores `±1` | níveis PAM-4 | Mapeamento Gray |
| `modular_16qam(simbolos_linha)` | símbolos de linha | `(complex, pad)` | 16-QAM com 2 bits em I e 2 em Q |

### 7.2. `canal.py`

```python
canal_awgn(sinal, eb_n0_db, bits_por_simbolo_canal, rajada_prob=0.0, rajada_ganho=4.0)
```

| Parâmetro | Significado |
| :--- | :--- |
| `sinal` | Vetor de símbolos complexos transmitidos |
| `eb_n0_db` | Eb/N0 desejado, em dB |
| `bits_por_simbolo_canal` | Bits de informação por símbolo (taxa do código × bits da modulação) |
| `rajada_prob` | Probabilidade (0–1) de um símbolo sofrer ruído amplificado |
| `rajada_ganho` | Fator de amplificação do ruído nesses símbolos |

Retorna `sinal + ruído`.

### 7.3. `receptor.py`

| Função | Descrição |
| :--- | :--- |
| `demodular_bpsk(rx)` | Decisão por sinal da parte real |
| `demodular_qpsk(rx, pad)` | Decisão por quadrante; remove `pad` |
| `_pam4_demap(valores)` | Decide dois símbolos `±1` a partir de um valor PAM-4 |
| `demodular_16qam(rx, pad)` | Fatiamento dos eixos I e Q; remove `pad` |
| `decodificar_nrz(sinal)` | Limiar em zero → bits 0/1 |
| `decodificar_manchester(sinal)` | Diferença entre metades do bit |
| `bits_para_texto(bits)` | Bits → string (8 bits/caractere; fora de 32–126 vira `?`) |
| `calcular_ber(bits_tx, bits_rx)` | Retorna `(erros, ber)` |

### 7.4. `sisDigital.py`

| Função | Descrição |
| :--- | :--- |
| `transmitir_receber(...)` | Executa o enlace completo (seção 5.1) |
| `eficiencia_espectral_teorica(codificacao, modulacao)` | Taxa do código × bits/símbolo |
| `executar_simulacao()` | Teste ASCII, Monte Carlo, gráfico e tabela |

---

## 8. Saídas geradas e como interpretá-las

### 8.1. `grafico_ber_snr.png`

![BER x Eb/N0](grafico_ber_snr.png)

- **Eixo X:** Eb/N0 em dB. **Eixo Y:** BER em escala logarítmica.
- **Legenda:** cada esquema com sua eficiência espectral.
- Curvas **mais abaixo/à esquerda** = melhor desempenho de erro; a **eficiência espectral** mostra o que se "paga" por isso.
- O gráfico evidencia o compromisso fundamental: **QPSK dobra a taxa do BPSK sem custo em Eb/N0**, enquanto o **16-QAM** quadruplica a taxa ao custo de vários dB.

### 8.2. Tabela no terminal

Colunas: esquema, eficiência espectral e BER nos pontos 0, 4, 8, 12 e 14 dB.

### 8.3. Recuperação de texto

Mostra visualmente o efeito do ruído: em 0 dB o texto sai bastante corrompido; com o aumento de Eb/N0 os erros desaparecem e a mensagem é recuperada integralmente.

---

## 9. Como personalizar e estender

### 9.1. Mudar a mensagem

Em `executar_simulacao()`, edite:

```python
mensagem = "Seu texto aqui"
```

Use apenas caracteres ASCII (códigos 0–127).

### 9.2. Alterar a faixa de Eb/N0 ou a precisão

```python
bits_sim = np.tile(bits_msg, 200)     # mais repetições = BER mais precisa (e mais lento)
snr_range = np.arange(0, 15, 1)       # início, fim (exclusivo), passo
snr_tabela = [0, 4, 8, 12, 14]        # deve conter apenas valores presentes em snr_range
```

> Os valores de `snr_tabela` precisam existir em `snr_range`, senão ocorre `IndexError` na montagem da tabela.

### 9.3. Escolher outros esquemas

Edite a lista `esquemas` (nome, codificação, modulação, estilo de linha do Matplotlib):

```python
esquemas = [
    ("NRZ + BPSK",        "NRZ",        "BPSK",   "o-"),
    ("Manchester + BPSK", "Manchester", "BPSK",   "x-"),
    ("Manchester + 16-QAM", "Manchester", "16-QAM", "v--"),
]
```

Codificações válidas: `"NRZ"`, `"Manchester"`. Modulações válidas: `"BPSK"`, `"QPSK"`, `"16-QAM"`.

### 9.4. Usar ruído em rajada

O módulo `canal.py` e `transmitir_receber` já suportam o recurso, mas o script principal não o ativa. Exemplo de uso:

```python
from sisDigital import transmitir_receber
from transmissor import texto_para_bits
from receptor import calcular_ber, bits_para_texto

bits = texto_para_bits("Teste de rajada")
rx = transmitir_receber(bits, "NRZ", "QPSK", eb_n0_db=8, rajada_prob=0.05)
print(calcular_ber(bits, rx), bits_para_texto(rx))
```

Para ajustar o ganho da rajada, passe `rajada_ganho` diretamente em `canal_awgn` (ou exponha o parâmetro em `transmitir_receber`).

### 9.5. Usar os módulos de forma independente

```python
import numpy as np
from transmissor import texto_para_bits, codificar_manchester, modular_qpsk
from canal import canal_awgn
from receptor import demodular_qpsk, decodificar_manchester, bits_para_texto

bits = texto_para_bits("Oi")
linha = codificar_manchester(bits)
tx, pad = modular_qpsk(linha)
rx = canal_awgn(tx, eb_n0_db=10, bits_por_simbolo_canal=0.5 * 2)
bits_rx = decodificar_manchester(demodular_qpsk(rx, pad))
print(bits_para_texto(bits_rx))
```

### 9.6. Adicionar uma nova modulação (ex.: 8-PSK, 64-QAM)

1. Em `transmissor.py`: crie `modular_xxx` retornando `(simbolos_complexos, pad)`.
2. Em `receptor.py`: crie `demodular_xxx(rx, pad)` que devolva símbolos de linha `±1` na mesma ordem.
3. Em `sisDigital.py`: adicione o ramo em `transmitir_receber` (modulação, `bits_mod`, demodulação) e a entrada em `eficiencia_espectral_teorica`.
4. Inclua o esquema na lista `esquemas`.

### 9.7. Adicionar uma nova codificação de linha

Crie `codificar_xxx` / `decodificar_xxx`, defina a `taxa_codigo` correspondente em `transmitir_receber` e em `eficiencia_espectral_teorica`.

---

## 10. Limitações e observações técnicas

- **Somente ASCII:** `texto_para_bits` usa 8 bits por caractere (`format(ord(c), "08b")`). Caracteres com código > 255 (acentos fora de Latin-1, emojis) gerariam mais de 8 bits e quebrariam o alinhamento de bytes. No receptor, valores fora de 32–126 são exibidos como `?`. Por isso a mensagem de exemplo **não tem acentos**.
- **Decisão rígida e coerente:** o receptor assume sincronismo de símbolo/portadora perfeito, sem filtro casado, formatação de pulso, ISI, desvanecimento ou estimação de canal. Modela-se apenas ruído gaussiano no domínio de símbolos.
- **"Codificação de canal":** NRZ e Manchester são **códigos de linha**; não adicionam capacidade de correção de erros. O Manchester serve a sincronismo/ausência de componente DC, e seu efeito aqui é de **redução de eficiência espectral** e penalidade em Eb/N0.
- **Normalização do 16-QAM:** a constelação é dividida por `√20`, o que resulta em potência média de 0,5 (e não 1,0, como o *docstring* sugere; a normalização exata seria `√10`). Isso **não afeta os resultados**, pois `canal_awgn` mede a potência real do sinal e `demodular_16qam` usa o mesmo fator `√20`.
- **Convenção de desempate no Manchester:** se as duas metades do bit forem iguais após a decisão (um erro em uma delas), a diferença é 0 e o decodificador escolhe o bit `1`.
- **Padding:** completa-se com `-1.0` quando o número de símbolos de linha não é múltiplo de 2 ou 4; o excedente é removido no receptor. Com a mensagem padrão (392 bits), nenhum dos esquemas precisa de *padding*.
- **Resolução da BER:** com 78.400 bits, a menor BER observável é ≈ 1,3·10⁻⁵; abaixo disso a curva some do gráfico (BER medida = 0).
- **Variância estatística:** em BER muito baixa há poucos erros contados, então as curvas ficam "ruidosas". Aumente o `np.tile` para suavizar.
- **Aleatoriedade global:** o ruído usa o gerador global do NumPy (`np.random`); a semente é fixada apenas em `executar_simulacao()`. Ao importar as funções em outro script, defina você mesmo `np.random.seed(...)` se quiser reprodutibilidade.
- `calcular_ber` exige vetores de mesmo tamanho (`bits_tx != bits_rx` elemento a elemento).

---

## 11. Solução de problemas

| Problema | Causa provável | Solução |
| :--- | :--- | :--- |
| `ModuleNotFoundError: No module named 'transmissor'` | Arquivos em pastas diferentes ou execução fora da pasta do projeto | Coloque os 4 `.py` juntos e execute dentro dessa pasta |
| `ModuleNotFoundError: numpy` / `matplotlib` | Dependências ausentes | `pip install numpy matplotlib` |
| `TypeError: 'type' object is not subscriptable` | Python < 3.9 | Atualize para Python 3.9+ |
| Programa "trava" ao final | `plt.show()` aguarda fechar a janela | Feche a janela do gráfico (o PNG e a tabela já foram gerados antes) |
| Erro de display em servidor/WSL sem interface gráfica | Backend gráfico indisponível | Execute `MPLBACKEND=Agg python sisDigital.py` (o PNG continua sendo salvo) ou remova `plt.show()` |
| `IndexError` ao montar a tabela | `snr_tabela` contém valor fora de `snr_range` | Ajuste `snr_tabela` |
| `ValueError: Codificação/Modulação desconhecida` | Nome digitado incorretamente na lista `esquemas` | Use exatamente `"NRZ"`, `"Manchester"`, `"BPSK"`, `"QPSK"`, `"16-QAM"` |
| Texto recuperado com `?` | Erros de bit geraram códigos fora de 32–126 | Comportamento esperado em Eb/N0 baixo |
| Curvas incompletas no gráfico | BER = 0 não aparece em escala log | Comportamento esperado; aumente a quantidade de bits para ver BER menores |

---

## Resumo rápido de uso

```bash
pip install numpy matplotlib
python sisDigital.py
```

Resultado: mensagem recuperada no terminal para vários níveis de ruído, tabela de BER por esquema e o gráfico `grafico_ber_snr.png` comparando **BPSK, QPSK, 16-QAM e Manchester+QPSK** em canal AWGN.
