// node gerar.js pedido.json -> escreve os melhores roteiros. Zero custo: nao usa IA.
global.window = globalThis; const fs = require('fs'), D = __dirname + '/';
require(D + 'motor.js'); require(D + 'roteiros_jeff.js'); require(D + 'roteiros.js');
const p = JSON.parse(fs.readFileSync(process.argv[2])), MD = Motor.modelo(p.videos, p.t);
if (p.prontos) { console.log(JSON.stringify(p.prontos.map(z => { const q = Motor.prever(MD, { t: p.t, d: z.d, x: z.x }); return { h: z.h, c: q.c, baixo: q.baixo, alto: q.alto, ch: q.chance(5000) } }))); process.exit() }
const R = Roteiros.gerar(Motor, MD, { t: p.t, semente: p.semente, usados: p.usados, recentes: p.recentes, aprendido: p.aprendido, fmt: 'pina', cta: p.cta, limpo: p.limpo, longo: p.longo, n: 20 });
console.log(JSON.stringify(R.filter(z => z.x.length <= p.max_letras).slice(0, 5)));
