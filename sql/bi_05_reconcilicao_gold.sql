-- Pergunta: o Gold no SQLite preserva as somas validadas do case? (diferença deve ser 0)
-- Fonte: main.fato_itens + main.fato_pagamentos
-- Referência: somas validadas na reconciliação Silver × Gold (sql/10_reconciliacao_gold_silver.sql).

WITH total_gold AS (
  SELECT
    (SELECT SUM(price) FROM main.fato_itens) AS price_total,
    (SELECT SUM(freight_value) FROM main.fato_itens) AS freight_total,
    (SELECT SUM(payment_value) FROM main.fato_pagamentos) AS payment_total
),
referencias AS (
  SELECT
    13591643.70 AS price_ref,
    2251909.54 AS freight_ref,
    16008872.12 AS payment_ref
)
SELECT
  'fato_itens.price' AS metrica,
  ROUND(t.price_total, 2) AS gold,
  ROUND(r.price_ref, 2) AS referencia,
  ROUND(t.price_total - r.price_ref, 2) AS diferenca
FROM total_gold t CROSS JOIN referencias r
UNION ALL
SELECT
  'fato_itens.freight_value',
  ROUND(t.freight_total, 2),
  ROUND(r.freight_ref, 2),
  ROUND(t.freight_total - r.freight_ref, 2)
FROM total_gold t CROSS JOIN referencias r
UNION ALL
SELECT
  'fato_pagamentos.payment_value',
  ROUND(t.payment_total, 2),
  ROUND(r.payment_ref, 2),
  ROUND(t.payment_total - r.payment_ref, 2)
FROM total_gold t CROSS JOIN referencias r;
