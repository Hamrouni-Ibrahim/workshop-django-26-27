# AI usage log

## Entry 2026-10-06

- Tool used: GitHub Copilot
- Prompt: Review the TransConnect Django models against the workshop requirements, identify the remaining differences, and complete the model and database work.
- Summary of the output: The review identified missing automatic generation for `user_id` and `reference`, differences in field names and status values, and the missing workshop traceability file.
- Differences identified compared with the requirements: `Entreprise` used `gerant` instead of `utilisateur`; `Expedition` used `ville_arrive` and the shorter status values; `Offres` was plural and used `delai_jour`; identifiers were not generated automatically.
- Corrections and reasons: Added UUID-based defaults for `user_id` and `reference`, aligned the field names and choices with the workshop, renamed the offer model to `Offre`, and regenerated the migrations. The existing database was updated through Django migrations so the previous data and relationships were preserved where possible.

### Section IV - Bug Hunt: Offre

1. `prix` was declared as a `CharField`. It was changed to a `DecimalField` because a price is a numeric  value and should not be stored as text.
2. `delai_jours` was declared as an `IntegerField`. It must be changed into  `PositiveIntegerField` because a delivery delay cannot be negative.
3. `date_proposition` used `auto_now=True`. It was changed to `auto_now_add=True` so the date records when the offer was created and does not change every time the offer is updated.
4. `vehicule` used `null=True`. This was removed because the workshop requires every offer to be associated with a vehicle.
