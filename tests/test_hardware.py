import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from hardware.core import (CHIPS, MODELOS, comparar, demo, estimar,
                           grafico_svg, pesos_gb, ponto_de_equilibrio,
                           teto_roofline)
from hardware.server import Manipulador
from http.server import ThreadingHTTPServer


class TestNucleo(unittest.TestCase):
    def test_pesos(self):
        self.assertEqual(pesos_gb(MODELOS[1]), 8.0)
        self.assertEqual(pesos_gb(MODELOS[3]), 140.0)

    def test_equilibrio(self):
        # Vetor Pro: 989 TOPS / 3350 GB/s -> ~295 ops/byte
        self.assertAlmostEqual(ponto_de_equilibrio(CHIPS[2]), 295.22, places=1)

    def test_roofline_memoria_e_computo(self):
        baixo = teto_roofline(CHIPS[2], 2.0)
        self.assertEqual(baixo["gargalo"], "memória")
        self.assertAlmostEqual(baixo["tops_alcancaveis"], 6.7, places=1)
        alto = teto_roofline(CHIPS[2], 1000.0)
        self.assertEqual(alto["gargalo"], "cômputo")
        self.assertEqual(alto["tops_alcancaveis"], 989.0)

    def test_decode_limitado_por_banda(self):
        # 8 GB de pesos, banda 1008 GB/s -> 126 tok/s
        r = estimar(CHIPS[1], MODELOS[1])
        self.assertAlmostEqual(r["decode_tok_s"], 126.0, places=1)
        self.assertEqual(r["gargalo_decode"], "memória")
        self.assertTrue(r["cabe_na_memoria"])

    def test_nao_cabe(self):
        r = estimar(CHIPS[0], MODELOS[3])
        self.assertFalse(r["cabe_na_memoria"])

    def test_foton_tops_nao_salva_banda_curta(self):
        # Fóton tem 2x os TOPS do Vetor, mas banda 6,5x menor: perde no decode
        foton = estimar(CHIPS[3], MODELOS[1])
        vetor = estimar(CHIPS[2], MODELOS[1])
        self.assertLess(foton["decode_tok_s"], vetor["decode_tok_s"])

    def test_batch_melhora_intensidade(self):
        um = estimar(CHIPS[1], MODELOS[1], batch=1)
        oito = estimar(CHIPS[1], MODELOS[1], batch=8)
        self.assertGreater(oito["intensidade_decode_ops_byte"],
                           um["intensidade_decode_ops_byte"])

    def test_demo_deterministica_e_rotulada(self):
        self.assertEqual(demo(), demo())
        d = demo()
        self.assertIn("fictícios", d["rotulo"])
        self.assertEqual(d["vencedor"], "Vetor Pro 80")
        posicoes = [l["posicao"] for l in d["resultados"] if l["posicao"]]
        self.assertEqual(sorted(posicoes), [1, 2, 3])

    def test_entrada_invalida(self):
        with self.assertRaises(ValueError):
            estimar({"nome": "X", "tops": -1, "memoria_gb": 8, "banda_gbs": 10},
                    MODELOS[0])
        with self.assertRaises(ValueError):
            comparar({"chips": []})

    def test_grafico_deterministico(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("roofline", grafico_svg())


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        cls.porta = cls.srv.server_address[1]
        cls.t = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.t.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def _get(self, rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as r:
            return r.status, r.read().decode()

    def test_health(self):
        status, corpo = self._get("/api/health")
        d = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual(d, {"ok": True, "agente": "ara954", "porta": 9540,
                             "nome": "Hardware de IA", "simulacao_rotulada": True})

    def test_demo_e_pagina(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["vencedor"], "Vetor Pro 80")
        _, pagina = self._get("/")
        self.assertIn("Hardware de IA", pagina)
        self.assertIn("SIMULAÇÃO ROTULADA", pagina)

    def test_post_comparar(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/comparar",
            data=json.dumps({"batch": 2}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            d = json.loads(r.read())
        self.assertEqual(d["batch"], 2)


if __name__ == "__main__":
    unittest.main()
