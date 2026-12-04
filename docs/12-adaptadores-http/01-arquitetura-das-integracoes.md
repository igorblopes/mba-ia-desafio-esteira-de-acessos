# Arquitetura

`HttpClient` é infraestrutura compartilhada; `EmailHttpAdapter`, `GitHubHttpAdapter`, `ChatHttpAdapter` e `CloudHttpAdapter` implementam os ports definidos em `application/contracts.py`. Nenhum adaptador conhece Gemini, política ou workflow.
