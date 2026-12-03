# 1. Visão arquitetural

## Estilo selecionado

Monólito modular + portas e adaptadores + workflow durável. A aplicação terá um processo web, mas módulos internos com dependências direcionadas: API → aplicação/workflows → domínio/portas; infraestrutura implementa portas; agentes só interpretam.

## Alternativas

| Abordagem | Vantagens | Custos/decisão |
|---|---|---|
| Camadas simples | fácil de iniciar | pode misturar política, HTTP e estado; insuficiente sem disciplina |
| Hexagonal/Clean | isola simuladores e testes, explicita autoridade | mais interfaces; selecionada em escala pequena |
| Microsserviços | isolamento operacional | complexidade, deploy e persistência desnecessários; rejeitada |
| Monólito modular | simples para o avaliador, uma sessão e uma API | exige fronteiras internas; selecionado |
| Workflow-first | representa pausas, retries e fan-out | depende de validação ADK; adotado como modelo de aplicação |

## Componentes

| Componente | Responsabilidade |
|---|---|
| API | contrato oficial, autenticação fora de escopo, despacho e respostas |
| Agente | extrair pedido e interpretar respostas de dados |
| Workflow | coordenar estados, validações, aprovação, execução e junção |
| Domínio | invariantes, ids, pendências, planos e resultados |
| Política | ler `politica.json` por caminho configurado e calcular conjunto exato |
| MCP gateway | cliente do diretório; nenhum acesso direto ao JSON do diretório |
| Adaptadores | HTTP assíncrono para e-mail, GitHub, chat e nuvem |
| Resiliência | retry limitado, consulta, reconciliação e confirmação |
| Persistência | pedidos, operações, pendências, sessões e eventos |
| Auditoria | eventos append-only e resultado de chamadas |
| Configuração | URL, chave Gemini, banco e timeouts via ambiente |

Não há dependência permitida do domínio para FastAPI, ADK ou `nimbus/`. Adaptadores não decidem política. O agente não recebe portas de escrita.

