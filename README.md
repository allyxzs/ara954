<p align="center">
  <img src="assets/demo.gif" width="820" alt="Placa de circuito vista de cima: quatro chips fictícios acendem em sequência com suas fichas de TOPS e banda">
</p>

<p align="center">
  <img src="assets/logo.svg" width="96" alt="Chip sobre placa de circuito verde com trilhas de cobre">
</p>

<h1 align="center">ARA 954 — Hardware de IA</h1>

<p align="center"><em>Chips e aceleradores desenhados para modelos — e o gargalo que manda em cada um.</em></p>

<p align="center">
  <img src="assets/print.png" width="820" alt="Placa de circuito com os quatro chips fictícios e o veredito de cada um para o modelo da demo">
</p>

> **Simulação rotulada:** os chips (Bolso NPU-4, Brasa X2, Vetor Pro 80,
> Fóton-1), os modelos e todos os números são **fictícios**, e o modelo de
> desempenho é um **roofline de brinquedo**. Nada aqui mede hardware real
> nem recomenda compra — serve para entender por que, ao gerar texto,
> quem manda costuma ser a **banda de memória**, não os TOPS do anúncio.

## O que faz

Cada acelerador fictício tem teto de cômputo (TOPS), memória (GB), banda
(GB/s), potência e preço inventados. Para um modelo fictício (parâmetros
× bytes por parâmetro da quantização), o ARA 954 estima:

- **se cabe na memória** — pesos + cache KV estimado;
- **prefill** (processar o prompt, limitado por cômputo: ≈ 2 × parâmetros × tokens);
- **decode** (gerar tokens, limitado por banda: cada token relê todos os pesos,
  então tok/s ≈ banda ÷ tamanho dos pesos);
- **gargalo** pelo roofline: intensidade aritmética × banda contra o teto de TOPS,
  com o ponto de equilíbrio de cada chip;
- **tempo total, energia (Wh) e TOPS/W** da carga.

A lição da demo: o Fóton-1 tem o dobro dos TOPS do Vetor Pro 80, mas banda
6,5× menor — e perde feio no decode, esperando os pesos chegarem.

## Demo (determinística, offline)

```console
$ ./bin/ara954 demo
ARA 954 — Hardware de IA · simulação rotulada: chips e modelos fictícios, roofline de brinquedo
modelo: Ara-Médio 8B INT8 · prompt 512 tokens · saída 256 · batch 1 · ref. 2026-12-16
  — Bolso NPU-4: NÃO cabe (8.123 GB > 8.0 GB)
  2º Brasa X2: 126.0 tok/s · total 2.058 s · gargalo memória · 8.123/24.0 GB · 0.20008 Wh
  1º Vetor Pro 80: 418.75 tok/s · total 0.62 s · gargalo memória · 8.123/80.0 GB · 0.12048 Wh
  3º Fóton-1 (experimental): 64.0 tok/s · total 4.004 s · gargalo memória · 8.123/32.0 GB · 0.13347 Wh
vencedor: Vetor Pro 80
```

<p align="center">
  <img src="assets/grafico.svg" width="820" alt="Gráfico roofline dos quatro chips fictícios: reta da banda e platô dos TOPS">
</p>

## Como rodar

Requer Python 3.10+ (só biblioteca padrão, zero dependências).

```bash
./bin/ara954 demo                          # comparação determinística
./bin/ara954 comparar exemplo/cenario.json # chips/modelo do seu arquivo
./bin/ara954 grafico assets/grafico.svg    # roofline SVG gerado pelo código
./bin/ara954 serve                         # página local (placa de circuito)
make test                                  # testes
make check                                 # testes + gráfico byte a byte + exemplo
```

A página abre em **http://127.0.0.1:9540** — uma placa de circuito vista de
cima, com os chips soldados, trilhas de cobre e serigrafia; troque modelo,
prompt, saída e batch e compare de novo.

## API local

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara954", "porta": 9540, ...}` |
| `GET /api/demo` | a comparação da demo em JSON |
| `POST /api/comparar` | corpo `{"modelo": {...}, "chips": [...], "prompt_tokens": 512, "saida_tokens": 256, "batch": 1}` |

## Testes

13 testes (`python3 -m unittest discover -s tests -v`) cobrem pesos,
ponto de equilíbrio, roofline nos dois regimes, decode limitado por
banda, modelo que não cabe, o Fóton perdendo apesar dos TOPS, efeito do
batch, determinismo da demo e do gráfico, e o servidor
(health/demo/POST/página).

## Privacidade

Local e privado: o servidor escuta só em `127.0.0.1:9540`, sem rede
externa, sem CDN, sem telemetria. Nenhum dado sai da sua máquina.

## Licença

MIT — Copyright (c) 2026 allyxzs. Família ARA 9xx · Inteligência & Pesquisa.
