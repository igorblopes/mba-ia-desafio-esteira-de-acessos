# Instruções e prompts

As instruções estão versionadas em agents/instructions.py com INSTRUCTION_VERSION=interpretacao-rh-v1.

O prompt delimita admissão/desligamento, extração de fatos, null para ausência, preservação de valores desconhecidos e proibição de política, acessos, aprovação, e-mail e efeitos. O texto do RH é tratado como entrada não confiável.

Não há cópia da política, do diretório ou listas organizacionais no prompt.
