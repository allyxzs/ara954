"""CLI do ARA 954: demo, comparar, grafico, serve, --version."""
from __future__ import annotations
import json
import sys
from . import __version__
from .core import comparar, demo, grafico_svg
from .server import PORTA_PADRAO, servir

AJUDA = """ARA 954 — Hardware de IA (simulação rotulada, chips fictícios)
uso:
  ara954 demo                     comparação determinística offline
  ara954 comparar <arquivo.json>  compara chips/modelo do arquivo
  ara954 grafico [saida.svg]      roofline SVG (padrão: assets/grafico.svg)
  ara954 serve [--porta N]        página local em 127.0.0.1:9540
  ara954 --version
"""


def _imprimir(d):
    print(f"ARA 954 — Hardware de IA · {d['rotulo']}")
    print(f"modelo: {d['modelo']['nome']} · prompt {d['prompt_tokens']} tokens · "
          f"saída {d['saida_tokens']} · batch {d['batch']} · ref. {d['data_referencia']}")
    for l in d["resultados"]:
        if l["cabe_na_memoria"]:
            print(f"  {l['posicao']}º {l['chip']}: {l['decode_tok_s']} tok/s · "
                  f"total {l['tempo_total_s']} s · gargalo {l['gargalo_decode']} · "
                  f"{l['total_gb']}/{l['memoria_chip_gb']} GB · {l['energia_wh']} Wh")
        else:
            print(f"  — {l['chip']}: NÃO cabe ({l['total_gb']} GB > {l['memoria_chip_gb']} GB)")
    print(f"vencedor: {d['vencedor']}")
    print(d["leitura"])


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "ajuda"):
        print(AJUDA)
        return 0
    cmd, resto = args[0], args[1:]
    try:
        if cmd == "--version":
            print(f"ara954 {__version__}")
        elif cmd == "demo":
            _imprimir(demo())
        elif cmd == "comparar":
            if not resto:
                print("uso: ara954 comparar <arquivo.json>", file=sys.stderr)
                return 2
            with open(resto[0], encoding="utf-8") as f:
                _imprimir(comparar(json.load(f)))
        elif cmd == "grafico":
            destino = resto[0] if resto else "assets/grafico.svg"
            with open(destino, "w", encoding="utf-8", newline="\n") as f:
                f.write(grafico_svg())
            print(f"grafico escrito em {destino}")
        elif cmd == "serve":
            porta = PORTA_PADRAO
            if "--porta" in resto:
                porta = int(resto[resto.index("--porta") + 1])
            servir(porta)
        else:
            print(f"comando desconhecido: {cmd}\n{AJUDA}", file=sys.stderr)
            return 2
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
