-- inadimplencia por segmento - valor em aberto e taxa de inadimplencia
SELECT
    c.segment,
    COUNT(*) AS overdue_count,
    ROUND(SUM(i.amount), 2) AS overdue_amount,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1
    ) AS pct_of_total_overdue
FROM invoices i
JOIN clients c ON c.id = i.client_id
WHERE i.status = 'overdue'
GROUP BY c.segment
ORDER BY overdue_amount DESC;