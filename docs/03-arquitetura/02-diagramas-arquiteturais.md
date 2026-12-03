# 2. Diagramas arquiteturais

## Contexto

```mermaid
flowchart LR
 RH[RH] --> API[Esteira de acessos]
 G[Gestor] --> API
 API --> AG[Agente Gemini via ADK]
 API --> MCP[Diretório MCP]
 API --> E[E-mail]
 API --> GH[GitHub]
 API --> C[Chat]
 API --> N[Nuvem]
 API --> DB[(SQLite + auditoria)]
```

## Containers/processos

```mermaid
flowchart LR
 subgraph App[Processo único: API da solução :8000]
  HTTP[FastAPI]
  WF[Workflows determinísticos]
  AG[ADK App/Runner + agente]
  DOM[Domínio + política]
  PORTS[Portas]
  DB[(SQLite)]
  HTTP --> WF
  WF --> AG
  WF --> DOM
  WF --> PORTS
  WF --> DB
  AG --> DB
 end
 PORTS -->|MCP| D[Servidor diretório :8765/mcp]
 PORTS -->|HTTP| S[Simuladores :8100]
```

## Componentes

```mermaid
flowchart TD
 API[API] --> APP[Application services]
 APP --> INT[Interpretation port]
 APP --> ADMIT[Admission workflow]
 APP --> OFF[Offboarding workflow]
 APP --> POL[Policy engine]
 APP --> RES[Resilience coordinator]
 APP --> REPO[Repositories]
 APP --> AUD[Audit port]
 INT --> AG[Single interpretation agent]
 REPO --> SQL[SQLite adapter]
 RES --> MAIL[Email adapter]
 RES --> GHA[GitHub adapter]
 RES --> CHAT[Chat adapter]
 RES --> CLOUD[Cloud adapter]
 INT --> MCP[MCP directory adapter]
```

## Sequências principais

### Admissão completa

```mermaid
sequenceDiagram
 RH->>API: POST /pedidos texto completo
 API->>Agent: extrair pedido
 Agent-->>API: estrutura
 API->>MCP: validar time/cargo
 MCP-->>API: entidades canônicas
 API->>Policy: calcular plano
 par quatro ramos
  API->>Email: provisionar/reconciliar
  API->>GitHub: provisionar/reconciliar
  API->>Chat: chave estável
  API->>Cloud: consultar/criar
 end
 API-->>RH: concluído
```

### Dado faltante/inválido

```mermaid
sequenceDiagram
 RH->>API: pedido incompleto
 API->>Agent: extrair
 Agent-->>API: time ausente
 API->>DB: persistir pendência dado_faltante
 API-->>RH: aguardando_resposta
 RH->>API: resposta Jurídico
 API->>MCP: consultar_time
 MCP-->>API: encontrado=false
 API->>DB: substituir pendência, sem efeitos
 API-->>RH: aguardando_resposta
```

### Aprovação, recusa e reinício

```mermaid
sequenceDiagram
 RH->>API: admissão sensível
 API->>DB: persistir operação e pendência
 API->>Systems: provisionar não sensíveis
 API-->>RH: aguardando aprovação
 Note over API,DB: processo pode reiniciar
 Gestor->>API: aprovado/recusado
 API->>DB: consumir pendência atomicamente
 alt aprovado
  API->>Systems: provisionar sensíveis
 else recusado
  API->>DB: marcar ramo sensível recusado
 end
 API-->>Gestor: concluído
```

### Admissão sem acessos sensíveis

```mermaid
sequenceDiagram
 RH->>API: pedido completo
 API->>MCP: validar perfil
 MCP-->>API: perfil canônico
 API->>Policy: plano sem sensíveis
 par e-mail/GitHub/chat/nuvem
  API->>Sistema: provisionar e reconciliar
 end
 API->>DB: consolidar
 API-->>RH: concluido
```

### Admissão com dado faltante

```mermaid
sequenceDiagram
 RH->>API: texto sem time
 API->>Agent: extrair estrutura parcial
 Agent-->>API: time=null
 API->>DB: criar pendência dado_faltante
 API-->>RH: aguardando_resposta
 RH->>API: resposta complementar
 API->>Agent: interpretar somente campo faltante
 API->>MCP: validar valor
 API->>DB: atualizar estrutura ou nova pergunta
```

### Admissão com informação inválida

```mermaid
sequenceDiagram
 RH->>API: pedido com Jurídico
 API->>MCP: consultar_time(Jurídico)
 MCP-->>API: encontrado=false
 API->>DB: auditar sem efeitos
 API-->>RH: nova pendência
```

### Recusa de acessos sensíveis

```mermaid
sequenceDiagram
 API->>DB: pendência aprovada aguardando
 Gestor->>API: aprovado=false
 API->>DB: consumir resposta atomicamente
 API->>DB: marcar sensíveis recusados
 API->>DB: consolidar não sensíveis
 API-->>Gestor: concluido sem erro
```

### Retentativa após indisponibilidade

```mermaid
sequenceDiagram
 W->>Email: criar operação
 Email-->>W: 503 sem efeito
 W->>DB: registrar tentativa
 W->>Email: retry com mesma operation_id
 Email-->>W: 201 criado
 W->>DB: confirmar operação
```

### Reconciliação após gravação e erro

```mermaid
sequenceDiagram
 W->>Cloud: POST papel
 Cloud-->>W: 504
 W->>Cloud: GET por email/papel
 Cloud-->>W: atribuição id=atr-x
 W->>DB: associar id e marcar reconciliada
 Note over W,Cloud: nenhum POST cego
```

### Desligamento completo

```mermaid
sequenceDiagram
 RH->>API: desligamento
 API->>MCP: consultar_colaborador
 MCP-->>API: e-mail canônico
 API->>Systems: consultar recursos da política
 par quatro sistemas
  API->>Systems: revogar somente e-mail alvo
 end
 API->>Systems: confirmar estado vazio
 API-->>RH: concluido
```

### Resposta de pendência consumida

```mermaid
sequenceDiagram
 Gestor->>API: resposta pendencia P
 API->>DB: UPDATE P aguardando -> consumida
 API-->>Gestor: 200
 Gestor->>API: mesma resposta P
 API->>DB: nenhuma linha atualizada
 API-->>Gestor: 409
```

### Falha ambígua e desligamento

```mermaid
sequenceDiagram
 participant W as Workflow
 participant X as Adaptador
 W->>X: escrita com operation_id estável
 X-->>W: 504
 W->>X: GET estado
 alt efeito presente
  W->>DB: marcar operação reconciliada
 else ausente
  W->>X: repetir com mesma intenção
 end
 W->>DB: finalizar somente após confirmação
```

Os outros cenários (aprovação sem sensível, paralelismo, revogação e 409) são especializações desses fluxos e estão detalhados nos documentos 06, 07, 13, 14 e 15.

