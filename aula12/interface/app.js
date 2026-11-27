'use strict';

const $ = (selector) => document.querySelector(selector);
const todos = (selector) => [...document.querySelectorAll(selector)];

const agentes = [
  ['assessor', 'Assessor', 'Coordena o fluxo e grava o quadro semanal.', '❖'],
  ['conferente-prazos', 'Conferente de prazos', 'Calcula vencimentos e prioriza pedidos.', '◷'],
  ['redator-oficios', 'Redator de ofícios', 'Lê os pedidos e escreve as minutas.', '✎'],
  ['revisor-lgpd', 'Revisor LGPD', 'Confere privacidade e fidelidade ao pedido.', '✓'],
];
const formatarNumero = new Intl.NumberFormat('pt-BR');
const formatarCusto = new Intl.NumberFormat('pt-BR', {style: 'currency', currency: 'USD', maximumFractionDigits: 6});

let base;
let rodadaAoVivo;
let modo = 'equipe';
let protocolo;
let arquivo = 'minuta';
let timer;
let executando = false;

function elemento(tag, texto, classe) {
  const item = document.createElement(tag);
  if (texto !== undefined) item.textContent = texto;
  if (classe) item.className = classe;
  return item;
}

function status(texto, classe = '') {
  return elemento('span', texto, ('pill ' + classe).trim());
}

function rodada() {
  return modo === 'live' ? rodadaAoVivo : base[modo];
}

function custo(dados) {
  return dados.consumo.reduce((total, sessao) => total + sessao.custo, 0);
}

function abrirAgente(id, titulo, descricao) {
  const detalhe = base.agentes[id];
  $('#detalhe-titulo').textContent = titulo;
  const conteudo = $('#detalhe-conteudo');
  conteudo.replaceChildren(elemento('p', descricao), elemento('p', 'Modelo · ' + detalhe.modelo));
  for (const [tituloSecao, texto] of [['Instruções', detalhe.prompt], ['Permissões', detalhe.permissoes]]) {
    const bloco = elemento('section', undefined, 'dialog-block');
    bloco.append(elemento('h3', tituloSecao), elemento('pre', texto));
    conteudo.append(bloco);
  }
  $('#detalhe').showModal();
}

function exibirAgentes() {
  const cards = agentes.map(([id, titulo, descricao, icone]) => {
    const card = elemento('button', undefined, 'agent-card');
    card.type = 'button';
    const marca = elemento('span', icone, 'agent-icon');
    marca.setAttribute('aria-hidden', 'true');
    const chamadas = rodada().chamadas.filter((chamada) => chamada.agente === id).length;
    const texto = modo === 'build' ? 'Fora desta rodada' : id === 'assessor' ? 'Coordenador' :
      chamadas === 1 ? '1 delegação' : chamadas + ' delegações';
    const rodape = elemento('div', undefined, 'agent-meta');
    rodape.append(status(texto));
    card.append(marca, elemento('h3', titulo), elemento('p', descricao), rodape);
    card.addEventListener('click', () => abrirAgente(id, titulo, descricao));
    return card;
  });
  $('#lista-agentes').replaceChildren(...cards);
}

function formatarDocumento(texto) {
  return texto.trim().split(/\n\s*\n/).map((bloco) => {
    if (/^#+ /.test(bloco)) return elemento('h4', bloco.replace(/^#+ /, ''));
    const paragrafo = elemento('p');
    for (const [indice, parte] of bloco.split('**').entries()) {
      paragrafo.append(indice % 2 ? elemento('strong', parte) : document.createTextNode(parte));
    }
    return paragrafo;
  });
}

function assuntoLimpo(assunto) {
  return assunto.replaceAll('**', '').trim();
}

function pendenciaDoQuadro(documento) {
  if (documento.pendencia) return documento.pendencia;
  const trecho = rodada().quadro.split('\n').find((linha) =>
    linha.startsWith('- ') && linha.includes(documento.id));
  const texto = trecho?.replaceAll('**', '').trim() || '';
  return texto.replace(new RegExp('^- ' + documento.id + ':?\\s*'), '');
}

function visualizarDocumento() {
  const documentos = rodada().documentos;
  const documento = documentos.find((item) => item.id === protocolo) || documentos[0];
  if (!documento) return;
  protocolo = documento.id;
  for (const botao of todos('[data-protocolo]')) {
    botao.setAttribute('aria-pressed', botao.dataset.protocolo === protocolo);
  }
  for (const botao of todos('[data-arquivo]')) {
    botao.setAttribute('aria-pressed', botao.dataset.arquivo === arquivo);
  }
  $('#protocolo-id').textContent = documento.id;
  $('#protocolo-assunto').textContent = assuntoLimpo(documento.assunto);
  $('#protocolo-prazo').textContent = documento.prazo + ' · ' + documento.situacao;
  $('#protocolo-prazo').className = 'pill ' + (documento.situacao === 'URGENTE' ? 'warn' : 'good');
  const texto = arquivo === 'parecer' ?
    [documento.parecer, pendenciaDoQuadro(documento)].filter(Boolean).join('\n\n') : documento[arquivo];
  $('#documento').replaceChildren(...formatarDocumento(texto));
  $('#documento').scrollTop = 0;
}

function exibirProtocolos() {
  const lista = rodada().documentos.map((documento) => {
    const botao = elemento('button', undefined, 'protocol-button');
    botao.type = 'button';
    botao.dataset.protocolo = documento.id;
    botao.append(elemento('strong', documento.id), elemento('span', assuntoLimpo(documento.assunto)));
    botao.addEventListener('click', () => {
      protocolo = documento.id;
      visualizarDocumento();
    });
    return botao;
  });
  $('#lista-protocolos').replaceChildren(...lista);
  $('#quadro-texto').textContent = rodada().quadro;
  visualizarDocumento();
}

function exibirDelegacoes() {
  const chamadas = rodada().chamadas.map((chamada) => {
    const detalhe = elemento('details', undefined, 'call');
    const titulo = agentes.find(([id]) => id === chamada.agente)?.[1] || chamada.agente;
    const completo = chamada.situacao === 'completed';
    const sumario = elemento('summary');
    sumario.append(elemento('span', titulo), status(completo ? 'Concluída' : 'Interrompida', completo ? 'good' : 'warn'));
    const corpo = elemento('div', undefined, 'call-content');
    const recebido = chamada.recebido.replace(/<\/?task(?:_result)?\b[^>]*>/g, '').trim();
    for (const [rotulo, texto] of [['Texto enviado', chamada.enviado], ['Resultado devolvido', recebido]]) {
      const bloco = elemento('div');
      bloco.append(elemento('h3', rotulo), elemento('pre', texto || 'Sem registro.'));
      corpo.append(bloco);
    }
    detalhe.append(sumario, corpo);
    return detalhe;
  });
  if (!chamadas.length) chamadas.push(elemento('p', 'O agente build executou a rotina diretamente.'));
  $('#lista-chamadas').replaceChildren(...chamadas);
}

function exibirConsumo() {
  const comparacao = [
    ['Com equipe', modo === 'live' ? rodadaAoVivo : base.equipe],
    ['Sem subagentes', base.build],
  ];
  const maximo = Math.max(...comparacao.map(([, dados]) => dados.consumo[0].contexto));
  $('#comparacao').replaceChildren(...comparacao.map(([titulo, dados]) => {
    const card = elemento('article', undefined, 'compare-card');
    const contexto = dados.consumo[0].contexto;
    const barra = elemento('meter');
    barra.max = maximo;
    barra.value = contexto;
    barra.setAttribute('aria-label', 'Contexto final em tokens');
    card.append(
      elemento('h3', titulo),
      elemento('p', formatarNumero.format(contexto) + ' tokens no contexto final da sessão principal'),
      barra,
      elemento('p', 'Custo total · ' + formatarCusto.format(custo(dados))),
    );
    return card;
  }));
  $('#medidas').replaceChildren(...rodada().consumo.map((sessao) => {
    const tr = elemento('tr');
    tr.append(elemento('td', sessao.agente));
    for (const chave of ['entrada', 'cache_lido', 'cache_gravado', 'saida', 'contexto']) {
      tr.append(elemento('td', formatarNumero.format(sessao[chave])));
    }
    tr.append(elemento('td', formatarCusto.format(sessao.custo)));
    return tr;
  }));
  $('#sessao').textContent = 'Sessão ' + rodada().sessao + ' · ' + rodada().consumo[0].modelo;
}

function atualizar() {
  const atual = rodada();
  for (const botao of todos('[data-modo]')) {
    botao.setAttribute('aria-pressed', botao.dataset.modo === modo);
  }
  const itens = [
    ['Pedidos processados', atual.documentos.length],
    ['Pedidos urgentes', atual.documentos.filter(({situacao}) => situacao === 'URGENTE').length],
    ['Delegações', atual.chamadas.length],
    ['Custo estimado', formatarCusto.format(custo(atual))],
  ];
  $('#indicadores').replaceChildren(...itens.map(([nome, valor]) => {
    const card = elemento('article', undefined, 'metric');
    card.append(elemento('p', nome), elemento('strong', valor));
    return card;
  }));
  exibirAgentes();
  exibirProtocolos();
  exibirDelegacoes();
  exibirConsumo();
}

function mensagem(titulo, texto, classe = '') {
  $('#estado').textContent = titulo;
  $('#estado').className = ('pill ' + classe).trim();
  $('#mensagem').textContent = texto;
}

async function acompanhar() {
  try {
    const resposta = await fetch('/api/ao-vivo');
    if (!resposta.ok) throw new Error();
    const dados = await resposta.json();
    executando = dados.estado === 'executando';
    $('#executar').disabled = executando;

    if (dados.estado === 'executando') {
      const ultimo = dados.eventos.at(-1);
      const agente = agentes.find(([id]) => id === ultimo?.agente)?.[1];
      mensagem('Em execução', agente ? agente + ' devolveu uma etapa ao assessor.' : 'O assessor iniciou a rotina no OpenCode.');
      timer = setTimeout(acompanhar, 1700);
    } else if (dados.estado === 'concluido' && rodadaAoVivo?.sessao !== dados.resultado.sessao) {
      rodadaAoVivo = dados.resultado;
      modo = 'live';
      $('[data-modo="live"]').hidden = false;
      mensagem('Rodada concluída', 'As minutas desta rodada estão disponíveis abaixo.', 'good');
      atualizar();
    } else if (dados.estado === 'erro') {
      mensagem('Execução interrompida', dados.mensagem, 'warn');
    }
  } catch {
    mensagem('Conexão interrompida', 'O painel perdeu a conexão com o servidor local.', 'warn');
    $('#executar').disabled = true;
    timer = setTimeout(acompanhar, 4000);
  }
}

$('#executar').addEventListener('click', async () => {
  $('#executar').disabled = true;
  executando = true;
  mensagem('Iniciando', 'O OpenCode está preparando uma nova rodada.');
  clearTimeout(timer);
  try {
    const resposta = await fetch('/api/executar', {method: 'POST'});
    if (!resposta.ok && resposta.status !== 409) throw new Error();
    await acompanhar();
  } catch {
    executando = false;
    $('#executar').disabled = false;
    mensagem('Falha ao iniciar', 'A rodada não foi iniciada pelo servidor local.', 'warn');
  }
});

for (const botao of todos('[data-modo]')) {
  botao.addEventListener('click', () => {
    modo = botao.dataset.modo;
    if (!executando) {
      if (modo === 'live') {
        mensagem('Rodada concluída', 'As minutas desta rodada estão disponíveis abaixo.', 'good');
      } else {
        mensagem('Rodada gravada', 'Nenhuma minuta foi enviada.', 'good');
      }
    }
    atualizar();
  });
}
for (const botao of todos('[data-arquivo]')) {
  botao.addEventListener('click', () => {
    arquivo = botao.dataset.arquivo;
    visualizarDocumento();
  });
}
for (const link of todos('nav a')) {
  link.addEventListener('click', () => {
    todos('nav a').forEach((item) => item.classList.toggle('nav-current', item === link));
  });
}

async function iniciar() {
  try {
    const resposta = await fetch('/api/painel');
    if (!resposta.ok) throw new Error();
    base = await resposta.json();
    atualizar();
    $('#carregamento').hidden = true;
    $('#painel').hidden = false;
    await acompanhar();
  } catch {
    $('#carregamento').textContent = 'Não foi possível abrir os dados da execução.';
  }
}

iniciar();
