# Registro de defeitos

| ID | Defeito | Severidade | Correção |
|---|---|---|---|
| V26-001 | O experimento reutiliza um SQLite fixo; em execução contaminada o executor devolveu resultados antigos e não realizou novas revogações | alta para evidência | execução válida repetida com banco novo; harness permanece candidato a melhoria |
| V26-002 | API padrão não compõe executor de admissão | bloqueador de regressão de admissão | já registrado nos Passos 23–25; não corrigido nesta etapa |

V26-001 não foi tratado como falha do workflow de produção, mas como risco de reprodutibilidade do experimento.
