"""Núcleo do ARA 954 — Hardware de IA.

Comparador ROTULADO de aceleradores FICTÍCIOS com modelo roofline de
brinquedo: cada chip tem teto de cômputo (TOPS) e teto de banda de
memória (GB/s); o desempenho alcançável é o menor dos dois tetos dados
pela intensidade aritmética da carga. Nada aqui mede hardware real:
os chips, os modelos e os números são inventados para estudo.
"""

from __future__ import annotations

import math

ROTULO = "simulação rotulada: chips e modelos fictícios, roofline de brinquedo"
DATA_REFERENCIA = "2026-12-16"

# Chips fictícios: nome, TOPS (INT8), memória GB, banda GB/s, watts, preço fictício R$
CHIPS = [
    {"nome": "Bolso NPU-4", "tops": 26.0, "memoria_gb": 8.0, "banda_gbs": 68.0,
     "potencia_w": 7.0, "preco": 900.0, "nota": "NPU de notebook fino"},
    {"nome": "Brasa X2", "tops": 312.0, "memoria_gb": 24.0, "banda_gbs": 1008.0,
     "potencia_w": 350.0, "preco": 14000.0, "nota": "placa de estação de trabalho"},
    {"nome": "Vetor Pro 80", "tops": 989.0, "memoria_gb": 80.0, "banda_gbs": 3350.0,
     "potencia_w": 700.0, "preco": 160000.0, "nota": "acelerador de datacenter"},
    {"nome": "Fóton-1 (experimental)", "tops": 2000.0, "memoria_gb": 32.0, "banda_gbs": 512.0,
     "potencia_w": 120.0, "preco": 90000.0, "nota": "cômputo sobrando, banda curta"},
]

# Modelos fictícios: parâmetros em bilhões, bytes por parâmetro (quantização)
MODELOS = [
    {"nome": "Ara-Lite 3B INT4", "parametros_b": 3.0, "bytes_por_param": 0.5},
    {"nome": "Ara-Médio 8B INT8", "parametros_b": 8.0, "bytes_por_param": 1.0},
    {"nome": "Ara-Grande 32B INT8", "parametros_b": 32.0, "bytes_por_param": 1.0},
    {"nome": "Ara-Enorme 70B FP16", "parametros_b": 70.0, "bytes_por_param": 2.0},
]


def _num(valor, campo, minimo=0.0):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{campo} precisa ser número")
    v = float(valor)
    if not math.isfinite(v) or v <= minimo:
        raise ValueError(f"{campo} precisa ser > {minimo}")
    return v


def validar_chip(chip):
    if not isinstance(chip, dict) or not str(chip.get("nome", "")).strip():
        raise ValueError("chip precisa de nome")
    return {
        "nome": str(chip["nome"]).strip(),
        "tops": _num(chip.get("tops"), "tops"),
        "memoria_gb": _num(chip.get("memoria_gb"), "memoria_gb"),
        "banda_gbs": _num(chip.get("banda_gbs"), "banda_gbs"),
        "potencia_w": _num(chip.get("potencia_w", 1), "potencia_w"),
        "preco": _num(chip.get("preco", 1), "preco"),
        "nota": str(chip.get("nota", "")),
    }


def validar_modelo(modelo):
    if not isinstance(modelo, dict) or not str(modelo.get("nome", "")).strip():
        raise ValueError("modelo precisa de nome")
    return {
        "nome": str(modelo["nome"]).strip(),
        "parametros_b": _num(modelo.get("parametros_b"), "parametros_b"),
        "bytes_por_param": _num(modelo.get("bytes_por_param"), "bytes_por_param"),
    }


def pesos_gb(modelo):
    """Tamanho dos pesos em GB (1e9 bytes)."""
    m = validar_modelo(modelo)
    return m["parametros_b"] * m["bytes_por_param"]


def ponto_de_equilibrio(chip):
    """Intensidade aritmética (ops/byte) onde cômputo e banda empatam."""
    c = validar_chip(chip)
    return c["tops"] * 1000.0 / c["banda_gbs"]


def teto_roofline(chip, intensidade_ops_por_byte):
    """TOPS alcançáveis: min(teto de cômputo, banda x intensidade)."""
    c = validar_chip(chip)
    i = _num(intensidade_ops_por_byte, "intensidade")
    teto_banda = c["banda_gbs"] * i / 1000.0
    alcancavel = min(c["tops"], teto_banda)
    return {
        "tops_alcancaveis": round(alcancavel, 3),
        "teto_computo_tops": c["tops"],
        "teto_banda_tops": round(teto_banda, 3),
        "gargalo": "memória" if teto_banda < c["tops"] else "cômputo",
        "ponto_equilibrio_ops_byte": round(ponto_de_equilibrio(c), 2),
    }


def estimar(chip, modelo, prompt_tokens=512, saida_tokens=256, batch=1):
    """Estima prefill (cômputo) e decode (memória) de um modelo num chip.

    Decode lê todos os pesos a cada token (batch 1): tok/s ~= banda/pesos.
    Prefill processa o prompt de uma vez: FLOPs ~= 2 x params x tokens.
    Cache KV estimado em 0,02 MB por token por bilhão de parâmetros.
    """
    c = validar_chip(chip)
    m = validar_modelo(modelo)
    prompt = int(_num(prompt_tokens, "prompt_tokens"))
    saida = int(_num(saida_tokens, "saida_tokens"))
    lote = int(_num(batch, "batch"))
    pesos = pesos_gb(m)
    kv_gb = 0.00002 * m["parametros_b"] * (prompt + saida) * lote
    total_gb = pesos + kv_gb
    cabe = total_gb <= c["memoria_gb"]
    # intensidade do decode: 2*params ops por token / pesos lidos
    intensidade_decode = 2.0 / m["bytes_por_param"] * lote
    roof = teto_roofline(c, intensidade_decode)
    tok_s = c["banda_gbs"] / pesos * lote if pesos else 0.0
    # teto por cômputo no decode (raramente manda com batch pequeno)
    tok_s_computo = c["tops"] * 1e12 / (2.0 * m["parametros_b"] * 1e9)
    tok_s = min(tok_s, tok_s_computo)
    prefill_s = 2.0 * m["parametros_b"] * 1e9 * prompt / (c["tops"] * 1e12)
    decode_s = saida / tok_s if tok_s else float("inf")
    energia_wh = c["potencia_w"] * (prefill_s + decode_s) / 3600.0
    return {
        "chip": c["nome"], "modelo": m["nome"], "cabe_na_memoria": cabe,
        "pesos_gb": round(pesos, 3), "cache_kv_gb": round(kv_gb, 3),
        "total_gb": round(total_gb, 3), "memoria_chip_gb": c["memoria_gb"],
        "gargalo_decode": roof["gargalo"],
        "intensidade_decode_ops_byte": round(intensidade_decode, 2),
        "ponto_equilibrio_ops_byte": roof["ponto_equilibrio_ops_byte"],
        "prefill_s": round(prefill_s, 4),
        "decode_tok_s": round(tok_s, 2),
        "decode_s": round(decode_s, 3),
        "tempo_total_s": round(prefill_s + decode_s, 3),
        "energia_wh": round(energia_wh, 5),
        "tops_por_watt": round(c["tops"] / c["potencia_w"], 3),
        "rotulo": ROTULO,
    }


def comparar(entrada=None):
    """Compara chips x um modelo; entrada opcional sobrescreve a demo."""
    entrada = entrada or {}
    if not isinstance(entrada, dict):
        raise ValueError("entrada precisa ser objeto JSON")
    chips = entrada["chips"] if "chips" in entrada else CHIPS
    modelo = entrada.get("modelo") or MODELOS[1]
    if not isinstance(chips, list) or not chips:
        raise ValueError("chips precisa ser lista não vazia")
    prompt = entrada.get("prompt_tokens", 512)
    saida = entrada.get("saida_tokens", 256)
    batch = entrada.get("batch", 1)
    linhas = [estimar(c, modelo, prompt, saida, batch) for c in chips]
    viaveis = [l for l in linhas if l["cabe_na_memoria"]]
    viaveis.sort(key=lambda l: l["tempo_total_s"])
    for i, l in enumerate(viaveis, 1):
        l["posicao"] = i
    for l in linhas:
        l.setdefault("posicao", None)
    return {
        "agente": "ara954", "nome": "Hardware de IA",
        "data_referencia": DATA_REFERENCIA, "rotulo": ROTULO,
        "modelo": validar_modelo(modelo),
        "prompt_tokens": int(prompt), "saida_tokens": int(saida),
        "batch": int(batch),
        "resultados": linhas,
        "vencedor": viaveis[0]["chip"] if viaveis else None,
        "leitura": ("No decode com batch pequeno manda a banda de memória, "
                    "não os TOPS: chip com cômputo sobrando e banda curta "
                    "espera os pesos chegarem."),
    }


def demo():
    """Demo determinística: Ara-Médio 8B INT8 nos quatro chips fictícios."""
    return comparar()


def grafico_svg():
    """Roofline dos chips fictícios (determinístico, gerado pelo código)."""
    larg, alt, mx, my = 880, 460, 80, 40
    # eixos log2: intensidade 0.5..1024 ops/byte; TOPS 1..4096
    def x(i):
        return mx + (math.log2(i) + 1) / 11 * (larg - mx - 30)
    def y(t):
        return alt - my - math.log2(max(t, 1)) / 12 * (alt - my - 50)
    cores = ["#c96f2e", "#2e7dc9", "#3d9b4f", "#b03a5b"]
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{larg}" height="{alt}" viewBox="0 0 {larg} {alt}">',
         '<rect width="100%" height="100%" fill="#0e3d24"/>',
         '<text x="80" y="28" font-family="monospace" font-size="17" fill="#f2e8c9">ARA 954 — roofline de brinquedo (chips fictícios)</text>']
    for i in (0.5, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024):
        p.append(f'<line x1="{x(i):.1f}" y1="{y(1):.1f}" x2="{x(i):.1f}" y2="{y(4096):.1f}" stroke="#1d5c38"/>')
        p.append(f'<text x="{x(i)-8:.1f}" y="{alt-14}" font-family="monospace" font-size="11" fill="#bcd8c2">{i:g}</text>')
    for t in (1, 4, 16, 64, 256, 1024, 4096):
        p.append(f'<line x1="{mx}" y1="{y(t):.1f}" x2="{larg-30}" y2="{y(t):.1f}" stroke="#1d5c38"/>')
        p.append(f'<text x="30" y="{y(t)+4:.1f}" font-family="monospace" font-size="11" fill="#bcd8c2">{t}</text>')
    for chip, cor in zip(CHIPS, cores):
        eq = ponto_de_equilibrio(chip)
        pts = []
        for i in (0.5, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024):
            pts.append(f"{x(i):.1f},{y(min(chip['tops'], chip['banda_gbs']*i/1000)):.1f}")
        p.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{cor}" stroke-width="3"/>')
        p.append(f'<circle cx="{x(eq):.1f}" cy="{y(chip["tops"]):.1f}" r="5" fill="{cor}"/>')
        p.append(f'<text x="{x(eq)+9:.1f}" y="{y(chip["tops"])-6:.1f}" font-family="monospace" font-size="12" fill="{cor}">{chip["nome"]} · {chip["tops"]:g} TOPS</text>')
    p.append(f'<text x="{larg-330}" y="{alt-14}" font-family="monospace" font-size="11" fill="#bcd8c2">intensidade aritmética (ops/byte, log)</text>')
    p.append('<text x="80" y="452" font-family="monospace" font-size="10" fill="#8fb89b">simulação rotulada — não mede hardware real</text>')
    p.append("</svg>")
    return "\n".join(p) + "\n"
