-- receira mensal - volume, valor bruto, valor pago, inadimplência
-- granularidade: mês/ano de emissão das notas
SELECT
    strftime('%Y-%m', issued_at) AS month,
    COUNT(*) AS total_invoices,
    ROUND(SUM(amount), 2) AS gross_revenue,
    ROUND(SUM(CASE WHEN status = 'paid' THEN amount ELSE 0 END), 2) AS paid_revenue,
    ROUND(SUM(CASE WHEN status = 'overdue' THEN amount ELSE 0 END), 2) AS overdue_amount,
    ROUND(SUM(CASE WHEN status = 'pending' THEN amount ELSE 0 END), 2) AS pending_amount
FROM invoices
GROUP BY 1
ORDER BY 1;