# Mini LAB — Cadastro de fornecedores com n8n

O setor de cadastro consulta o CEP da sede de um fornecedor, classifica o pedido e registra uma minuta de resposta. A situação `APTO` indica que o endereço é de Mato Grosso e o pedido pode seguir para análise documental. O laboratório usa pedidos fictícios.

## 1. Instalação e tabela

A rodada registrada usou n8n 2.49.8 em `http://127.0.0.1:5678`, com `GENERIC_TIMEZONE=America/Cuiaba` e uma conta de proprietário. Em uma instalação nova, suba o contêiner com volume próprio e crie a conta no primeiro acesso. Se a Aula 14 estiver usando a porta 5678, escolha outra porta livre na criação do contêiner, ajuste `N8N_URL` no seu `.env` e use a porta escolhida nos endereços de webhook e do formulário. [Instalação Docker do n8n](https://docs.n8n.io/hosting/installation/docker/)

```bash
docker run -d --name n8n_minilab --restart unless-stopped \
  -p 127.0.0.1:5678:5678 \
  -e GENERIC_TIMEZONE=America/Cuiaba -e TZ=America/Cuiaba \
  -e N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true \
  -v n8n_minilab_data:/home/node/.n8n \
  docker.n8n.io/n8nio/n8n:2.49.8
```

Na **Overview**, abra **Workflows** para localizar os fluxos, **Credentials** para ver as credenciais dos nós, **Executions** para acompanhar as execuções e **Data tables** para abrir `cadastro_fornecedores`. Em uma instalação nova, crie a tabela no mesmo projeto dos workflows. Estas são as onze colunas iniciais, todas do tipo **String**.

| Coluna | Conteúdo |
| --- | --- |
| `protocolo` | Número de referência do pedido |
| `razao_social` | Nome empresarial |
| `cnpj` | CNPJ formatado |
| `email` | Contato informado |
| `cep` | CEP informado no pedido |
| `municipio` | Município retornado pela consulta |
| `uf` | Sigla do estado retornada pela consulta |
| `logradouro` | Logradouro retornado pela consulta |
| `situacao` | Resultado da triagem |
| `mensagem` | Minuta para conferência |
| `consultado_em` | Data e hora local, no formato `dd/MM/yyyy HH:mm` |

Na etapa de expressões, acrescente `bairro` e `codigo_ibge`, também do tipo **String**. A tabela tem 13 colunas de negócio. O n8n mantém os campos de sistema da tabela.

## 2. Workflow manual

Para praticar a montagem, crie um workflow em branco e siga as conexões abaixo. O [workflow01-consulta-cep.json](workflow01-consulta-cep.json) contém a versão completa e pode ser consultado ou importado em outra instância. O menu do workflow em uma instância nova oferece **Import from File**.

| Nó | Tipo e configuração |
| --- | --- |
| **Iniciar consulta manual** | **Manual Trigger** |
| **Dados do pedido** | **Edit Fields** com `protocolo`, `razao_social`, `cnpj`, `representante`, `email` e `cep`; use `78048-000` no teste inicial |
| **Consultar CEP** | **HTTP Request**, método **GET**, URL em modo **Expression** conforme o exemplo abaixo |
| **Endereço em MT?** | **If** com comparação de texto `{{ $json.state }}` igual a `MT` |
| **Apto para cadastro** | **Edit Fields** ligado a **true**, com `situacao` igual a `APTO` |
| **Conferência manual** | **Edit Fields** ligado a **false**, com `situacao` igual a `CONFERENCIA MANUAL` |
| **Registrar pedido** | **Data Table**, recurso **Row**, operação **Insert**, tabela `cadastro_fornecedores`, **Map Automatically**; conecte a saída dos dois **Edit Fields** a este nó |

Conecte os quatro primeiros nós na ordem da tabela. Em cada ramo, use `{{ $('Dados do pedido').item.json.protocolo }}` para recuperar o protocolo original. Aplique o mesmo padrão à razão social, ao CNPJ, ao e-mail e ao CEP. Para `municipio`, `uf` e `logradouro`, use `$json.city`, `$json.state` e `$json.street`, respectivamente. Preencha `consultado_em` com `{{ $now.setZone('America/Cuiaba').toFormat('dd/MM/yyyy HH:mm') }}`. Use o JSON exportado como referência para a minuta de cada ramo.

```text
https://brasilapi.com.br/api/cep/v2/{{ $json.cep.replace(/\D/g, '') }}
```

Clique em **Execute workflow**. Abra cada nó executado e alterne entre **Table** e **JSON** nos painéis **Input** e **Output** da *Node Detail View* (NDV). A primeira execução deve mostrar **true** no If e uma linha gravada com `APTO`. Troque o CEP de **Dados do pedido** para `69900-100` e execute de novo. O If segue por **false**, com a UF `AC`. Confira o **Edit Fields** de cada ramo na execução correspondente. As execuções [#3](http://127.0.0.1:5678/workflow/mFvr0G1gzYFHaHCl/executions/3) e [#4](http://127.0.0.1:5678/workflow/mFvr0G1gzYFHaHCl/executions/4) validaram, respectivamente, os ramos **true** e **false** em modo `cli`. O histórico desses testes registra os dados de cada nó. O passo acima permite conferir visualmente os painéis no editor.

## 3. Expressões de bairro, IBGE e prazo

Nos dois **Edit Fields** do fluxo manual, configure `bairro` como `{{ $json.neighborhood }}` e `codigo_ibge` como `{{ $json.ibge.city }}`. O nó HTTP consulta a BrasilAPI e envia o CEP sem formatação. [Documentação da BrasilAPI](https://brasilapi.com.br/docs)

No campo `mensagem` de **Conferência manual**, inclua “encaminhe o comprovante de endereço da sede até … (prazo de cinco dias úteis)” e substitua as reticências pela expressão abaixo. Ela conta a partir do dia seguinte, no fuso de Cuiabá. A regra exclui sábados e domingos. Feriados em dias de semana entram na contagem. Execute até o If com o CEP de Rio Branco para carregar a entrada do ramo **false**. Abra **Expression** no campo `mensagem` e confira a data na prévia **Result** antes de executar o workflow inteiro.

```js
{{ $now.setZone('America/Cuiaba')
  .plus({ days: $now.setZone('America/Cuiaba').weekday <= 5
    ? 7 : 12 - $now.setZone('America/Cuiaba').weekday })
  .toFormat('dd/MM/yyyy') }}
```

A expressão do prazo foi avaliada pelo motor do n8n antes da execução e retornou **04/12/2026** para o teste de 27/11/2026. Na execução [#5](http://127.0.0.1:5678/workflow/mFvr0G1gzYFHaHCl/executions/5), a saída **false** gravou `Papouco`, código `1200401` e o mesmo prazo na minuta. Na execução [#6](http://127.0.0.1:5678/workflow/mFvr0G1gzYFHaHCl/executions/6), a saída **true** gravou `Alvorada` e código `5103403`.

## 4. Rotina diária em produção local

A [rotina diária](http://127.0.0.1:5678/workflow/QCPSGCwMTvbfP5SO) está publicada nesta instância para **08h00, todos os dias, em `America/Cuiaba`**. Para repetir em outra instância, importe [workflow02-rotina-diaria.json](workflow02-rotina-diaria.json), verifique o fuso em **Settings** do workflow e clique em **Publish**. A lista do nó **Pedidos do dia** é fixa para o exercício. A cada execução, o fluxo insere novas linhas para esse lote fictício. [Schedule Trigger do n8n](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.scheduletrigger/)

Para repetir o teste, configure o **Schedule Trigger** para **Minutes**, intervalo **5**, salve e publique a alteração. Abra **Executions** após uma execução automática, clique em **Consultar CEP** e leia os totais das saídas **Success** e **Error**. Some as saídas de todas as rodadas de **Registrar pedido** para contar as linhas gravadas. Volte o gatilho para **Days**, a cada **1 dia**, às **08h00**, e publique de novo.

| Execução | Modo | Duração | Itens em Success | Itens em Error | Linhas gravadas |
| --- | --- | ---: | ---: | ---: | ---: |
| [#5](http://127.0.0.1:5678/workflow/QCPSGCwMTvbfP5SO/executions/5) | `trigger` | 3,754 s | 4 | 1 | 5 |

A execução #5 começou em **27/11/2026 às 14h05min59s** no horário de Cuiabá, com a regra de cinco minutos. O nó **Consultar CEP** usa **Continue (using error output)**. No teste, o erro seguiu para **CEP não localizado**, recebeu uma minuta de conferência e gerou uma linha. Por isso, o status da execução inteira foi `success`.

## 5. Arquivos JSON e API

Os três JSONs desta pasta foram extraídos dos fluxos da instância local e preparados para importação. Em cada arquivo, `nodes` tem os nós e seus parâmetros, `connections` liga as saídas aos nós de destino e `settings` registra o fuso e a ordem de execução. Para baixar outra cópia, abra o menu **⋯** no editor do fluxo e use **Download** ou **Export JSON**, conforme o nome na interface.

O cliente Python usa a API pública e a chave fica em `.env`, com permissão `600` e ignorado pelo Git. O cliente usa a chave `projeto_aula13`, criada na interface do n8n desta instalação. Se for reproduzir em outra instalação, crie uma chave em **Settings → n8n API**, copie `.env.example` para `.env` e preencha `N8N_URL` e `N8N_API_KEY`. [Autenticação da API do n8n](https://docs.n8n.io/api/authentication/)

```bash
cd minilab_n8n
python3 cliente_n8n.py listar
python3 cliente_n8n.py execucoes QCPSGCwMTvbfP5SO
```

Os dois comandos foram executados com sucesso. O primeiro listou três workflows e o segundo consulta o histórico da rotina pelo ID. Se importar em outra instância, use o ID mostrado por `listar`.

## 6. Ficha de governança

| Campo | Registro |
| --- | --- |
| Dados pessoais gravados | Nome do representante na minuta e no histórico de execução. E-mail de contato na tabela e no histórico. Endereço da sede e CEP podem identificar uma pessoa se forem vinculados a ela. |
| Retenção das execuções | Configuração padrão desta instalação, com execução finalizada elegível à limpeza após 336 horas (14 dias) ou antes se exceder o limite de 10 mil execuções; a Data table tem armazenamento próprio. [Política de limpeza do n8n](https://docs.n8n.io/hosting/scaling/execution-data/) |
| Acesso à pasta e à cópia de segurança | O usuário `node` do contêiner grava no volume `n8n_minilab_data`. Administradores do host e operadores com acesso ao Docker podem acessá-lo. A cópia fica no diretório privado do usuário local, com acesso também possível para administradores do host. |
| Revisão antes de enviar | Um servidor responsável pelo cadastro de fornecedores deve conferir protocolo, endereço e prazo antes de enviar a resposta. O workflow termina com o registro da minuta para essa revisão. |

Os workflows, as linhas de `cadastro_fornecedores` e o histórico estão no SQLite do volume Docker `n8n_minilab_data`, em `/home/node/.n8n/database.sqlite` dentro do contêiner. A cópia local em `~/.local/share/n8n-minilab/backups/` contém um snapshot SQLite validado e o arquivo `config`. O diretório tem permissão `700` e o arquivo compactado tem permissão `600`.

## Desafio opcional

O [workflow03-formulario-fornecedor.json](workflow03-formulario-fornecedor.json) é o export do formulário já publicado. Abra [o formulário local](http://127.0.0.1:5678/form/cadastro-fornecedor) e, se quiser reproduzir, envie razão social, CNPJ, representante e e-mail fictícios acompanhados de um CEP real de teste, como `78048-000`. Em **Executions**, localize a execução de modo `webhook`. A [execução #2](http://127.0.0.1:5678/workflow/Jjcemwb7x8cFy7nS/executions/2) já registra um recebimento pelo formulário, com uma linha inserida na tabela.
