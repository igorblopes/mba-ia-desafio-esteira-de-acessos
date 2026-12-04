# Acesso na medida: a esteira de acessos da Nimbus

Solução em Python para transformar pedidos do RH em workflows duráveis de admissão e desligamento.

> O modelo interpreta. A política decide. O código executa e protege as garantias.

## Visão geral

O RH envia texto livre. O agente extrai somente a intenção e os dados do pedido. A validação confirma entidades pelo diretório MCP. Na admissão, o motor determinístico aplica a política, identifica acessos sensíveis e provisiona e-mail, GitHub, chat e nuvem. Na espera por aprovação, o Google ADK suspende o workflow com RequestInput e persiste o contexto. No desligamento, o sistema descobre os acessos efetivos e revoga cada recurso, inclusive atribuições físicas da nuvem.

O modelo interpreta; não define permissões, não aprova acessos, não escolhe gestores e não executa efeitos externos.

## Arquitetura

~~~mermaid
flowchart LR
  RH[RH] --> API[FastAPI]
  API --> SVC[HttpWorkflowService]
  SVC --> ADK[ADKWorkflowExecution]
  ADK --> APP[App + Runner]
  APP --> GRAPH[Grafo principal]
  GRAPH --> AGENT[Agente Gemini]
  GRAPH --> MCP[Diretório MCP]
  GRAPH --> POLICY[PolicyEngine]
  GRAPH --> EXT[E-mail, GitHub, Chat, Nuvem]
  ADK --> SESS[SQLite SessionService]
  SVC --> DB[SQLite de negócio]
  ADK --> AUDIT[AuditService + AuditPlugin]
~~~

Componentes reais:

| Componente | Responsabilidade | Localização |
|---|---|---|
| API | Rotas e schemas | src/esteira_acessos/api |
| Agente | Interpretação estruturada | src/esteira_acessos/agents |
| Validação | MCP, entidades e pendências | src/esteira_acessos/application/validation |
| Política | União, deduplicação e sensibilidade | src/esteira_acessos/domain/policy_engine.py |
| Grafo | Entrada, interpretação, validação e roteamento | src/esteira_acessos/workflows/main_graph.py |
| Admissão | Ramos de provisionamento e junção | src/esteira_acessos/workflows/provisioning_graph.py |
| Aprovação | Pendência e RequestInput | src/esteira_acessos/application/approval |
| Desligamento | Descoberta e revogação | src/esteira_acessos/application/offboarding |
| Resiliência | Retry, backoff e reconciliação | src/esteira_acessos/application/resilience |
| Persistência | SQLite, sessões e auditoria | src/esteira_acessos/infrastructure/persistence |

### Grafo real do ADK

~~~mermaid
flowchart TD
  START --> RECEBER[receber_pedido]
  RECEBER --> INTERPRETAR[interpretar_pedido]
  INTERPRETAR --> VALIDAR[validar_pedido]
  VALIDAR --> ROTEAR[rotear_pedido]
  ROTEAR -->|admissao| ADM[executar_admissao]
  ROTEAR -->|desligamento| DESL[executar_desligamento]
  ROTEAR -->|pendência| CLAR[solicitar_esclarecimento + RequestInput]
  ROTEAR -->|falha| FAIL[registrar_falha]
  ADM --> CONS[consolidar_resultado]
  DESL --> CONS
  CLAR --> CONS
  FAIL --> CONS
~~~

O grafo está em workflows/main_graph.py. A admissão usa provisioning_graph.py, com quatro FunctionNode e JoinNode. O desligamento usa OffboardingService, que consulta todos os times/canais do catálogo, remove por identidade e confirma ausência.

### Agente e MCP

AgentSettings configura Gemini, output schema, temperatura e timeout. A saída é rejeitada quando vazia, inválida ou incompatível com o domínio. O diretório em http://localhost:8765/mcp expõe listar_times, consultar_time, listar_cargos e consultar_colaborador. A aplicação não lê diretamente dados/diretorio.json.

### Política e efeitos

PolicyLoader valida dados/politica.json. PolicyEngine calcula:

~~~text
todos ∪ por_time ∪ por_nivel
~~~

Deduplica recursos, gera o e-mail canônico e classifica sensíveis pela interseção com o bloco sensiveis. A aprovação autoriza somente recursos já presentes no plano.

Adaptadores respeitam semânticas específicas: 409 de e-mail, PUT idempotente do GitHub, Idempotency-Key no chat e reconciliação antes de repetir POST ambíguo da nuvem.

### Persistência e auditoria

SQLite persiste pedidos, sessões, pendências, decisões, planos, operações, tentativas, resultados e eventos. SqliteSessionService preserva contexto do ADK. AuditService grava eventos append-only; AuditPlugin observa o ciclo do Runner e sanitiza tokens.

## Garantias

### G1 — Quem decide acesso é a política

PolicyLoader e PolicyEngine: src/esteira_acessos/application/policy.py e src/esteira_acessos/domain/policy_engine.py. Validada nos perfis do Passo 23. Limite: a API padrão ainda não compõe o executor completo.

### G2 — Nada sensível sem o gestor

ApprovalService resolve o gestor via MCP, persiste PendenciaAprovacao e approval_nodes.py emite RequestInput. ProvisioningService exige decisão persistida. RequestInput cross-process foi validado no Passo 24; aprovação/replay pela API oficial continuam pendentes.

### G3 — Cada acesso acontece uma vez só

ResilientOperationExecutor persiste operação/tentativas, limita retries e aplica backoff. Chat reutiliza a chave lógica; nuvem reconcilia após 504. Passo 25 confirmou três 503 do chat com um registro e um POST ambíguo de nuvem com uma atribuição. A homologação HTTP de Renata permanece pendente.

### G4 — Os quatro sistemas em paralelo

provisioning_graph.py possui quatro ramos e JoinNode; offboarding usa gather para ramos independentes. Passo 25 confirmou sobreposição real dos quatro adaptadores. O grafo principal pela API ainda não foi homologado.

### G5 — Desligamento não deixa sobra

OffboardingService descobre e revoga todos os recursos efetivos, inclusive IDs físicos da nuvem, e verifica ausência. Passo 26: Marcos 9/9 e Priscila 8/8, ambos sem residuais e com verificadores em código 0; Priscila foi preservada durante Marcos.

As garantias não dependem do modelo: interpretação é a única responsabilidade probabilística; política, identidade, autorização, efeitos, retries, persistência, junção e conclusão são determinísticos.

## Como rodar

### Pré-requisitos e instalação

Python 3.12+, uv, chave local do Google AI Studio e portas 8000, 8100 e 8765 livres.

~~~text
uv sync
~~~

O projeto fixa google-adk==2.2.0 em pyproject.toml e uv.lock.

Copie .env.example para .env e preencha a credencial local. Não versione .env. Variáveis reconhecidas incluem GOOGLE_API_KEY, GOOGLE_GENAI_USE_VERTEXAI, GEMINI_MODEL, GEMINI_TEMPERATURE, GEMINI_MAX_OUTPUT_TOKENS, GEMINI_TIMEOUT_SECONDS, NIMBUS_SISTEMAS_BASE_URL, NIMBUS_DIRETORIO_MCP_URL, NIMBUS_DATABASE_PATH e os quatro timeouts HTTP.

### Serviços

~~~text
uv run nimbus-sistemas
uv run nimbus-diretorio
~~~

Para a API no PowerShell:

~~~text
$env:PYTHONPATH="src"
uv run uvicorn esteira_acessos.api.main:app --host 0.0.0.0 --port 8000
~~~

Em shells POSIX: PYTHONPATH=src uv run uvicorn esteira_acessos.api.main:app --host 0.0.0.0 --port 8000.

Verificação:

~~~text
uv run python --version
uv run python -c "from importlib.metadata import version; print(version('google-adk'))"
uv tree
~~~

Preserve o mesmo SQLite para reinício durante RequestInput e não execute reset entre suspensão e resposta. Encerre cada processo no terminal de origem.

Nota honesta: create_app aceita workflow_executor injetado, mas a instância padrão não compõe o executor completo. Assim, a API padrão inicia as rotas, porém comandos de escrita sem executor retornam 503. Esta limitação está registrada nos Passos 23–26 e não deve ser ocultada.

## Contrato da API

| Método | Rota | Sucesso | Erros |
|---|---|---|---|
| POST | /pedidos | 201 | 503 |
| POST | /pedidos/{pedido_id}/respostas | 200 | 404, 409, 503 |
| GET | /pedidos/{pedido_id} | 200 | 404 |
| GET | /pedidos/{pedido_id}/trilha | 200 | 404 |

Abrir: {"texto":"Desligamento do Marcos Vieira."}

Responder dados: {"pendencia_id":"pend_x","resposta":{"texto":"É do time de Dados"}}

Responder aprovação: {"pendencia_id":"pend_x","resposta":{"aprovado":true}}

O response model contém pedido_id, situacao, pendencia, pedido e acessos. Detalhes estão em docs/20-api e docs/contratos-api.md.

## Guia de avaliação

Use POST /admin/reset somente no início de cenário isolado e POST /admin/falhas somente para preparar falhas. Os endpoints administrativos não fazem parte da lógica operacional.

~~~text
uv run nimbus-verificar --pessoa carla.mendes@nimbus.dev --time risco --cargo engenheiro-de-software --nivel pleno
uv run nimbus-verificar --pessoa beatriz.nunes@nimbus.dev --time plataforma --cargo engenheiro-de-software --nivel senior --sem-sensiveis
uv run nimbus-verificar --pessoa marcos.vieira@nimbus.dev --desligado
~~~

Evidências: docs/23-validacao-funcional, docs/24-validacao-aprovacao-retomada, docs/25-validacao-adversarial e docs/26-validacao-desligamento-hardening. A homologação em clone limpo é o Passo 28.

## Decisões, limitações e estrutura

LLM limitado à interpretação; MCP como fronteira do diretório; SQLite como persistência proporcional ao escopo; estratégias específicas por sistema; auditoria append-only. Não há autenticação real, alta disponibilidade, concorrência irrestrita ou recuperação universal durante escritas externas.

~~~text
src/esteira_acessos/  solução
dados/                 política e diretório externos
nimbus/                simuladores e verificador externos
experimentos/          provas reproduzíveis
docs/                  decisões, validações e evidências
testes/                suíte existente
~~~

Documentação complementar: docs/README.md, docs/arquitetura.md, docs/garantias.md, docs/contratos-api.md, docs/guia-avaliacao.md, docs/operacao-e-persistencia.md, docs/decisoes-arquiteturais.md, docs/limitacoes-e-riscos.md, docs/evidencias-de-validacao.md, docs/matriz-de-rastreabilidade.md e docs/27-documentacao-final.

Esta é uma versão candidata à homologação, não uma homologação em clone limpo nem uma publicação definitiva.
