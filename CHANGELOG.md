# Changelog

## 1.0.1

- Resolve active and favourite beer names from the same runtime catalogue as their attributes.
- Add verified Budweiser keg ID 31747 and its 3°C serving recommendation.
- Resolve additional beers from exact app product IDs in the live range and use their metadata for shop refreshes.
- Support expanded API keg references and preserve user-local catalogue overrides.
- Keep the ideal beer temperature control available for identified kegs, including when a recommendation already exists.
- Preserve entity IDs, authentication and machine-control behaviour.

## 1.0.0

- Establish Perfect Draft Connect as an independent project based on 0.6.8.1.
- Update branding, repository links and maintainer metadata.
- Preserve authentication, API behaviour, domain and entity identifiers.
- Add release validation and contribution templates.
- Live confirmation testing remains outstanding.

## 0.6.8

- Publish accepted mode and setting changes immediately.
- Reconcile pending changes in the background and avoid false failure notifications.
- Serialize setting writes and suppress duplicate selections.
- Keep authentication, API payloads and entity IDs unchanged.


## 0.6.4

- Fix Home Assistant reauthentication so successful PerfectDraft sign-in updates
  and reloads the existing config entry instead of reporting that the account is
  already configured.
- Preserve existing options and unrelated config-entry data while replacing the
  account tokens and machine ID.
- Reject reauthentication with a different PerfectDraft account.
