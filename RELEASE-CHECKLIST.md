# Release checklist

- Confirm upstream redistribution permission and preserve required notices before public upload. The supplied source archive contains no licence file.
- Run source validation and Home Assistant tests; resolve failures.
- Confirm live machine control and authentication behaviour.
- Commit all changes to main; create the version tag from that exact commit.
- Confirm CI passes for the tag before publishing the release.
- Download the release source ZIP and verify the manifest and changed files.
- Back up Home Assistant before testing migration.
