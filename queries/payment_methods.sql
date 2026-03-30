-- distribui;áo de metodos de pagamento - apenas notas pagas
SELECT
    p.method,
    COUNT(*) AS payment_count,
    ROUND(SUM(p.amount), 2) AS total_amount,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1
    ) AS pct
FROM payments p
GROUP BY p.method
ORDER BY payment_count DESC;