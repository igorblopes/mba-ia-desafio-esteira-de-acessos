# Acesso na medida: a esteira de acessos da Nimbus

Este repositório implementa uma API em Python com Google ADK para interpretar solicitações de admissão e desligamento. O modelo extrai os fatos em português; validação, política, autorização, persistência e execução dos efeitos ficam sob controle do código.

## Arquitetura

A API FastAPI usa `HttpWorkflowService` e, por padrão, compõe `ADKWorkflowExecution` em `application/default_workflow.py`. A execução passa pelo `App` e pelo `Runner` do ADK, com sessão SQLite durável e `AuditPlugin`.

~~~mermaid
flowchart TD
  RH[RH] --> API[FastAPI]
  API --> HTTP[HttpWorkflowService]
  HTTP --> EXEC[ADKWorkflowExecution]
  EXEC --> APP[ADK App + Runner]
  APP --> G[Workflow principal]
  G --> I[Agente Gemini: interpretação estruturada]
  G --> V[Validação determinística + MCP]
  G --> A[Admissão]
  G --> D[Desligamento]
  A --> P[4 ramos paralelos + JoinNode]
  A --> H[RequestInput do gestor]
  D --> R[4 ramos de revogação + JoinNode]
  EXEC --> S[SqliteSessionService]
  HTTP --> DB[(SQLite de negócio e auditoria)]
~~~

O workflow de `workflows/main_graph.py` tem estes nós:

| Nó | Função |
|---|---|
| `receber_pedido` | Valida a entrada estruturada da execução. |
| `interpretar_pedido` | Usa o agente Gemini e o output schema para extrair tipo, pessoa, time, cargo e nível; o modelo não escolhe permissões. |
| `validar_pedido` | Confirma os dados e entidades pelo servidor MCP e impede efeitos quando há pendências ou valores inválidos. |
| `rotear_pedido` | Escolhe admissão, desligamento, esclarecimento ou falha conforme o resultado determinístico. |
| `executar_admissao` | Aplica a política, cria os acessos comuns, solicita decisão para os sensíveis e retoma a fase autorizada. |
| `executar_desligamento` | Descobre e revoga os acessos efetivos da pessoa nos quatro sistemas. |
| `solicitar_esclarecimento` | Pausa com `RequestInput`; a resposta atualiza apenas o campo solicitado e passa novamente pela validação MCP. |
| `registrar_falha` | Registra a falha técnica sem provisionar. |
| `consolidar_resultado` | Produz a saída do pedido. |

`agents/` contém o agente Gemini e seu schema. `infrastructure/mcp/` consulta o diretório exclusivamente pelo servidor MCP. `application/default_workflow.py` conecta os serviços existentes à API. `workflows/provisioning_graph.py` define quatro ramos de sistema e `JoinNode`; a fase sensível usa uma identidade de subworkflow própria para não reutilizar o resultado anterior do ADK. `workflows/offboarding_nodes.py` também junta quatro ramos. `infrastructure/persistence/` guarda pedidos, sessões, pendências, decisões, operações e auditoria no SQLite.

## Garantias

As decisões abaixo são implementadas em código e não dependem do conteúdo que o Gemini produzir além dos dados extraídos e confirmados.

1. **A política determina os acessos.** `application/policy.py` carrega e valida `dados/politica.json`; `domain/policy_engine.py`, em `PolicyEngine.calcular`, combina `todos`, `por_time` e `por_nivel`, deduplica e marca sensíveis. `application/default_workflow.py`, em `executar_admissao`, passa esse plano aos nós de sistema. O agente não retorna nem altera a lista de recursos.
2. **Nenhum acesso sensível sem o gestor.** `application/approval/service.py` confirma o gestor pelo MCP e cria a pendência com recursos sensíveis do plano. `application/default_workflow.py`, em `executar_admissao` e `retomar_admissao`, provisiona os não sensíveis antes da espera e só executa a fase sensível após decisão aprovada, persistida por `PendenciaSqliteRepository`. A recusa conclui mantendo apenas os acessos comuns. O `RequestInput` e a sessão SQLite permitem reinício da API durante a espera.
3. **Uma operação não duplica acesso.** `application/resilience/executor.py` persiste chave idempotente, tentativas e resultado. `application/resilience/strategies.py` trata as semânticas distintas; chat reutiliza a chave e nuvem reconcilia o estado antes de repetir escrita ambígua. A confirmação consulta o estado desejado, sem criar e limpar duplicados depois.
4. **Os quatro sistemas trabalham em paralelo.** `workflows/provisioning_graph.py` liga os quatro `FunctionNode` a um `JoinNode`; `workflows/provisioning_nodes.py` associa cada ramo ao seu sistema. A admissão só conclui após a junção e confirmação dos recursos. O workflow de desligamento também usa quatro ramos e uma junção.
5. **O desligamento remove apenas os acessos da pessoa.** `application/offboarding/service.py` consulta os acessos efetivos, identifica a pessoa pelo e-mail e revoga cada recurso; para atribuições da nuvem usa o identificador físico. Em seguida consulta novamente e só conclui sem residuais. `workflows/offboarding_nodes.py` espera os quatro resultados antes de concluir.

`infrastructure/adk/audit_plugin.py`, `application/audit.py` e `infrastructure/persistence/repositories.py` mantêm uma trilha por pedido com interpretação estruturada, perguntas, respostas, decisão do gestor e resultados das operações. A trilha é consultável por `GET /pedidos/{pedido_id}/trilha` e persiste ao reiniciar a API.

## Como rodar

**Pré-requisitos:** Python 3.12 ou superior, `uv`, uma chave do Google AI Studio e portas 8000, 8100 e 8765 disponíveis.

Na raiz do repositório, crie `.env` a partir do modelo e informe sua própria chave. `.env` é ignorado pelo Git; `.env.example` contém os nomes das variáveis sem credenciais.

~~~powershell
Copy-Item .env.example .env
# Edite .env e preencha GOOGLE_API_KEY
uv sync
~~~

Variáveis reconhecidas: `GOOGLE_API_KEY`, `GOOGLE_GENAI_USE_VERTEXAI`, `GEMINI_MODEL`, `GEMINI_TEMPERATURE`, `GEMINI_MAX_OUTPUT_TOKENS`, `GEMINI_TIMEOUT_SECONDS`, `NIMBUS_DIRETORIO_MCP_URL`, `NIMBUS_DIRETORIO_MCP_TIMEOUT_SECONDS`, `NIMBUS_DIRETORIO_MCP_SSE_READ_TIMEOUT_SECONDS`, `NIMBUS_SISTEMAS_BASE_URL`, `NIMBUS_DATABASE_PATH`, `NIMBUS_HTTP_CONNECT_TIMEOUT`, `NIMBUS_HTTP_READ_TIMEOUT`, `NIMBUS_HTTP_WRITE_TIMEOUT` e `NIMBUS_HTTP_POOL_TIMEOUT`. A versão do Google ADK está fixada exatamente em `2.2.0` no `pyproject.toml` e no `uv.lock`.

Abra três terminais na raiz e mantenha cada processo ativo:

~~~text
uv run nimbus-sistemas
uv run nimbus-diretorio
uv run uvicorn esteira_acessos.api.main:app --app-dir src --host 0.0.0.0 --port 8000
~~~

A API fica em `http://localhost:8000`. O diretório MCP usa `http://localhost:8765/mcp`; os quatro sistemas simulados usam `http://localhost:8100`. A API carrega `.env` da raiz e persiste os dados em `var/esteira.sqlite3` por padrão. Mantenha o mesmo banco ao reiniciar a API durante uma aprovação.

Rotas do contrato:

| Método e rota | Sucesso | Erros previstos |
|---|---:|---|
| `POST /pedidos` | 201 | 503 |
| `GET /pedidos/{pedido_id}` | 200 | 404 |
| `POST /pedidos/{pedido_id}/respostas` | 200 | 404, 409 |
| `GET /pedidos/{pedido_id}/trilha` | 200 | 404 |

Exemplos de corpos JSON:

~~~json
{"texto":"Admissão da Carla Mendes, engenheira de software plena no time de Risco."}
{"pendencia_id":"pend_x","resposta":{"texto":"É do time de Dados"}}
{"pendencia_id":"pend_y","resposta":{"aprovado":true}}
~~~

As respostas de pedido contêm `pedido_id`, `situacao`, `pendencia`, `pedido` e `acessos`. Uma resposta repetida ou incompatível com a pendência retorna 409. Para conferir uma admissão, use `uv run nimbus-verificar` com a pessoa, time, cargo e nível do cenário.
