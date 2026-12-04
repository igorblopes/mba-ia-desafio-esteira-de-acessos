# Arquitetura

`ResilientOperationExecutor` é a única camada que repete chamadas. Adaptadores fazem uma tentativa HTTP; estratégias fornecem tentativa e reconciliação específicas por sistema. O repositório persiste a operação antes da chamada e após cada decisão.
