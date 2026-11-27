# Rotina Automação BI — Kelvyn (Cotação)

Escopo: só os 14 vendedores sob o gestor KELVYN RUAN GUMS.
Mês = calendário HSB (calendario_hsb.csv). Semana = segunda a sábado dentro do período HSB.

## Vendedores (base: BI Gestão de Equipe, 27/11/2026)
762127 Daniel da Silva Cerqueira · 762104 Karla Tayana Bezerra Alves · 759669 Alexandre Marques de Morais Junior ·
754135 Marielly Kelly Almeida da Silva · 754104 Leonardo Henrique de Souza Ewald · 754069 Janine Ester Lehmkuhl ·
754012 Andre Luiz Sousa Gama · 751804 Kamily Vitoria Sima Valin · 751796 Igor Paula da Silva ·
749527 Raika Machado Bertoli · 741459 Andriele de Souza Pereira Gazaniga · 736913 Bruna Tais Tavares ·
709824 Andressa Maeli Bazzanella · 701270 Daniela Santiago Zutter Dellagiustina
Ignorar quem não estiver nessa lista (ex.: Bianca Manchi, Gabriele Ariadne, Laysa, Natália da Costa dos Santos, Rafael Lima Silva, Regiane de Oliveira, Sara Luiz, Daisy Rê).

## Fontes
| BI / página | Filtros | O que ler | Frequência |
|---|---|---|---|
| Premiômetro → Índice → Varejo | Período = mês HSB atual | Tabela completa (prêmio, faturado (I)(T), devolução, s/ dev., faixas) | Diário |
| Gestão de Equipe → Gestão (visão fechada) | Período atual; Empresa Dental Cremer; Setor Todos; Função Cotação-Whats + Receptivo; Operador Todos | FaturadoP, FaturadoP DU, MB, Conversão Call, TM, Desconto, % Desconto | Diário (retrato MTD) |
| Gestão de Equipe → Chamadas | Gestor Kelvyn | A mapear no 1º teste | Diário |
| Gestão de Equipe → Produtividade | Gestor Kelvyn | A mapear no 1º teste | Diário |
| Gestão de Equipe → Análise Performance | Empresa DC; Setor Varejo; Função Cotação-Whats; HT 6h | Indicadores por vendedor → Ficha Vendedor | Semanal |
| Gestão de Equipe → ABS-Pausas | Empresa DC; Setor Varejo; Gestor Kelvyn | Pausas excedidas por vendedor (Descanso 10 min, Ginástica laboral 15 min, Intervalo 20 min) | Semanal |
| Gestão de Equipe → Performance Período | Gestor Kelvyn | Histórico mensal | Mensal (fechamento HSB) |
| Visão Dia a Dia / ABS Entradas e Saídas | — | Não usar por enquanto | — |

## Agenda
- Seg–sex 9h30: relatório D-1 (segunda cobre sexta + sábado). Comparar com o retrato do dia anterior; se igual ou "Dados atualizados em" sem mudança → BI parado: avisar e não lançar.
- Terça: lançar a semana anterior fechada (seg–sáb) na aba Performance do mês HSB + relatório semanal de pausas excedidas.
- Virada de mês HSB: duplicar a aba Performance, renomear para o mês novo, começar pela S1. Lançar Performance Período (histórico anual).
- Fim do mês: e-mail de ajustes de metas (responsável por metas) — aplicar quando recebido.

## BI Omnichat_v2 — página 👥 Equipe
Link: https://app.powerbi.com/groups/me/reports/fde6f477-672f-4486-9e6d-61b0af992e72/6bf241cb1d5e54e31450
Filtros (painel "Filtros em todas as páginas", à direita): empresa = Dental Cremer · nm_gestor = KELVYN RUAN GUMS (Carol opcional) · ds_setor = VAREJO.
ATENÇÃO: o filtro dt vem por padrão "últimos 12 meses" (ex.: 28/11/2025–27/11/2026). SEMPRE ajustar dt para o período certo
(D-1, semana seg–sáb ou mês HSB) e conferir antes de ler.
Ler a linha COTACAO - WHATS e os vendedores; ignorar ASSISTENTE SUPERVISAO.
Colunas: Atendimentos por Agente · Média Diária por Agente · TMA · Tempo 1ª Resposta · TM de Resposta ao Cliente ·
Tempo Médio em Espera · Interações por Atendimento · % Concluídos · Taxa de Reabertura.
Definições: 1ª resposta = do fim do bot até a 1ª resposta do vendedor. TM de resposta = cada mensagem do cliente abre uma
janela que fecha quando o vendedor responde; média de todas as janelas.

## Supervisores (filtrar por supervisor/gestor, não por canal)
- Cotação: Kelvyn Ruan Gums (meus 14) e Caroline Silva Alves (Carol)
- Receptivo: Diogo Ventura Barbosa Nascimento e Luciana dos Santos Castanha de Morais

## BI sob demanda — Gestão - Marcas (análise de marca e produto)
Link: https://app.powerbi.com/groups/me/reports/59b435bb-089c-4f4a-8334-8f37a2cbe43c/c8824502382150ba4185
Filtros: Empresa Dental Cremer · Setor Varejo · Hora Trabalhada Todos · Função Todos · Gestor = supervisor pedido.
Depois: Período (mês HSB ou intervalo de dias/semana), Marca (uma ou várias), Cód. Produto (se pedido).
Páginas:
- Análise de Marca/Produto: gráfico faturado por vendedor e % x total.
- Visão Detalhada: mesma coisa em tabela — PREFERIR para ler sem baixar.
- Top 20: top 20 marcas por vendedor; ao selecionar uma marca, top 20 produtos dela.
Uso típico: ação vigente (ex.: Dentsply + Zemac + VDW) → ranking dos vendedores nessas marcas no período.
Não entra na rotina diária; usar quando o Kelvyn pedir.

## Filtro de função
Gestão: pode ler Cotação-Whats + Receptivo juntos, desde que separe por função. Sempre saber o caminho do Receptivo caso seja pedido.

## Chamadas — ponto de atenção
Hoje (até jan/2027) o time é Cotação e não deve atender fila receptiva. Destacar no relatório quem tem chamadas recebidas/atendidas
(ex.: 26/11: André 38 chamadas, 23 atendidas; Daniel 58, 31 atendidas) e chamadas saindo > 30 s. Pode indicar fila sem autorização.

## Planilha
- Gravar só valores (sem regravar o arquivo inteiro) para preservar cores, fórmulas e validações. Testar numa cópia antes da 1ª terça.
- ABAS PERFORMANCE: preencher TODA TERÇA com a semana anterior (Fat. da semana, % Desc., Valor Desc., MB, TM, Conversão etc.). Layout intocável. Kelvyn copia (Ctrl+C) e cola na planilha externa do gerente.
  Mesmas células, mesmas regras, mesmo formato. Só preencher os valores nas células já existentes. Mês novo = duplicar aba idêntica.
- Pausas excedidas, Chamadas, Produtividade, Análise Performance: NÃO vão na Performance. Vão em aba separada (acompanhamento individual)
  e alimentam a Ficha Vendedor.
