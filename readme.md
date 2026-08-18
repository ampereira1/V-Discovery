# V-Discovery

## Correr uma pesquisa uma única vez

Sem --watch:

python main.py

O programa pede a pesquisa:

Pesquisa (ENTER para sair): bmw z3 1996, ate 200000km, menos de 15000€

Faz uma pesquisa, apresenta os resultados e volta ao prompt.

## Correr continuamente modo watch

Para pesquisar, por exemplo, de hora a hora e enviar apenas anúncios novos por email:

python main.py --watch --query "bmw z3 1996, ate 200000km, menos de 15000€" --interval 3600 --email

Aqui:

--watch → ativa o modo contínuo
--query "..." → define a pesquisa
--interval 3600 → pesquisa a cada 3600 segundos = 1 hora
--email → envia email quando aparecem anúncios novos

Como não especificaste --duration, fica a correr indefinidamente.

Para parar:

Ctrl + C
Para testar, por exemplo, a cada 30 segundos
python main.py --watch --query "bmw z3 1996, ate 200000km, menos de 15000€" --interval 30 --email
Se quiseres limitar a duração

Por exemplo, pesquisar de 30 em 30 segundos durante 5 minutos:

python main.py --watch --query "bmw z3 1996, ate 200000km, menos de 15000€" --interval 30 --duration 300 --email

Resumo:

Objetivo Comando
Pesquisa manual python main.py
Watch de hora a hora + email python main.py --watch --query "..." --interval 3600 --email
Watch de 30 em 30 s + email python main.py --watch --query "..." --interval 30 --email
Watch temporário acrescentar --duration 300
Parar watch Ctrl+C

Para o uso normal em produção, o comando que deves guardar é:

python main.py --watch --query "A TUA PESQUISA" --interval 3600 --email

Esse é o modo persistente que configurámos.
