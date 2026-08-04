-- Logs Insights : erreurs Meltano/dbt
fields @timestamp, @message
| filter @message like /ERROR|FAIL|Exception/
| sort @timestamp desc
| limit 50

-- Logs Insights : durée d'exécution ELT
fields @timestamp, @message
| filter @message like /ELT terminé|dbt build/
| sort @timestamp desc
