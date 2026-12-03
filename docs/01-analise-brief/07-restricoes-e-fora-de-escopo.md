# 7. Restrições e fora de escopo

## Restrições catalogadas

| ID | Restrição |
|---|---|
| RT-001 | Python 3.12 ou superior. |
| RT-002 | Gerenciamento e execução do projeto por `uv`. |
| RT-003 | Google ADK série 2, versão exata fixada, 2.2.0 ou superior. |
| RT-004 | Uso de modelos Gemini. |
| RT-005 | Chave obtida do Google AI Studio e não versionada. |
| RT-006 | Diretório exclusivamente pelo servidor MCP. |
| RT-007 | API em `http://localhost:8000`. |
| RT-008 | `dados/`, `nimbus/` e `testes/` preservados integralmente. |
| RT-009 | Solução não importa componentes de `nimbus/`. |
| RT-010 | Solução não lê `dados/diretorio.json` diretamente. |
| RT-011 | `.env` fora do Git e `.env.example` versionado sem segredos. |
| RT-012 | Entrega em fork público, branch `main`. |
| RT-013 | Quatro sistemas são usados conforme simuladores e comandos oficiais. |
| RT-014 | API segue exatamente caminhos, payloads e códigos do contrato. |
| RT-015 | README final contém Arquitetura, Garantias e Como rodar com referências existentes. |
| RT-016 | Esta etapa não instala dependências, não altera arquivos originais e não implementa solução funcional. |

## Fora de escopo explícito

- interface visual;
- autenticação;
- notificação real;
- alteração de time/cargo/nível de pessoa ativa;
- readmissão ou admissão de ativo;
- reinício durante criação de acessos;
- dois pedidos simultâneos;
- tom e redação além dos pontos especificados;
- testes automatizados, evals e deploy como entregáveis.

Não se deve tratar aprovação humana como autenticação, nem converter recomendações de arquitetura em requisitos. O avaliador usa o contrato e os sistemas já fornecidos; suas rotas administrativas servem para preparação e verificação.

