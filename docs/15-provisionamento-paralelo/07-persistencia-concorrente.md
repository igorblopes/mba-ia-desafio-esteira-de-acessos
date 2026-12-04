# Persistência concorrente

Cada operação é persistida pelo executor resiliente antes da tentativa e após o resultado. A futura execução paralela dos ramos deve usar atualizações por operação; a consolidação não sobrescreve operações externas.
