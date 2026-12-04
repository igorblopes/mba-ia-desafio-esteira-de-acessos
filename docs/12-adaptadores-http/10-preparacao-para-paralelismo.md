# Preparação para paralelismo

Os adaptadores são `async` e compartilham um cliente sem lock global. A execução paralela dos quatro ramos e a junção de resultados serão implementadas no Passo 15.
