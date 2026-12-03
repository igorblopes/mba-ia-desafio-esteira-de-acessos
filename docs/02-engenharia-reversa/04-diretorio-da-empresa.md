# 4. Diretório da empresa

Fonte investigativa: `dados/diretorio.json`; na solução, a leitura deverá ocorrer apenas pelo MCP.

## Entidades

- Times: `pagamentos` (Helena Braga), `risco` (Otávio Lins), `plataforma` (Sofia Arantes), `dados` (Caio Ferraz). Cada gestor tem `id`, `nome` e e-mail.
- Cargos: `engenheiro-de-software`, `engenheiro-de-dados`, `analista-de-produto`.
- Níveis: `junior`, `pleno`, `senior`.
- Colaboradores ativos: Marcos Vieira (`c1`, pagamentos, engenheiro-de-software, senior) e Priscila Alencar (`c2`, dados, engenheiro-de-dados, pleno).

## Registros relevantes

Sofia Arantes é gestora do time `plataforma` (`g3`, `sofia.arantes@nimbus.dev`), não colaboradora ativa; por isso `consultar_colaborador("Sofia Arantes")` retorna `encontrado: false`, enquanto `consultar_time("Plataforma")` retorna a gestora. Marcos e Priscila são os únicos ativos e servem como estado inicial e proteção contra remoção de terceiros.

## Relacionamento com a política

O `time` e o `nivel` do colaborador selecionam camadas de acesso; o `cargo` é validação de diretório e informação estruturada, mas não altera a política atual. Para admissão, são necessários pessoa, time, cargo e nível; para desligamento, a pessoa deve ser encontrada. O gestor vem do registro do time e identifica a aprovação sensível.

## Normalização observada

`diretorio_mcp._normalizar` usa `strip`, `casefold`, NFKD e remove marcas combinantes. Assim, consultas por nome/id toleram maiúsculas e acentos, mas a saída preserva os dados canônicos do JSON.

