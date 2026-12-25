# ThinkCNAP API

`scripts/assess.py` implements this contract. Read it when a call fails or the script needs a change.

- **Address:** `https://app.thinkcnap.org`. Set `THINKCNAP_URL` for a self-hosted instance.
- **Token:** in the app, Attack Simulation → Deployment → Settings. Valid for one year, can be regenerated. Goes into the `THINKCNAP_API_TOKEN` environment variable and nowhere else.
- **Header:** `Authorization: Bearer <token>`

| Call | Token | Purpose |
|---|---|---|
| `GET /api/controls` | no | the framework: domains, controls, measures |
| `GET /api/scoring/default` | no | default impact and effort per measure |
| `GET /api/integrations/get-user-maturity` | yes | the framework with the scores of the user, all four layers |
| `POST /api/integrations/update-measure` | yes | save the scores of one measure |

`GET /api/integrations/get-user-aws-maturity` is for older clients: it leaves out the Cluster and Container layers. Do not use it.

## Reading

```json
{ "generated_at": "<ISO 8601>",
  "domains": [{ "id": 3, "name": "Detection",
    "controls": [{ "id": 40, "code": "SEC04-BP01", "layer": "cloud", "description": "Configure service and application logging",
      "measures": [{ "measure_id": "SEC04-BP01-CLOUD-001", "measure": "DETECTION: Configure AWS CloudTrail to record API activity",
        "comment": "...", "impact": "high", "effort": "low",
        "initial_maturity": -1, "present_maturity": -1, "desired_maturity": -1 }] }] }] }
```

- `layer` is `cloud`, `cluster`, `container` or `code`. A control code repeats across layers, so a control is identified by code and layer together.
- Measure ids look like `SEC<domain>-BP<control>-<LAYER>-<number>`. Ids from before the four layers (`-AWS-`, `-K8S-`) are still accepted when writing.

## Writing

```json
{ "measure_id": "SEC04-BP01-CLOUD-001", "present_maturity": 2, "desired_maturity": 3 }
```

- Maturity values are integers from -2 to 3, `impact` and `effort` are `low`, `medium` or `high`.
- **Fields that are left out keep their value.** That is how a recorded `initial_maturity` stays untouched.
- One measure per call.

| Code | Meaning |
|---|---|
| 400 | a value is out of range |
| 401 | the token is missing, wrong, expired or revoked. Stop and ask the user to create a new one |
| 404 | no such measure: fetch the framework again |
| 413 | the request is too large |
