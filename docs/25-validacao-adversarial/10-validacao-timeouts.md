# Timeouts

O cliente HTTP distingue timeout local, 504 e resposta inválida, todos classificados como ambíguos nos adaptadores de escrita. A nuvem não repete POST automaticamente após 504. Uma campanha de timeout local com a API oficial não foi executada; permanece risco residual de recuperação fora dos cenários cobertos.
