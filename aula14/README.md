# Aula 14 — Triagem de e-mails com n8n

O Mini LAB classifica mensagens fictícias, registra o encaminhamento e permite conferir as justificativas e o custo. A primeira rodada usa a Ouvidoria da SES-MT. A adaptação usa a Superintendência de Protocolo da SEFAZ-MT como cenário didático. A etapa opcional conecta uma conta Gmail de teste ao Google Sheets.

## 1. Subir o n8n

Na instalação da aula, abra o [n8n local](http://localhost:5678). Se o contêiner estiver parado, inicie o que já guarda os dados da Aula 14.

```bash
docker ps -a --filter name=n8n_aula14
docker start n8n_aula14
curl -fsS http://localhost:5678/healthz/readiness
```

Em uma instalação nova, use um volume próprio. Este exemplo usa a versão do laboratório.

```bash
docker run -d --name n8n_aula14 --restart unless-stopped \
  -p 127.0.0.1:5678:5678 \
  -e N8N_HOST=localhost -e N8N_PORT=5678 -e N8N_PROTOCOL=http \
  -e N8N_EDITOR_BASE_URL=http://localhost:5678 \
  -e WEBHOOK_URL=http://localhost:5678/ -e N8N_SECURE_COOKIE=false \
  -e GENERIC_TIMEZONE=America/Cuiaba -e TZ=America/Cuiaba \
  -v n8n_aula14_data:/home/node/.n8n \
  n8nio/n8n:2.42.5
```

No primeiro acesso, crie a conta de proprietário. Use o mesmo volume em reinicializações e em backups. Se outra instância ocupar a porta, confira com `docker ps`. Mantenha cada instância com volume e porta próprios. Se mudar a porta da Aula 14, use no Google o endereço de redirecionamento que o n8n mostrar. [Instalação Docker do n8n](https://docs.n8n.io/hosting/installation/docker/)

## 2. Criar as tabelas e importar os workflows

Em **Overview → Data tables**, crie as tabelas no mesmo projeto dos workflows. Use os tipos abaixo para as colunas criadas pelo usuário. O n8n fornece suas próprias colunas de controle.

| Tabela | String | Boolean | Date |
| --- | --- | --- | --- |
| `triagem_ouvidoria` | `protocolo`, `mensagem_id`, `remetente`, `assunto`, `tipo`, `prioridade`, `unidade`, `resumo`, `resposta_padrao` | `dado_sensivel` | `recebido_em` |
| `triagem_falhas` | `workflow`, `no`, `erro`, `execucao` | | `ocorrido_em` |
| `triagem_protocolo` | As mesmas nove de `triagem_ouvidoria` | `dado_sensivel`, `sigilo`, `necessita_revisao` | `recebido_em` |

No editor, use **⋯ → Import from File** e escolha o JSON correspondente. Importe os arquivos conforme a etapa. Em **Credentials**, crie uma credencial OpenAI com sua chave e selecione-a no nó **Classificar e-mail**. Na variante use o nó **OpenAI Chat Model**. Em outra instância, reconfirme o nome da tabela no nó de registro e selecione credenciais e fluxos de erro locais.

## 3. Executar os e-mails fictícios e comparar as filas

1. Abra [workflow01-triagem-teste-local.json](workflows/workflow01-triagem-teste-local.json). O nó **E-mail recebido** já contém os [12 e-mails de exemplo](emails-ouvidoria-ses.json).
2. Clique em **Execute workflow** no editor. Em **Reunir classificação → Output → Table**, leia `prioridade` e `justificativa` para cada mensagem. Confira as 12 novas linhas em `triagem_ouvidoria`.
3. Em **Classificar e-mail**, acrescente à instrução de URGENTE o critério de medicamento vencido à venda. A [versão revisada](workflows/workflow01-triagem-criterio-revisado.json) já traz a alteração. Execute e compare as mesmas mensagens. Na rodada registrada, apenas `msg-004` passou de NORMAL para URGENTE. Rodar o fluxo completo grava outro lote de 12 linhas. [Avaliação da SES](avaliacao-ses.csv)
4. Importe a [triagem do Protocolo](workflows/workflow01-triagem-protocolo.json). Confira os tipos, as três prioridades, a lista fechada de unidades e os campos do esquema JSON no nó de modelo. A entrada contém [dez mensagens fictícias](emails-protocolo-sefaz.json). Dois casos com prazo incerto seguiram para REVISAR. O caso de saúde foi sinalizado e o remetente da denúncia com pedido de sigilo ficou em branco na tabela.
5. Importe o [Text Classifier](workflows/workflow04-variante-text-classifier.json), selecione a credencial no modelo e execute o mesmo lote. Compare as filas com a [avaliação do Protocolo](avaliacao-protocolo.csv).
6. Abra **Executions** para conferir a duração. Em **Classificar e-mail**, confira os tokens registrados na execução. A variante registrou estimativas. Calcule o custo do lote com tokens de entrada e saída, multiplicados pelas tarifas respectivas e divididos por um milhão. Divida o custo pelas mensagens testadas e multiplique pelo volume mensal real. [Métricas da rodada](metricas.csv)

## 4. Simular uma falha com POST

1. Importe e publique o [registro de falhas](workflows/workflow03-registro-de-falhas.json). Ele inicia por **Error Trigger**.
2. Importe a [simulação de falha](workflows/workflow05-simulacao-de-falha.json). Em **Settings → Error workflow**, selecione o registro de falhas. Salve e publique a simulação.
3. Abra **Início por webhook**. Confira **HTTP Method → POST**, **Path → aula14-simulacao-falha** e **Production URL**. Para disparar, rode:

   ```bash
   curl -X POST http://localhost:5678/webhook/aula14-simulacao-falha \
     -H 'Content-Type: application/json' -d '{}'
   ```

4. Aguarde alguns segundos e abra **Data tables → triagem_falhas**. O webhook confirma o início e o modelo inexistente provoca a falha esperada em **Classificar e-mail**. Abra o endereço salvo em `execucao` para verificar o erro. Cada POST cria uma nova tentativa. [Como o n8n executa o fluxo de erros](https://docs.n8n.io/flow-logic/error-handling/)

## 5. Conectar Gmail e Google Sheets

Use o [workflow02-triagem-producao-gmail.json](workflows/workflow02-triagem-producao-gmail.json). O gatilho consulta novas mensagens no Gmail. O fluxo classifica, registra no Sheets, aplica um rótulo e prepara um rascunho quando cabível. O aviso de urgência pode ser enviado automaticamente ao plantão de teste. A resposta ao remetente exige revisão e envio manual.

### Criar o cliente OAuth no Google

1. No n8n, abra **Novo e-mail na Ouvidoria → Connect to Gmail**. Copie o **OAuth Redirect URL**. Na configuração local usada na aula, ele é `http://localhost:5678/rest/oauth2-credential/callback`.
2. Entre no [Google Cloud Console](https://console.cloud.google.com/) com a conta escolhida. Crie ou selecione o projeto do minilab. O nome do projeto no topo confirma a seleção.
3. Em **APIs & Services → Library**, ative **Gmail API**, **Google Sheets API** e **Google Drive API**. O selo **API Enabled** indica que o serviço está pronto.
4. Abra **Google Auth Platform → Overview → Get started**. Dê um nome ao aplicativo, preencha os e-mails de suporte e contato, selecione **External** e mantenha o app em **Testing**.
5. Em **Audience → Test users → Add users**, inclua o Gmail que vai autorizar no n8n. O e-mail de suporte e a lista de usuários de teste são campos separados. Para este minilab, deixe o aplicativo Google em **Testing**. [Usuários de teste no Google Cloud](https://support.google.com/cloud/answer/15549945)
6. Em **Clients → Create client**, escolha **Web application**. Em **Authorized redirect URIs**, cole exatamente o endereço do n8n e clique em **Create**. Guarde o **Client ID** e o **Client Secret** antes de fechar a caixa de criação. [Configuração de OAuth Google no n8n](https://docs.n8n.io/integrations/builtin/credentials/google/oauth-single-service/)

### Autorizar e configurar os destinos

1. Na credencial **Gmail OAuth2 API**, cole o Client ID e o Client Secret do mesmo cliente. Clique em **Sign in with Google**, selecione o Gmail da lista de teste e autorize. Quando aparecer **Account connected**, confira se a credencial está em **Novo e-mail na Ouvidoria**, **Aplicar rótulo**, **Criar rascunho de resposta** e **Avisar plantão**.
2. No nó verde **Registrar na planilha**, crie e selecione **Google Sheets OAuth2 API**. Reuse os dados do cliente OAuth e faça a autorização do Sheets separadamente. Se já houver duas credenciais parecidas no n8n, confira pelo lápis a que está selecionada no bloco.
3. Crie uma planilha com a aba `Triagem`, cole a linha abaixo em **A1** e preencha **Document** e **Sheet** no nó **Registrar na planilha**.

   ```text
   protocolo	mensagem_id	remetente	assunto	tipo	prioridade	unidade	resumo	dado_sensivel	resposta_padrao	recebido_em	sigilo	necessita_revisao
   ```

4. Crie no Gmail `aula14-teste`, `aula14-normal`, `aula14-urgente`, `aula14-informativo` e `aula14-revisar`. Para achar os IDs reais dos quatro rótulos de saída, execute um Gmail **Label → Get Many** com a mesma credencial. Substitua os códigos provisórios no campo `rotulo_gmail` de **Resposta normal**, **Resposta urgente**, **Resposta informativa** e **Revisão manual**. A expressão de **Aplicar rótulo** já lê o código correto de cada fila. [Operações de rótulo do n8n](https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.gmail/label-operations/)
5. Em **Avisar plantão → Send To**, informe um endereço de teste que você controla. Em **Settings → Error workflow**, selecione o fluxo de registro de falhas.
6. No gatilho, confirme que o filtro exige o rótulo `aula14-teste`, a palavra `AULA14` no assunto e mensagens não lidas na caixa de entrada. A busca exclui as mensagens que já receberam um rótulo de saída. Publique o workflow no n8n depois de conferir o filtro e o endereço do plantão.

### Testar a integração

Aguarde a primeira verificação do gatilho após a publicação. Envie um e-mail fictício de cada tipo abaixo. No Gmail conectado, aplique `aula14-teste` e deixe a mensagem na caixa de entrada como **não lida**. O gatilho verifica a caixa a cada minuto. [Gatilho do Gmail](https://docs.n8n.io/integrations/builtin/trigger-nodes/n8n-nodes-base.gmailtrigger/)

| Assunto | Corpo fictício | Resultado esperado |
| --- | --- | --- |
| AULA14 Cadastro de fornecedor | Solicito conferência dos documentos de cadastro. Não há prazo iminente. | NORMAL |
| AULA14 Prazo judicial hoje | Uma determinação judicial fictícia vence hoje às 17h. Preciso protocolá-la ainda hoje para evitar a perda do prazo. | URGENTE e aviso ao plantão de teste |
| AULA14 Elogio ao atendimento | Agradeço a orientação. Quero apenas registrar o elogio. | INFORMATIVO |

Abra a aba `Triagem`, confira linha, unidade e prioridade de cada mensagem e verifique no Gmail os rótulos, os rascunhos e o aviso. O workflow filtra o processamento de teste, mas as permissões OAuth são as concedidas na tela do Google. A publicação, a planilha e os rótulos foram verificados durante a configuração. A confirmação das três mensagens requer conferir os resultados na conta de teste.

### Resolver erros de autorização

| Mensagem | Onde conferir |
| --- | --- |
| `403 access_denied` | Em **Audience → Test users**, confira o Gmail exato escolhido na tela de consentimento e a conta selecionada no Console. |
| `redirect_uri_mismatch` | Em **Clients**, compare **Authorized redirect URIs** com **OAuth Redirect URL** no n8n, incluindo o host, a porta e o caminho. |
| `invalid_client` ou **Client authentication failed** | Abra a credencial selecionada no nó. Confirme que o Client ID e o segredo pertencem ao mesmo cliente. Se o navegador preencher o campo automaticamente, substitua pelo valor correto. Teste novamente pela janela da credencial selecionada. |
| **No trigger output** | Confira o Gmail conectado, a caixa de entrada, o assunto, o rótulo, a marca de não lida e se o teste foi feito depois da primeira verificação do gatilho. |
| A credencial parou de funcionar depois de alguns dias | Em modo **External + Testing**, volte à credencial do n8n e reconecte a conta Google quando o consentimento expirar. |

[Erros comuns de OAuth no n8n](https://docs.n8n.io/integrations/builtin/credentials/google/oauth-single-service/#troubleshooting)

## 6. Guardar chaves e credenciais

- Guarde o **Client ID** e o **Client Secret** juntos em um item privado de um gerenciador de senhas. Inclua o nome do projeto Google e o URL de redirecionamento. O mesmo cliente pode servir às duas credenciais do n8n, com uma autorização por serviço.
- O Google exibe o segredo completo quando ele é gerado. Se perder o valor, abra **Google Auth Platform → Clients → seu cliente → Client secrets → Add secret**. Atualize as credenciais que usam o segredo e só desative o anterior após validar a troca. [Gerenciamento de segredos OAuth no Google](https://support.google.com/cloud/answer/15549257)
- As credenciais salvas no n8n ficam cifradas. Para levar a instalação a outro computador, faça backup privado do volume `/home/node/.n8n` com o banco e a configuração de criptografia. Se a instalação usa uma chave externa, conserve a mesma chave no armazenamento privado.
- Para consultar a API local, use **Settings → n8n API** e guarde a chave em `~/chaves/.env` com permissão `600`. A API local, a OpenAI e o Google usam chaves distintas.

```dotenv
N8N_URL=http://localhost:5678
N8N_API_KEY=<chave-api-local>
```

Mantenha `.env`, arquivos `client_secret*.json`, tokens, chaves e backups fora do Git. Os JSONs de workflow no repositório são modelos importáveis. As referências a credenciais e destinos são selecionadas na instalação de destino.

## Governança e evidências

O [relatório da rodada local](relatorio.txt) guarda as execuções, o custo observado, a comparação dos critérios e a ficha de governança com responsáveis, retenção e tratamento de dados sensíveis. Use dados fictícios para a aula. Para um piloto institucional, confirme com o órgão o tratamento permitido, a retenção e a responsabilidade pela revisão antes de usar mensagens reais.
