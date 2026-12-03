# Passo 3 — Arquitetura da solução

## Decisão consolidada

Propõe-se um **monólito modular orientado a workflows**, executado como um único serviço Python em `localhost:8000`, com separação hexagonal entre API, orquestração, domínio, agentes, portas e adaptadores. A autoridade do estado de negócio será uma persistência SQLite durável; ADK será usado para interpretação estruturada, enquanto a máquina de estados e os efeitos externos permanecerão determinísticos.

O desenho atende ao princípio: **o modelo interpreta, a política decide e o código garante execução única**.

## Documentos

1. [Visão arquitetural](01-visao-arquitetural.md)
2. [Diagramas](02-diagramas-arquiteturais.md)
3. [Agentes](03-arquitetura-de-agentes.md)
4. [Google ADK](04-estrategia-google-adk.md)
5. [Grafo principal](05-grafo-principal.md)
6. [Workflow de admissão](06-workflow-admissao.md)
7. [Workflow de desligamento](07-workflow-desligamento.md)
8. [Domínio](08-modelagem-do-dominio.md)
9. [Estados](09-maquina-de-estados.md)
10. [Persistência](10-estrategia-de-persistencia.md)
11. [Políticas](11-motor-de-politicas.md)
12. [Integrações](12-integracoes-externas.md)
13. [Resiliência](13-resiliencia-e-idempotencia.md)
14. [Paralelismo](14-paralelismo.md)
15. [Aprovação humana](15-aprovacao-humana.md)
16. [API](16-arquitetura-da-api.md)
17. [Auditoria](17-auditoria-e-observabilidade.md)
18. [Segurança](18-seguranca-e-configuracao.md)
19. [Estrutura](19-estrutura-do-projeto.md)
20. [Stack](20-stack-tecnologico.md)
21. [Garantias e rastreabilidade](21-garantias-e-rastreabilidade.md)
22. [Prova de conceito](22-plano-de-prova-de-conceito.md)
23. [Riscos](23-riscos-arquiteturais.md)
24. [Implementação incremental](24-plano-de-implementacao.md)

ADRs: [diretório de decisões](adrs/).

## Status das decisões

São propostas arquiteturais para orientar a implementação. A seleção exata do modelo Gemini e a confirmação dos comportamentos ADK de `RequestInput`, fan-out, join e retomada ficam pendentes do Passo 5. Nenhuma garantia é considerada implementada por esta documentação.

## Cobertura

Os 20 RF, 16 RNF, 16 RT, 18 RN, cinco garantias e 12 cenários dos passos anteriores estão relacionados em [21-garantias-e-rastreabilidade.md](21-garantias-e-rastreabilidade.md). O Passo 3 não altera o código-base nem instala dependências.

## Auditoria arquitetural preliminar

1. O modelo não concede acessos: não possui ferramentas de escrita e não calcula política.
2. Escritas só são alcançáveis após schema e diretório válidos.
3. Sensíveis dependem de pendência persistida e decisão aprovada.
4. O ramo não sensível é concluído antes da pendência pública.
5. A API só retorna aprovação pendente depois do fan-out não sensível.
6. Operações concluídas são persistidas e não repetidas na retomada.
7. Pendência é consumida atomicamente por pedido/id.
8. Nuvem reconcilia 504 por consulta antes de qualquer POST.
9. Timeout vira estado ambíguo, nunca autorização automática para repetir.
10. Fan-out/join e fallback `asyncio.gather` evitam sequência involuntária.
11. Só há conclusão após todos os ramos aplicáveis.
12. Desligamento usa universo amplo, incluindo sensíveis, e verifica vazio.
13. Cada remoção é filtrada pelo e-mail canônico do colaborador.
14. Pedido, pendência e trilha ficam no SQLite, não na memória do ADK.
15. A estrutura extraída é evento persistido antes do plano.
16. Nenhuma dependência da solução importa `nimbus`.
17. ADK, Gemini, MCP e porta 8000 permanecem nas restrições; versão ADK aguarda Passo 4.
18. O monólito e SQLite evitam infraestrutura desnecessária.
19. RequestInput, join e sessão ADK são hipóteses explicitamente marcadas.
20. A matriz do documento 21 associa requisitos, garantias e cenários.
21. Execução limpa exige apenas uv, serviços Nimbus e API, sem broker/banco externo.
22. Os documentos 01–24, ADRs e POC orientam a implementação seguinte.

Cada item ainda tem risco residual de implementação; a evidência arquitetural não equivale à comprovação funcional. A validação futura está no documento 22.

