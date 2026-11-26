-- Pergunta: como a receita se distribui mês a mês?
-- Fonte: main.fato_itens + main.dim_data

SELECT
  d.ano,
  d.mes,
  d.ano_mes,
  COUNT(DISTINCT f.order_id) AS pedidos,
  ROUND(SUM(f.price), 2) AS receita_produtos,
  ROUND(SUM(f.freight_value), 2) AS frete,
  ROUND(SUM(f.price + f.freight_value), 2) AS receita_total
FROM main.fato_itens f
JOIN main.dim_data d ON f.cod_data = d.cod_data
GROUP BY d.ano, d.mes, d.ano_mes
ORDER BY d.ano_mes;