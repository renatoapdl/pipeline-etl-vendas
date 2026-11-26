-- Pergunta: como a receita se distribui por estado do vendedor?
-- Fonte: main.fato_itens + main.dim_vendedor

SELECT
  COUNT(DISTINCT v.seller_id) AS vendedores,
  v.estado,
  COUNT(DISTINCT f.order_id) AS pedidos,
  COUNT(*) AS itens,
  ROUND(SUM(f.price), 2) AS receita_produtos,
  ROUND(SUM(f.price + f.freight_value), 2) AS receita_total,
  ROUND(AVG(f.price), 2) AS preco_medio_item
FROM main.fato_itens f
JOIN main.dim_vendedor v ON f.cod_vendedor = v.cod_vendedor
GROUP BY v.estado
ORDER BY receita_total DESC;