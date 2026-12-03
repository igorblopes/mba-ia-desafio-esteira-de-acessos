# 1. Entendimento do desafio

## Contexto e problema

A Nimbus executa manualmente admissões e desligamentos em quatro sistemas: e-mail, GitHub, chat e nuvem. O desafio é transformar um pedido de RH em português em uma esteira confiável de acessos, capaz de perguntar o que faltar, aplicar a política determinística, solicitar aprovação humana para acessos sensíveis, sobreviver a reinício durante a espera, tratar falhas ambíguas sem duplicidade e revogar tudo no desligamento.

Princípio do desafio: **o modelo interpreta, a política decide e o código garante execução única**.

## Objetivos

### Principal

Entregar em fork público uma API Python que processe admissões e desligamentos em texto livre, usando Google ADK, Gemini e diretório exclusivamente via MCP.

### Secundários

- estruturar a interpretação do pedido;
- preservar a separação entre decisão probabilística e política determinística;
- provisionar os quatro sistemas em paralelo;
- permitir aprovação/recusa do gestor pela API;
- persistir estado e trilha de auditoria;
- comprovar comportamento por estado, registro dos simuladores e verificador.

## Atores e responsabilidades

| Ator/componente | Responsabilidade | Não deve decidir |
|---|---|---|
| RH | Enviar texto, responder perguntas de dados e abrir/consultar pedidos | Acessos sensíveis do gestor |
| Gestor do time | Aprovar ou recusar acessos sensíveis | Acessos não sensíveis ou política |
| Modelo/agente | Interpretar texto e produzir pedido estruturado; consultar MCP quando aplicável | Lista de acessos |
| Workflow/código | Validar, calcular política, coordenar espera, paralelismo, retentativas e auditoria | Inventar dados |
| Diretório MCP | Consultar times, cargos, níveis, gestores e colaboradores | Alterar dados |
| Sistemas simulados | Aplicar e expor acessos de e-mail, GitHub, chat e nuvem | Resolver inconsistências de negócio |
| API | Expor contrato HTTP, sessões, respostas e trilha | Bypassar o estado persistido |

## Escopo

Inclui admissões, desligamentos, perguntas por dados faltantes/inválidos, aprovação humana sensível, integração MCP somente leitura, provisionamento/revogação nos quatro sistemas, persistência do pedido e auditoria consultável.

Exclui interface visual, autenticação, notificação real, mudança de perfil de pessoa ativa, readmissão, reinício durante criação, concorrência entre pedidos, testes/evals/deploy como entregáveis.

## Entregáveis obrigatórios

- API em `http://localhost:8000` com as quatro rotas oficiais.
- Agente que interpreta texto livre e consulta diretório pelo MCP.
- Workflow com política em código, paralelismo, aprovação e resiliência.
- Trilha por pedido.
- README final com Arquitetura, Garantias e Como rodar.
- Fork público na branch `main`, sem alterar `dados/`, `nimbus/` e `testes/`.

## Separação entre exigência e decisão

O uso de Python 3.12+, uv, ADK série 2, Gemini, MCP, porta 8000, persistência, auditoria e contrato HTTP é obrigatório. O modelo Gemini específico, a forma concreta de persistência, a topologia exata do grafo, a biblioteca web e a estratégia interna de reconciliação são decisões técnicas abertas, desde que preservem o contrato e as cinco garantias.

