# Catálogo de falhas

O simulador suporta `nenhum`, `indisponivel`, `grava_e_falha` e `lento`, consumidos por chamada de escrita. Leituras não consomem a mesma configuração. `indisponivel` não aplica efeito; `grava_e_falha` aplica e responde 504; `lento` adiciona latência e aplica a escrita.

O registro administrativo foi usado somente para preparação e observação.
