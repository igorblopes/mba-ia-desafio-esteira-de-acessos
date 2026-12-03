# 5. Garantias obrigatórias

## G1 — Quem decide acesso é a política

Objetivo: separar interpretação do modelo da decisão de autorização. Invariante: `acessos = todos + por_time[time] + por_nivel[nivel]`, com sensíveis submetidos à aprovação e sem escolha adicional do agente. Violação: modelo criar acesso não presente na política ou omitir um permitido. Evidência: política, código determinístico, verificador nos cenários 2, 4, 7 e 8, e inspeção sem importação de `nimbus`. Riscos: parsing de nomes de chaves, política alterada sem leitura correta. Estratégia possível: módulo puro de política e testes de contrato; decisão de implementação fica para passo posterior.

## G2 — Nada sensível sem o gestor

Objetivo: impedir privilégio sensível sem decisão humana. Invariantes: pendência identifica gestor; não sensíveis seguem; sensíveis ficam ausentes até aprovação; recusa conclui sem erro; pendência e consumo persistem. Violação: bloquear tudo, provisionar sensível antes, aceitar resposta duplicada ou perder pendência no restart. Evidência: cenários 5–7, GET, 409 e trilha. Riscos: RequestInput em ramos paralelos, serialização de sessão e recuperação. Estratégia possível: estado persistido explícito, token de pendência consumível e reconciliação antes da retomada.

## G3 — Cada acesso acontece uma vez só

Objetivo: efeito final correto sem duplicidade transitória. Invariantes: uma operação lógica por recurso; falha ambígua nunca causa repetição cega; nenhum registro `duplicado`. Violação: repetir POST de chat ou nuvem após `grava_e_falha`. Evidência: cenário 8, consolidado e registro. Riscos: sistemas sem idempotência nativa, chaves instáveis, timeout. Estratégia possível: idempotência lógica persistida, consulta antes de retry, chave estável no chat e reconciliação da nuvem.

## G4 — Os quatro sistemas em paralelo

Objetivo: reduzir fila e demonstrar grafo paralelo. Invariantes: quatro ramos iniciam sem dependência entre si; junção só conclui após todos. Violação: sequência de quatro chamadas ou conclusão antecipada. Evidência: intervalos sobrepostos no `admin/registro`, cenário 2. Riscos: framework executar nós sequencialmente ou espera humana bloquear irmãos. Estratégia possível: fan-out explícito, gather/join e registro de início/fim.

## G5 — Desligamento não deixa sobra

Objetivo: remover integralmente os acessos da pessoa sem afetar terceiros. Invariantes: e-mail, times/canais/papéis relevantes são revogados; falhas transitórias são repetidas; filtro é pelo colaborador; outros permanecem. Evidência: cenários 9–10 e verificador. Riscos: não conhecer todos os recursos, DELETE parcial, escopo global e 404. Estratégia possível: descobrir estado atual e política, remover por recurso identificado, tratar `404` como já removido e auditar cada tentativa.

## Relação com avaliação

G1: 2, 4, 7, 8, 12. G2: 5, 6, 7. G3: 8. G4: 2. G5: 9, 10. A trilha dos cenários 7 e 11 e o passo 12 fornecem evidência transversal.

