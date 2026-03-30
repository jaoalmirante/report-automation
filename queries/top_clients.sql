-- top 10 clientes por receita paga
-- incluei segmento e ticket medio para analise de perfil
SELECT
    c.name AS client,
    c.segment,
    c.city,
    c.state,
    COUNT(i.id) AS invoice_count,
    ROUND(SUM(i.amount), 2) AS total_billed,
    ROUND(AVG(i.amount), 2) AS avg_ticket,
    MIN(I.issued_at) AS first_invoice,
    MAX(I.issued_at) AS last_invoice
FROM invoices i
JOIN clients c ON c.id = i.client_id
WHERE i.status = 'paid'
GROUP BY c.id
ORDER BY total_billed DESC
LIMIT 10;