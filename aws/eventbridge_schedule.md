# Planification EventBridge

Règle recommandée : `rate(15 minutes)` pour lancer la tâche ECS `greencoop-meltano-weather`.

Pourquoi 15 minutes :
- compatible avec les sources à 10, 15 et 30 minutes ;
- latence raisonnable pour Forecast 2.0 ;
- coût maîtrisé ;
- fenêtre de retard facilement mesurable dans CloudWatch.

Commande indicative :

```bash
aws scheduler create-schedule \
  --name greencoop-weather-elt-15min \
  --schedule-expression 'rate(15 minutes)' \
  --flexible-time-window Mode=OFF \
  --target Arn=arn:aws:ecs:eu-west-3:<account-id>:cluster/greencoop-data,RoleArn=arn:aws:iam::<account-id>:role/EventBridgeEcsRunTaskRole,EcsParameters='{...}'
```
