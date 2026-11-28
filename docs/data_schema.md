# Opportunity data contract

The executable contract is engine/models.py. The catalog has schema_version 1 and an opportunities array. Pydantic rejects unknown fields to expose incompatible producer changes. Optional unknown values serialize as JSON null. An empty list means the collection was observed to be empty. A verified announcement may still have unknown availability.

| Group | Fields and meaning |
|---|---|
| Identity | id (stable UUID), title, institution, research_group, supervisor |
| Classification | category, discipline, keywords, country, city |
| Support and access | funding_status, funding_amount (original currency and period as text), eligibility, international_eligibility |
| Application | deadline, expected_start, positions, application_url |
| Attribution | summary in original wording by the project, original_url, platform, published_on |
| History | discovered_at, last_verified_at, agent_id, provenance (one or more source ID/URL, run ID and adapter version records), duplicate_of |
| Assessment | verification (verified/unverified), confidence (0 to 1), status (upcoming/open/closed/expired/unknown) |

Use timezone-aware instants for observations. Calendar dates represent the dates stated in the announcement. Preserve any precise deadline time and zone in evidence before adding time-sensitive expiry rules. Missing eligibility information cannot establish international eligibility. Expired means the stated deadline passed. Closed means the source explicitly ended the call. Verified records require both confidence and a verification time on or after discovery. Only canonical verified records enter the public catalog. Individual field evidence, aliases and a calibrated confidence rubric are needed before live publication.
