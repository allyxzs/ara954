"""Página do ARA 954: placa de circuito vista de cima, chips e trilhas."""

PAGINA_HTML = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 954 — Hardware de IA</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:ui-monospace,Menlo,monospace;
background:#07281a;color:#e9f2df}
.placa{max-width:1080px;margin:22px auto;padding:26px 30px 34px;position:relative;
background:
 repeating-linear-gradient(0deg,transparent 0 46px,rgba(201,111,46,.16) 46px 48px),
 repeating-linear-gradient(90deg,transparent 0 46px,rgba(201,111,46,.12) 46px 48px),
 radial-gradient(circle at 12% 20%,rgba(233,242,223,.06) 0 90px,transparent 91px),
 #0e3d24;border:3px solid #c96f2e;border-radius:18px;
box-shadow:inset 0 0 0 6px #0a2f1c,0 18px 40px rgba(0,0,0,.5)}
.furo{position:absolute;width:22px;height:22px;border-radius:50%;background:#07281a;
border:4px solid #c9a24b}
.silk{color:#f2e8c9;letter-spacing:.14em;text-transform:uppercase}
h1{margin:4px 0 2px;font-size:30px}.sub{color:#bcd8c2;margin:0 0 18px}
.selo{display:inline-block;border:1.5px dashed #c9a24b;color:#f2e8c9;padding:4px 10px;
border-radius:4px;font-size:12px;margin-bottom:16px}
.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(225px,1fr));gap:20px}
.chip{background:#15181c;border:2px solid #3a4048;border-radius:8px;padding:16px 16px 13px;
position:relative;color:#e8e8e8;box-shadow:0 6px 14px rgba(0,0,0,.45)}
.chip:before,.chip:after{content:"";position:absolute;top:10px;bottom:10px;width:8px;
background:repeating-linear-gradient(0deg,#c9c9c9 0 5px,transparent 5px 13px)}
.chip:before{left:-10px}.chip:after{right:-10px}
.chip h2{margin:0 0 2px;font-size:17px;color:#f2e8c9}
.chip .nota{font-size:11px;color:#9aa3ad;margin-bottom:10px}
.chip dl{display:grid;grid-template-columns:1fr auto;gap:3px 8px;font-size:13px;margin:0}
.chip dt{color:#9aa3ad}.chip dd{margin:0;text-align:right}
.veredito{margin-top:11px;padding-top:9px;border-top:1px dashed #3a4048;font-size:13px}
.ok{color:#7dd87d}.nao{color:#e08a8a}.gargalo{color:#e8b34b}
.controles{display:flex;flex-wrap:wrap;gap:14px;align-items:end;margin:22px 0 6px;
background:rgba(7,40,26,.75);border:1.5px solid #2c6b45;border-radius:10px;padding:14px 16px}
label{font-size:12px;color:#bcd8c2;display:block;margin-bottom:4px}
select,input{background:#0a2f1c;color:#f2e8c9;border:1.5px solid #c96f2e;border-radius:5px;
padding:7px 9px;font:inherit}
button{background:#c96f2e;color:#fff7e8;border:0;border-radius:6px;padding:9px 18px;
font:inherit;cursor:pointer}button:hover{background:#dd8038}
#resumo{margin-top:14px;color:#f2e8c9;min-height:1.4em}
footer{margin-top:20px;font-size:12px;color:#8fb89b}
</style></head><body>
<main class="placa">
<span class="furo" style="top:12px;left:12px"></span><span class="furo" style="top:12px;right:12px"></span>
<span class="furo" style="bottom:12px;left:12px"></span><span class="furo" style="bottom:12px;right:12px"></span>
<p class="silk" style="margin:0;font-size:12px">ARA-954 · REV A · 127.0.0.1:9540</p>
<h1>Hardware de IA</h1>
<p class="sub">Chips e aceleradores desenhados para modelos — TOPS, memória, banda e o gargalo entre eles.</p>
<span class="selo">SIMULAÇÃO ROTULADA — chips e modelos fictícios, roofline de brinquedo; não mede hardware real</span>
<section class="grade" id="grade" aria-live="polite"></section>
<form class="controles" id="form">
<div><label for="modelo">Modelo fictício</label><select id="modelo">
<option value="3,0.5">Ara-Lite 3B INT4</option>
<option value="8,1" selected>Ara-Médio 8B INT8</option>
<option value="32,1">Ara-Grande 32B INT8</option>
<option value="70,2">Ara-Enorme 70B FP16</option></select></div>
<div><label for="prompt">Prompt (tokens)</label><input id="prompt" type="number" value="512" min="1"></div>
<div><label for="saida">Saída (tokens)</label><input id="saida" type="number" value="256" min="1"></div>
<div><label for="batch">Batch</label><input id="batch" type="number" value="1" min="1" max="64"></div>
<button type="submit">Soldar e comparar</button>
</form>
<p id="resumo"></p>
<footer>Local e privado: roda só em 127.0.0.1:9540, sem rede externa. No decode com batch pequeno manda a banda de memória, não os TOPS.</footer>
</main>
<script>
const nomes={"Bolso NPU-4":"NPU de notebook fino","Brasa X2":"placa de estação de trabalho",
"Vetor Pro 80":"acelerador de datacenter","Fóton-1 (experimental)":"cômputo sobrando, banda curta"};
async function comparar(ev){
 if(ev)ev.preventDefault();
 const [p,b]=document.getElementById('modelo').value.split(',').map(Number);
 const corpo={modelo:{nome:document.getElementById('modelo').selectedOptions[0].text,
  parametros_b:p,bytes_por_param:b},
  prompt_tokens:+document.getElementById('prompt').value,
  saida_tokens:+document.getElementById('saida').value,
  batch:+document.getElementById('batch').value};
 const r=await fetch('/api/comparar',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify(corpo)});
 const d=await r.json();
 document.getElementById('grade').innerHTML=d.resultados.map(l=>`
  <article class="chip"><h2>${l.chip}</h2><div class="nota">${nomes[l.chip]||''}</div>
  <dl><dt>pesos + KV</dt><dd>${l.total_gb} / ${l.memoria_chip_gb} GB</dd>
  <dt>decode</dt><dd>${l.decode_tok_s} tok/s</dd>
  <dt>prefill</dt><dd>${l.prefill_s} s</dd>
  <dt>tempo total</dt><dd>${l.tempo_total_s} s</dd>
  <dt>energia</dt><dd>${l.energia_wh} Wh</dd>
  <dt>TOPS/W</dt><dd>${l.tops_por_watt}</dd></dl>
  <div class="veredito">${l.cabe_na_memoria
    ? `<span class="ok">● cabe</span> · posição ${l.posicao} · gargalo: <span class="gargalo">${l.gargalo_decode}</span>`
    : '<span class="nao">● não cabe na memória</span>'}</div></article>`).join('');
 document.getElementById('resumo').textContent=
  (d.vencedor?`Vencedor nesta carga: ${d.vencedor}. `:'Nenhum chip comporta o modelo. ')+d.leitura;
}
document.getElementById('form').addEventListener('submit',comparar);
comparar();
</script></body></html>
"""
