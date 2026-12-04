# ADR-016 — Fluxo de aprovação humana para acessos sensíveis

Status: Aceita para o Passo 16

## Decisão

A aprovação é determinada exclusivamente pelo conjunto `sensiveis` do plano
gerado pela política. O serviço cria uma única pendência `aprovacao` por pedido
e conjunto de identidades, resolve o gestor pelo gateway MCP e persiste a
decisão na mesma transação que consome a resposta.

O nó ADK `solicitar_aprovacao` emite `RequestInput` com schema estrito
`{"aprovado": BOOLEAN}`. A API HTTP e a retomada definitiva após reinício ficam
para as etapas previstas no brief.

## Consequências

- recursos não sensíveis continuam podendo ser executados pelo grafo do Passo 15;
- nenhuma decisão textual ou resposta repetida libera acesso;
- uma recusa é uma decisão de negócio e não uma falha técnica;
- a decisão durável é pré-requisito para o serviço de provisionamento quando um
  repositório de decisões é fornecido;
- a integração completa entre pausa, resposta e retomada permanece pendente.
