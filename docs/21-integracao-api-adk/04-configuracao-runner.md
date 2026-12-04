# Configuração do Runner

O Runner é reconstruído por execução com a mesma `App` e o serviço de sessões
persistente. Essa escolha evita depender de estado mutável de uma instância
compartilhada e permite reconstrução após reinício do processo.
