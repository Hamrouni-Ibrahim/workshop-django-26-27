# AI-assisted review log

## Mass-assignment review

### 1. Vehicle creation and update

The vehicle form uses an explicit field list in `VehiculesApp/forms.py`. It
does not expose `entreprise`, `created_at`, or `updated_at` to the client.
The current company is selected through the URL and assigned server-side in
`VehiculeCreateView.form_valid()`. This prevents a submitted form from
moving a vehicle to an arbitrary company.

The form also excludes generated timestamps and validates the remaining
fields through the model's `full_clean()` call in `Vehicule.save()`.

### 2. Offer creation and update

The offer form exposes only `expedition`, `vehicule`, `prix`, and
`delai_jours`. It does not expose `transporteur`, `statut`, or generated
date fields. `OffreCreateView` gets the transport company from the
`entreprise_id` URL parameter and assigns it in `form_valid()`. The model
default keeps every newly created offer at `proposee`; a client cannot submit
`statut=acceptee` to bypass the charger's workflow.

`get_form()` restricts the choices to published expeditions and available
vehicles belonging to the selected transport company. Model validation still
runs during save, and `ValidationError` is returned to the form as a normal
form error instead of an HTTP 500 response.

## Lessons learned

Using `fields = '__all__'` would expose relationship, workflow, and
auto-generated fields to a public form. Explicit field lists combined with
server-side assignment are required whenever a value comes from the
request context rather than from the user.
